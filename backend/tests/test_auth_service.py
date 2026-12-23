"""Unit tests for authentication service orchestration."""

from threading import BoundedSemaphore
from unittest.mock import MagicMock

import pytest

from app.core.config import Settings

from app.modules.auth.schemas import LoginRequest

from app.modules.auth.auth_service import (
    LoginResult,
    LoginStatus,
    authenticate_user,
    generate_dummy_password_hash,
)

from app.modules.auth.password_capacity import (
    PasswordCapacityError,
    password_operation_slot,
)

from app.modules.auth.security import verify_password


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
        AUTH_RATE_LIMIT_SECRET="0123456789abcdef" * 4,
    )


@pytest.fixture
def login_request():
    return LoginRequest(
        username="owner",
        password="Synthetic Test Password 2026!",
    )


@pytest.fixture(scope="module")
def dummy_hash():
    return generate_dummy_password_hash()


def test_dummy_hash_uses_argon2id(dummy_hash):
    assert dummy_hash.startswith("$argon2id$")


def test_dummy_hash_rejects_wrong_password(dummy_hash):
    assert not verify_password(
        "incorrect-password",
        dummy_hash,
    )


def test_dummy_hashes_are_unique(dummy_hash):
    assert generate_dummy_password_hash() != dummy_hash


def test_password_slot_acquired_and_released():
    semaphore = BoundedSemaphore(1)

    with password_operation_slot(semaphore):
        assert not semaphore.acquire(blocking=False)

    assert semaphore.acquire(blocking=False)
    semaphore.release()


def test_password_capacity_exhausted():
    semaphore = BoundedSemaphore(1)

    with password_operation_slot(semaphore):

        with pytest.raises(PasswordCapacityError):

            with password_operation_slot(semaphore):
                pytest.fail("Unexpected available capacity")


def test_password_slot_released_after_exception():
    semaphore = BoundedSemaphore(1)

    with pytest.raises(RuntimeError):

        with password_operation_slot(semaphore):
            raise RuntimeError("Synthetic failure")

    assert semaphore.acquire(blocking=False)
    semaphore.release()


def test_login_result_masks_session_token():
    result = LoginResult(
        status=LoginStatus.SUCCESS,
        session_token="synthetic-secret-token",
    )

    assert "synthetic-secret-token" not in repr(result)


def test_login_rejects_existing_transaction(
    settings,
    login_request,
    dummy_hash,
):
    db = MagicMock()
    db.in_transaction.return_value = True

    with pytest.raises(RuntimeError):

        authenticate_user(
            db,
            login_request,
            client_ip="127.0.0.1",
            user_agent=None,
            settings=settings,
            semaphore=BoundedSemaphore(1),
            dummy_password_hash=dummy_hash,
        )


def test_login_capacity_exhaustion(
    settings,
    login_request,
    dummy_hash,
):
    db = MagicMock()
    db.in_transaction.return_value = False

    semaphore = BoundedSemaphore(1)

    with password_operation_slot(semaphore):

        result = authenticate_user(
            db,
            login_request,
            client_ip="127.0.0.1",
            user_agent=None,
            settings=settings,
            semaphore=semaphore,
            dummy_password_hash=dummy_hash,
        )

    assert result.status == LoginStatus.UNAVAILABLE
    assert result.retry_after_seconds == 1

    db.begin.assert_not_called()


def test_invalid_ip_rejected_before_transaction(
    settings,
    login_request,
    dummy_hash,
):
    db = MagicMock()
    db.in_transaction.return_value = False

    with pytest.raises(ValueError):

        authenticate_user(
            db,
            login_request,
            client_ip="invalid-ip",
            user_agent=None,
            settings=settings,
            semaphore=BoundedSemaphore(1),
            dummy_password_hash=dummy_hash,
        )

    db.begin.assert_not_called()


@pytest.mark.parametrize(
    "status",
    [
        LoginStatus.SUCCESS,
        LoginStatus.INVALID_CREDENTIALS,
        LoginStatus.RATE_LIMITED,
    ],
)
def test_authentication_transaction_completed(
    monkeypatch,
    settings,
    login_request,
    dummy_hash,
    status,
):
    db = MagicMock()
    db.in_transaction.return_value = False

    expected = LoginResult(status=status)

    service = MagicMock(return_value=expected)

    monkeypatch.setattr(
        "app.modules.auth.auth_service."
        "_authenticate_in_transaction",
        service,
    )

    result = authenticate_user(
        db,
        login_request,
        client_ip="127.0.0.1",
        user_agent=None,
        settings=settings,
        semaphore=BoundedSemaphore(1),
        dummy_password_hash=dummy_hash,
    )

    assert result == expected

    db.begin.assert_called_once()

    db.begin.return_value.__exit__.assert_called_once_with(
        None, None, None
    )


def test_unexpected_error_releases_capacity(
    monkeypatch,
    settings,
    login_request,
    dummy_hash,
):
    db = MagicMock()
    db.in_transaction.return_value = False

    semaphore = BoundedSemaphore(1)

    service = MagicMock(
        side_effect=RuntimeError("Synthetic failure")
    )

    monkeypatch.setattr(
        "app.modules.auth.auth_service."
        "_authenticate_in_transaction",
        service,
    )

    with pytest.raises(RuntimeError):

        authenticate_user(
            db,
            login_request,
            client_ip="127.0.0.1",
            user_agent=None,
            settings=settings,
            semaphore=semaphore,
            dummy_password_hash=dummy_hash,
        )

    assert semaphore.acquire(blocking=False)
    semaphore.release()

