"""Unit tests for authentication rate limiting."""

from datetime import datetime, timedelta, timezone

import pytest

from app.core.config import Settings
from app.modules.auth.models import AuthRateLimit
from app.modules.auth.rate_limit import (
    LockedRateLimits,
    normalize_ip_address,
    hash_rate_limit_identifier,
    reset_rate_limit,
    refresh_rate_limit,
    get_retry_after,
    increment_failure,
    check_rate_limits,
    record_login_failure,
    record_login_success,
)


NOW = datetime(
    2026, 12, 15, 9, 0,
    tzinfo=timezone.utc,
)

TEST_SECRET = "0123456789abcdef" * 4


@pytest.fixture
def settings():
    return Settings(
        _env_file=None,
        APP_ENV="testing",
        DEBUG=False,
        DATABASE_URL_UNPOOLED=(
            "postgresql://test:test@localhost/test"
        ),
        AUTH_ALLOWED_ORIGIN="http://localhost:3000",
        AUTH_RATE_LIMIT_SECRET=TEST_SECRET,
        AUTH_ACCOUNT_MAX_FAILURES=5,
        AUTH_IP_MAX_FAILURES=20,
        AUTH_RATE_LIMIT_WINDOW_SECONDS=900,
        AUTH_RATE_LIMIT_BLOCK_SECONDS=900,
        AUTH_MAX_CONCURRENT_PASSWORD_CHECKS=4,
    )


def make_record(scope="ACCOUNT"):
    return AuthRateLimit(
        scope=scope,
        identifier_hash="a" * 64,
        failed_attempts=0,
        window_started_at=NOW,
        blocked_until=None,
        created_at=NOW,
        updated_at=NOW,
    )


@pytest.fixture
def records():
    return LockedRateLimits(
        account=make_record("ACCOUNT"),
        ip=make_record("IP"),
    )


@pytest.mark.parametrize(
    "original,expected",
    [
        ("127.0.0.1", "127.0.0.1"),
        ("0:0:0:0:0:0:0:1", "::1"),
        ("2001:0db8:0000::1", "2001:db8::1"),
        ("::ffff:192.0.2.1", "192.0.2.1"),
    ],
)
def test_ip_normalization(original, expected):
    assert normalize_ip_address(original) == expected


@pytest.mark.parametrize(
    "value",
    [
        "",
        "not-an-ip",
        "999.999.999.999",
        "fe80::1%eth0",
    ],
)
def test_invalid_ip_rejected(value):
    with pytest.raises(ValueError):
        normalize_ip_address(value)


def test_identifier_hash_length(settings):
    digest = hash_rate_limit_identifier(
        "ACCOUNT", "owner", settings
    )

    assert len(digest) == 64
    assert all(c in "0123456789abcdef" for c in digest)


def test_account_hash_normalization(settings):
    assert hash_rate_limit_identifier(
        "ACCOUNT", "owner", settings
    ) == hash_rate_limit_identifier(
        "ACCOUNT", "  OWNER  ", settings
    )


def test_ip_hash_normalization(settings):
    assert hash_rate_limit_identifier(
        "IP", "::1", settings
    ) == hash_rate_limit_identifier(
        "IP", "0:0:0:0:0:0:0:1", settings
    )


def test_different_identifiers_different_hashes(settings):
    assert hash_rate_limit_identifier(
        "ACCOUNT", "owner", settings
    ) != hash_rate_limit_identifier(
        "ACCOUNT", "manager", settings
    )


def test_scope_separation(settings):
    identifier = "127.0.0.1"

    assert hash_rate_limit_identifier(
        "ACCOUNT", identifier, settings
    ) != hash_rate_limit_identifier(
        "IP", identifier, settings
    )


def test_different_secrets_different_hashes(settings):
    other_settings = Settings(
        _env_file=None,
        **{
            **settings.model_dump(),
            "AUTH_RATE_LIMIT_SECRET": "abcdef0123456789" * 4,
        },
    )

    assert hash_rate_limit_identifier(
        "ACCOUNT", "owner", settings
    ) != hash_rate_limit_identifier(
        "ACCOUNT", "owner", other_settings
    )


def test_invalid_scope_rejected(settings):
    with pytest.raises(ValueError):
        hash_rate_limit_identifier(
            "INVALID", "owner", settings
        )


def test_reset_rate_limit():
    record = make_record()
    record.failed_attempts = 5
    record.blocked_until = NOW + timedelta(minutes=15)

    later = NOW + timedelta(minutes=20)

    reset_rate_limit(record, later)

    assert record.failed_attempts == 0
    assert record.blocked_until is None
    assert record.window_started_at == later
    assert record.updated_at == later


def test_failure_window_not_expired():
    record = make_record()
    record.failed_attempts = 3

    refresh_rate_limit(
        record,
        NOW + timedelta(seconds=899),
        900,
    )

    assert record.failed_attempts == 3


def test_failure_window_expiry_boundary():
    record = make_record()
    record.failed_attempts = 3

    refresh_rate_limit(
        record,
        NOW + timedelta(seconds=900),
        900,
    )

    assert record.failed_attempts == 0


