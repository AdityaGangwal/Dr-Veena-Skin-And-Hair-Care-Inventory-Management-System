from datetime import datetime, timedelta, timezone

import pytest

from app.modules.auth.session_security import (
    generate_session_token,
    generate_csrf_token,
    hash_session_token,
    is_valid_token_format,
    is_session_expired,
    should_update_activity,
    verify_csrf_token,
    utc_now,
)


NOW = datetime(
    2026, 12, 15, 9, 0,
    tzinfo=timezone.utc,
)


def test_session_token_length():
    assert len(generate_session_token()) == 43


def test_session_token_format():
    assert is_valid_token_format(
        generate_session_token()
    )


def test_session_tokens_unique():
    tokens = {
        generate_session_token()
        for _ in range(100)
    }

    assert len(tokens) == 100


def test_csrf_token_length():
    assert len(generate_csrf_token()) == 43


def test_csrf_token_independent():
    assert (
        generate_session_token()
        != generate_csrf_token()
    )


def test_session_hash_length():
    token = generate_session_token()

    assert len(hash_session_token(token)) == 64


def test_session_hash_deterministic():
    token = generate_session_token()

    assert (
        hash_session_token(token)
        == hash_session_token(token)
    )


def test_session_hash_not_raw_token():
    token = generate_session_token()

    assert hash_session_token(token) != token


def test_different_tokens_different_hashes():
    assert (
        hash_session_token(generate_session_token())
        != hash_session_token(generate_session_token())
    )


@pytest.mark.parametrize(
    "token",
    [
        "",
        "short",
        "a" * 42,
        "a" * 44,
        "!" * 43,
        " " * 43,
        "a" * 43 + "\n",
        None,
    ],
)
def test_invalid_token_format(token):
    assert is_valid_token_format(token) is False


def test_invalid_token_hash_rejected():
    with pytest.raises(ValueError):
        hash_session_token("invalid")


def test_session_not_expired():
    assert not is_session_expired(
        last_activity_at=NOW,
        expires_at=NOW + timedelta(hours=12),
        now=NOW + timedelta(minutes=10),
    )


def test_idle_timeout_boundary():
    assert is_session_expired(
        last_activity_at=NOW,
        expires_at=NOW + timedelta(hours=12),
        now=NOW + timedelta(minutes=30),
    )


def test_just_before_idle_timeout():
    assert not is_session_expired(
        last_activity_at=NOW,
        expires_at=NOW + timedelta(hours=12),
        now=NOW + timedelta(minutes=29, seconds=59),
    )


def test_absolute_timeout_boundary():
    expires_at = NOW + timedelta(hours=12)

    assert is_session_expired(
        last_activity_at=expires_at - timedelta(minutes=1),
        expires_at=expires_at,
        now=expires_at,
    )


def test_absolute_timeout_overrides_activity():
    expires_at = NOW + timedelta(hours=12)

    assert is_session_expired(
        last_activity_at=expires_at - timedelta(seconds=1),
        expires_at=expires_at,
        now=expires_at + timedelta(seconds=1),
    )


def test_activity_update_not_due():
    assert not should_update_activity(
        NOW,
        NOW + timedelta(seconds=59),
    )


def test_activity_update_due():
    assert should_update_activity(
        NOW,
        NOW + timedelta(seconds=60),
    )


def test_correct_csrf_token():
    token = generate_csrf_token()

    assert verify_csrf_token(token, token)


def test_incorrect_csrf_token():
    assert not verify_csrf_token(
        generate_csrf_token(),
        generate_csrf_token(),
    )


def test_malformed_csrf_token():
    assert not verify_csrf_token(
        "invalid",
        generate_csrf_token(),
    )


def test_utc_timestamp():
    now = utc_now()

    assert now.tzinfo is not None
    assert now.utcoffset() == timedelta(0)
