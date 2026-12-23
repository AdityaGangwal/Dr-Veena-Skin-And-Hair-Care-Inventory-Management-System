"""PostgreSQL-backed authentication rate limiting."""

import hashlib
import hmac
import math

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from ipaddress import IPv6Address, ip_address
from typing import Literal

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.modules.auth.models import AuthRateLimit
from app.modules.auth.schemas import normalize_username


RateLimitScope = Literal["ACCOUNT", "IP"]


@dataclass(frozen=True)
class RateLimitDecision:
    """Result of checking authentication rate limits."""

    allowed: bool
    retry_after_seconds: int = 0


@dataclass(frozen=True)
class LockedRateLimits:
    """Rate-limit records locked by the current transaction."""

    account: AuthRateLimit
    ip: AuthRateLimit


def normalize_ip_address(value: str) -> str:
    """Return a canonical IP address."""

    if "%" in value:
        raise ValueError("Scoped IP addresses are unsupported.")

    address = ip_address(value)

    if isinstance(address, IPv6Address):
        if address.ipv4_mapped is not None:
            address = address.ipv4_mapped

    return str(address)


def hash_rate_limit_identifier(
    scope: RateLimitScope,
    identifier: str,
    settings: Settings,
) -> str:
    """Generate a scope-specific HMAC-SHA256 digest."""

    if scope == "ACCOUNT":
        normalized = normalize_username(identifier)

    elif scope == "IP":
        normalized = normalize_ip_address(identifier)

    else:
        raise ValueError("Invalid rate-limit scope.")

    secret = bytes.fromhex(
        settings.AUTH_RATE_LIMIT_SECRET.get_secret_value()
    )

    message = (
        f"veena-auth-rate-limit:v1:{scope}:{normalized}"
    ).encode("utf-8")

    return hmac.new(
        secret,
        message,
        hashlib.sha256,
    ).hexdigest()


def _require_aware_datetime(now: datetime) -> None:
    """Reject timestamps without timezone information."""

    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("Timezone-aware timestamp required.")


def reset_rate_limit(
    record: AuthRateLimit,
    now: datetime,
) -> None:
    """Reset a failure counter and cooldown."""

    _require_aware_datetime(now)

    record.failed_attempts = 0
    record.window_started_at = now
    record.blocked_until = None
    record.updated_at = now


def refresh_rate_limit(
    record: AuthRateLimit,
    now: datetime,
    window_seconds: int,
) -> None:
    """Reset expired windows or completed cooldowns."""

    _require_aware_datetime(now)

    if record.blocked_until is not None:

        if now >= record.blocked_until:
            reset_rate_limit(record, now)

        # An active cooldown takes precedence
        # over the original failure window.
        return

    window_end = (
        record.window_started_at
        + timedelta(seconds=window_seconds)
    )

    if now >= window_end:
        reset_rate_limit(record, now)


def get_retry_after(
    record: AuthRateLimit,
    now: datetime,
) -> int:
    """Return remaining cooldown seconds."""

    _require_aware_datetime(now)

    if record.blocked_until is None:
        return 0

    remaining = (
        record.blocked_until - now
    ).total_seconds()

    return max(0, math.ceil(remaining))


def increment_failure(
    record: AuthRateLimit,
    now: datetime,
    max_failures: int,
    window_seconds: int,
    block_seconds: int,
) -> None:
    """Record one failed authentication attempt."""

    refresh_rate_limit(
        record,
        now,
        window_seconds,
    )

    if get_retry_after(record, now) > 0:
        return

    if record.failed_attempts == 0:
        record.window_started_at = now

    record.failed_attempts += 1
    record.updated_at = now

    if record.failed_attempts >= max_failures:
        record.blocked_until = (
            now + timedelta(seconds=block_seconds)
        )


def _lock_rate_limit_record(
    db: Session,
    scope: RateLimitScope,
    identifier_hash: str,
) -> AuthRateLimit:
    """Create a missing record and acquire its row lock."""

    statement = (
        insert(AuthRateLimit)
        .values(
            scope=scope,
            identifier_hash=identifier_hash,
            failed_attempts=0,
        )
        .on_conflict_do_nothing(
            index_elements=[
                AuthRateLimit.scope,
                AuthRateLimit.identifier_hash,
            ],
        )
    )

    db.execute(statement)

    query = (
        select(AuthRateLimit)
        .where(
            AuthRateLimit.scope == scope,
            AuthRateLimit.identifier_hash == identifier_hash,
        )
        .with_for_update()
        .execution_options(populate_existing=True)
    )

    return db.execute(query).scalar_one()


def acquire_rate_limits(
    db: Session,
    username: str,
    client_ip: str,
    settings: Settings,
) -> LockedRateLimits:
    """Acquire account and IP locks in a consistent order."""

    if not db.in_transaction():
        raise RuntimeError(
            "An active database transaction is required."
        )

    account_hash = hash_rate_limit_identifier(
        "ACCOUNT",
        username,
        settings,
    )

    ip_hash = hash_rate_limit_identifier(
        "IP",
        client_ip,
        settings,
    )

    account = _lock_rate_limit_record(
        db,
        "ACCOUNT",
        account_hash,
    )

    ip = _lock_rate_limit_record(
        db,
        "IP",
        ip_hash,
    )

    return LockedRateLimits(
        account=account,
        ip=ip,
    )


def get_database_time(db: Session) -> datetime:
    """Read the current PostgreSQL wall-clock time."""

    now = db.execute(
        select(func.clock_timestamp())
    ).scalar_one()

    return now.astimezone(timezone.utc)


def check_rate_limits(
    records: LockedRateLimits,
    now: datetime,
    settings: Settings,
) -> RateLimitDecision:
    """Check whether either rate-limit scope is blocked."""

    for record in (records.account, records.ip):
        refresh_rate_limit(
            record,
            now,
            settings.AUTH_RATE_LIMIT_WINDOW_SECONDS,
        )

    retry_after = max(
        get_retry_after(records.account, now),
        get_retry_after(records.ip, now),
    )

    return RateLimitDecision(
        allowed=retry_after == 0,
        retry_after_seconds=retry_after,
    )


def record_login_failure(
    records: LockedRateLimits,
    now: datetime,
    settings: Settings,
) -> None:
    """Increment both account and IP failure counters."""

    increment_failure(
        records.account,
        now,
        settings.AUTH_ACCOUNT_MAX_FAILURES,
        settings.AUTH_RATE_LIMIT_WINDOW_SECONDS,
        settings.AUTH_RATE_LIMIT_BLOCK_SECONDS,
    )

    increment_failure(
        records.ip,
        now,
        settings.AUTH_IP_MAX_FAILURES,
        settings.AUTH_RATE_LIMIT_WINDOW_SECONDS,
        settings.AUTH_RATE_LIMIT_BLOCK_SECONDS,
    )


def record_login_success(
    records: LockedRateLimits,
    now: datetime,
) -> None:
    """Reset account failures without clearing IP failures."""

    reset_rate_limit(records.account, now)