def test_active_block_overrides_window_expiry():
    record = make_record()
    record.failed_attempts = 5
    record.blocked_until = NOW + timedelta(minutes=25)

    refresh_rate_limit(
        record,
        NOW + timedelta(minutes=16),
        900,
    )

    assert record.failed_attempts == 5
    assert record.blocked_until is not None


def test_block_expiry_boundary():
    record = make_record()
    record.failed_attempts = 5
    record.blocked_until = NOW + timedelta(minutes=15)

    refresh_rate_limit(
        record,
        NOW + timedelta(minutes=15),
        900,
    )

    assert record.failed_attempts == 0
    assert record.blocked_until is None


def test_retry_after_unblocked():
    assert get_retry_after(make_record(), NOW) == 0


def test_retry_after_rounds_up():
    record = make_record()
    record.blocked_until = (
        NOW + timedelta(seconds=2.1)
    )

    assert get_retry_after(record, NOW) == 3


def test_retry_after_expired():
    record = make_record()
    record.blocked_until = NOW - timedelta(seconds=1)

    assert get_retry_after(record, NOW) == 0


def test_first_failure_starts_window():
    record = make_record()
    later = NOW + timedelta(minutes=5)

    increment_failure(record, later, 5, 900, 900)

    assert record.failed_attempts == 1
    assert record.window_started_at == later


def test_failure_below_threshold():
    record = make_record()

    for _ in range(4):
        increment_failure(record, NOW, 5, 900, 900)

    assert record.failed_attempts == 4
    assert record.blocked_until is None


def test_account_threshold_triggers_block():
    record = make_record()

    for _ in range(5):
        increment_failure(record, NOW, 5, 900, 900)

    assert record.failed_attempts == 5
    assert record.blocked_until == (
        NOW + timedelta(minutes=15)
    )


def test_ip_threshold_triggers_block():
    record = make_record("IP")

    for _ in range(20):
        increment_failure(record, NOW, 20, 900, 900)

    assert record.failed_attempts == 20
    assert record.blocked_until is not None


def test_blocked_attempt_does_not_extend_cooldown():
    record = make_record()
    record.failed_attempts = 5
    record.blocked_until = NOW + timedelta(minutes=15)

    original_block = record.blocked_until

    increment_failure(
        record,
        NOW + timedelta(minutes=2),
        5, 900, 900,
    )

    assert record.failed_attempts == 5
    assert record.blocked_until == original_block


def test_failure_after_window_expiry():
    record = make_record()
    record.failed_attempts = 4

    increment_failure(
        record,
        NOW + timedelta(minutes=15),
        5, 900, 900,
    )

    assert record.failed_attempts == 1
    assert record.blocked_until is None


def test_failure_after_cooldown():
    record = make_record()
    record.failed_attempts = 5
    record.blocked_until = NOW + timedelta(minutes=15)

    increment_failure(
        record,
        NOW + timedelta(minutes=15),
        5, 900, 900,
    )

    assert record.failed_attempts == 1
    assert record.blocked_until is None


def test_naive_timestamp_rejected():
    with pytest.raises(ValueError):
        reset_rate_limit(
            make_record(),
            NOW.replace(tzinfo=None),
        )


def test_login_allowed(records, settings):
    decision = check_rate_limits(
        records, NOW, settings
    )

    assert decision.allowed is True
    assert decision.retry_after_seconds == 0


def test_account_block_rejects_login(records, settings):
    records.account.blocked_until = (
        NOW + timedelta(minutes=15)
    )

    decision = check_rate_limits(
        records, NOW, settings
    )

    assert decision.allowed is False
    assert decision.retry_after_seconds == 900


def test_ip_block_rejects_login(records, settings):
    records.ip.blocked_until = (
        NOW + timedelta(minutes=10)
    )

    decision = check_rate_limits(
        records, NOW, settings
    )

    assert decision.allowed is False
    assert decision.retry_after_seconds == 600


def test_longest_cooldown_returned(records, settings):
    records.account.blocked_until = (
        NOW + timedelta(minutes=5)
    )

    records.ip.blocked_until = (
        NOW + timedelta(minutes=10)
    )

    decision = check_rate_limits(
        records, NOW, settings
    )

    assert decision.retry_after_seconds == 600


def test_login_failure_updates_both_counters(
    records,
    settings,
):
    record_login_failure(records, NOW, settings)

    assert records.account.failed_attempts == 1
    assert records.ip.failed_attempts == 1


def test_success_resets_only_account(records):
    records.account.failed_attempts = 3
    records.ip.failed_attempts = 8

    record_login_success(records, NOW)

    assert records.account.failed_attempts == 0
    assert records.ip.failed_attempts == 8


def test_account_block_after_five_failures(
    records,
    settings,
):
    for _ in range(5):
        record_login_failure(records, NOW, settings)

    decision = check_rate_limits(
        records, NOW, settings
    )

    assert decision.allowed is False
    assert records.account.failed_attempts == 5
    assert records.ip.failed_attempts == 5


def test_login_allowed_after_cooldown(records, settings):
    for _ in range(5):
        record_login_failure(records, NOW, settings)

    decision = check_rate_limits(
        records,
        NOW + timedelta(minutes=15),
        settings,
    )

    assert decision.allowed is True
    assert records.account.failed_attempts == 0
