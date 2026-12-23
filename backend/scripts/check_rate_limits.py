"""Development database checks for authentication rate limits."""

import uuid

from datetime import timedelta

from sqlalchemy import func, select
from sqlalchemy.engine import make_url

from app.core.config import get_settings
from app.db.engine import engine
from app.db.session import SessionLocal
from app.modules.auth.models import AuthRateLimit
from app.modules.auth.rate_limit import (
    acquire_rate_limits,
    check_rate_limits,
    get_database_time,
    record_login_failure,
    record_login_success,
)


EXPECTED_HOST = (
    "ep-morning-voice-bikmdnu6."
    "c-5.ap-southeast-1.aws.neon.tech"
)


def main():
    settings = get_settings()

    database_url = make_url(
        settings.DATABASE_URL_UNPOOLED.get_secret_value()
    )

    if (
        settings.APP_ENV != "development"
        or database_url.host != EXPECTED_HOST
        or database_url.database != "neondb"
    ):
        raise RuntimeError(
            "Integration checks require the development database."
        )

    username = f"rate_test_{uuid.uuid4().hex}"

    # Use a random synthetic IPv6 address.
    random_hex = uuid.uuid4().hex[:16]
    client_ip = (
        "2001:db8:"
        + ":".join(
            random_hex[i:i + 4]
            for i in range(0, 16, 4)
        )
        + "::1"
    )

    account_limit = settings.AUTH_ACCOUNT_MAX_FAILURES
    ip_limit = settings.AUTH_IP_MAX_FAILURES

    if account_limit != 5 or ip_limit != 20:
        raise RuntimeError(
            "These checks expect the default failure limits."
        )

    if (
        settings.AUTH_RATE_LIMIT_WINDOW_SECONDS != 900
        or settings.AUTH_RATE_LIMIT_BLOCK_SECONDS != 900
    ):
        raise RuntimeError(
            "These checks expect default window settings."
        )

    account_hash = None
    ip_hash = None

    try:
        with SessionLocal() as db:
            db.begin()

            try:
                records = acquire_rate_limits(
                    db,
                    username,
                    client_ip,
                    settings,
                )

                now = get_database_time(db)

                account_hash = records.account.identifier_hash
                ip_hash = records.ip.identifier_hash

                assert records.account.failed_attempts == 0
                assert records.ip.failed_attempts == 0

                print("[PASS] Rate-limit records created")

                assert len(account_hash) == 64
                assert len(ip_hash) == 64
                assert account_hash != ip_hash

                print("[PASS] Protected identifiers stored")

                decision = check_rate_limits(
                    records, now, settings
                )

                assert decision.allowed

                print("[PASS] Initial login permitted")

                for _ in range(4):
                    record_login_failure(
                        records, now, settings
                    )

                db.flush()

                assert records.account.failed_attempts == 4
                assert records.ip.failed_attempts == 4

                assert check_rate_limits(
                    records, now, settings
                ).allowed

                print("[PASS] Four failures permitted")

                record_login_failure(
                    records, now, settings
                )

                db.flush()

                decision = check_rate_limits(
                    records, now, settings
                )

                assert not decision.allowed
                assert decision.retry_after_seconds == 900

                print("[PASS] Account cooldown enforced")

                original_block = records.account.blocked_until

                decision = check_rate_limits(
                    records,
                    now + timedelta(minutes=1),
                    settings,
                )

                assert not decision.allowed
                assert decision.retry_after_seconds == 840
                assert records.account.blocked_until == (
                    original_block
                )

                print("[PASS] Cooldown is not extended")

                later = now + timedelta(minutes=15)

                decision = check_rate_limits(
                    records, later, settings
                )

                assert decision.allowed
                assert records.account.failed_attempts == 0

                print("[PASS] Cooldown expiration works")

                for _ in range(3):
                    record_login_failure(
                        records, later, settings
                    )

                record_login_success(records, later)

                db.flush()

                assert records.account.failed_attempts == 0
                assert records.ip.failed_attempts == 3

                print("[PASS] Success resets account only")

                # Repeated account successes simulate
                # failures distributed across accounts.
                for _ in range(17):
                    record_login_failure(
                        records, later, settings
                    )
                    record_login_success(records, later)

                db.flush()

                assert records.ip.failed_attempts == 20

                decision = check_rate_limits(
                    records, later, settings
                )

                assert not decision.allowed

                print("[PASS] IP cooldown enforced")

                # Flush before reloading ORM records.
                db.flush()

                same_records = acquire_rate_limits(
                    db,
                    username,
                    client_ip,
                    settings,
                )

                assert same_records.account.id == (
                    records.account.id
                )

                assert same_records.ip.id == records.ip.id

                print("[PASS] UPSERT prevents duplicate records")

            finally:
                db.rollback()

                print("[PASS] Test transaction rolled back")

        with SessionLocal() as db:
            remaining = db.execute(
                select(func.count())
                .select_from(AuthRateLimit)
                .where(
                    AuthRateLimit.identifier_hash.in_(
                        [account_hash, ip_hash]
                    )
                )
            ).scalar_one()

            assert remaining == 0

            print("[PASS] No test records persisted")

        print("\nAll rate-limit integration checks passed.")

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
