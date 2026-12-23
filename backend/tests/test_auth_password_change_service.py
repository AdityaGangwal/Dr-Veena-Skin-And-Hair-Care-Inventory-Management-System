"""Tests for secure password change."""

import uuid

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from threading import BoundedSemaphore
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from fastapi import HTTPException

from sqlalchemy.exc import SQLAlchemyError

from app.modules.auth import (
    password_change_service as service,
)

from app.modules.auth.schemas import (
    ChangePasswordRequest,
)

from app.modules.auth.password_change_service import (
    PasswordChangeStatus,
)


@pytest.fixture
def payload():

    return ChangePasswordRequest(
        current_password="SyntheticOldPassword!",
        new_password="SyntheticNewPassword!",
    )


@pytest.fixture
def environment(monkeypatch):

    now = datetime.now(timezone.utc)

    events = []

    db = MagicMock()

    db.in_transaction.return_value = False

    @contextmanager
    def transaction():

        events.append("begin")

        try:

            yield

        except BaseException:

            events.append("rollback")

            raise

        else:

            events.append("commit")

    db.begin.side_effect = transaction

    auth = SimpleNamespace(
        user_id=uuid.uuid4(),
        session_id=uuid.uuid4(),
        username="synthetic_owner",
        csrf_token="synthetic-csrf",
    )

    user = SimpleNamespace(
        id=auth.user_id,
        password_hash="synthetic-old-hash",
        password_changed_at=None,
    )

    session = SimpleNamespace(
        id=auth.session_id,
        user=user,
        last_activity_at=now,
        expires_at=now + timedelta(hours=12),
    )

    settings = SimpleNamespace()

    records = SimpleNamespace()

    decision = SimpleNamespace(
        allowed=True,
        retry_after_seconds=0,
    )

    mocks = {
        "get_settings": MagicMock(
            return_value=settings
        ),
        "require_mutation_method": MagicMock(),
        "require_trusted_origin": MagicMock(),
        "extract_auth_token": MagicMock(
            return_value="synthetic-token"
        ),
        "get_client_ip": MagicMock(
            return_value="192.0.2.10"
        ),
        "configure_transaction_timeouts": MagicMock(),
        "validate_session": MagicMock(
            return_value=session
        ),
        "build_auth_context": MagicMock(
            return_value=auth
        ),
        "require_valid_csrf": MagicMock(),
        "acquire_rate_limits": MagicMock(
            return_value=records
        ),
        "check_rate_limits": MagicMock(
            return_value=decision
        ),
        "get_database_time": MagicMock(
            return_value=now
        ),
        "utc_now": MagicMock(
            return_value=now
        ),
        "verify_password": MagicMock(
            return_value=True
        ),
        "hash_password": MagicMock(
            return_value="synthetic-new-hash"
        ),
        "revoke_all_sessions": MagicMock(
            return_value=3
        ),
        "record_login_failure": MagicMock(),
        "record_login_success": MagicMock(),
    }

    for name, mock in mocks.items():

        monkeypatch.setattr(
            service,
            name,
            mock,
        )

    return SimpleNamespace(
        db=db,
        request=MagicMock(),
        semaphore=BoundedSemaphore(1),
        events=events,
        auth=auth,
        user=user,
        session=session,
        records=records,
        settings=settings,
        decision=decision,
        now=now,
        mocks=mocks,
    )


def execute(environment, payload):

    return service.change_account_password(
        environment.db,
        environment.request,
        payload,
        semaphore=environment.semaphore,
    )


def test_successful_password_change(
    environment,
    payload,
):

    env = environment

    result = execute(env, payload)

    assert result.status == (
        PasswordChangeStatus.SUCCESS
    )

    assert env.user.password_hash == (
        "synthetic-new-hash"
    )

    assert env.user.password_changed_at == env.now

    env.mocks["verify_password"].assert_called_once_with(
        payload.current_password.get_secret_value(),
        "synthetic-old-hash",
    )

    env.mocks["hash_password"].assert_called_once_with(
        payload.new_password.get_secret_value()
    )

    env.mocks[
        "revoke_all_sessions"
    ].assert_called_once_with(
        env.db,
        env.auth.user_id,
    )

    env.mocks[
        "record_login_success"
    ].assert_called_once_with(
        env.records,
        env.now,
    )

    env.mocks[
        "record_login_failure"
    ].assert_not_called()

    assert env.events == [
        "begin",
        "commit",
        "begin",
        "commit",
    ]


def test_incorrect_password_commits_failure(
    environment,
    payload,
):

    env = environment

    env.mocks[
        "verify_password"
    ].return_value = False

    result = execute(env, payload)

    assert result.status == (
        PasswordChangeStatus.INVALID_PASSWORD
    )

    env.mocks[
        "record_login_failure"
    ].assert_called_once_with(
        env.records,
        env.now,
        env.settings,
    )

    env.mocks["hash_password"].assert_not_called()

    env.mocks[
        "revoke_all_sessions"
    ].assert_not_called()

    assert env.user.password_hash == (
        "synthetic-old-hash"
    )

    assert env.events == [
        "begin",
        "commit",
        "begin",
        "commit",
    ]


def test_rate_limited_password_change(
    environment,
    payload,
):

    env = environment

    env.decision.allowed = False

    env.decision.retry_after_seconds = 120

    result = execute(env, payload)

    assert result.status == (
        PasswordChangeStatus.RATE_LIMITED
    )

    assert result.retry_after_seconds == 120

    env.mocks["verify_password"].assert_not_called()

    env.mocks["hash_password"].assert_not_called()


def test_password_capacity_exhausted(
    environment,
    payload,
):

    env = environment

    assert env.semaphore.acquire(
        blocking=False
    )

    try:

        result = execute(env, payload)

        assert result.status == (
            PasswordChangeStatus.UNAVAILABLE
        )

        assert result.retry_after_seconds == 1

        env.mocks[
            "acquire_rate_limits"
        ].assert_not_called()

        env.mocks[
            "verify_password"
        ].assert_not_called()

    finally:

        env.semaphore.release()


def test_session_revalidated(
    environment,
    payload,
):

    env = environment

    execute(env, payload)

    validate = env.mocks["validate_session"]

    assert validate.call_count == 2

    for call in validate.call_args_list:

        assert call.args == (
            env.db,
            "synthetic-token",
        )

        assert call.kwargs == {
            "touch": False,
        }

    assert (
        env.mocks["require_valid_csrf"].call_count
        == 2
    )


def test_revoked_between_transactions(
    environment,
    payload,
):

    env = environment

    env.mocks[
        "validate_session"
    ].side_effect = [
        env.session,
        None,
    ]

    with pytest.raises(HTTPException) as exc:

        execute(env, payload)

    assert exc.value.status_code == 401

    env.mocks["verify_password"].assert_not_called()

    assert env.events == [
        "begin",
        "commit",
        "begin",
        "rollback",
    ]


def test_changed_account_identity_rejected(
    environment,
    payload,
):

    env = environment

    changed_auth = SimpleNamespace(
        user_id=env.auth.user_id,
        session_id=env.auth.session_id,
        username="changed_username",
        csrf_token=env.auth.csrf_token,
    )

    env.mocks[
        "build_auth_context"
    ].side_effect = [
        env.auth,
        changed_auth,
    ]

    with pytest.raises(HTTPException) as exc:

        execute(env, payload)

    assert exc.value.status_code == 401

    env.mocks["verify_password"].assert_not_called()


@pytest.mark.parametrize(
    "dependency,status",
    [
        ("extract_auth_token", 401),
        ("require_trusted_origin", 403),
        ("require_valid_csrf", 403),
    ],
)
def test_security_validation_failure(
    environment,
    payload,
    dependency,
    status,
):

    env = environment

    env.mocks[dependency].side_effect = (
        HTTPException(
            status_code=status,
            detail="Synthetic rejection.",
        )
    )

    with pytest.raises(HTTPException) as exc:

        execute(env, payload)

    assert exc.value.status_code == status

    env.mocks[
        "acquire_rate_limits"
    ].assert_not_called()

    env.mocks["verify_password"].assert_not_called()


def test_database_failure_rolls_back(
    environment,
    payload,
    caplog,
):

    env = environment

    env.mocks[
        "revoke_all_sessions"
    ].side_effect = SQLAlchemyError(
        "Synthetic sensitive database error"
    )

    result = execute(env, payload)

    assert result.status == (
        PasswordChangeStatus.UNAVAILABLE
    )

    assert result.retry_after_seconds == 3

    assert env.events == [
        "begin",
        "commit",
        "begin",
        "rollback",
    ]

    assert (
        "Synthetic sensitive database error"
        not in caplog.text
    )


def test_capacity_released_after_exception(
    environment,
    payload,
):

    env = environment

    env.mocks["hash_password"].side_effect = (
        RuntimeError("Synthetic hashing failure")
    )

    with pytest.raises(RuntimeError):

        execute(env, payload)

    assert env.semaphore.acquire(
        blocking=False
    )

    env.semaphore.release()

    assert env.events[-1] == "rollback"


def test_existing_transaction_rejected(
    environment,
    payload,
):

    env = environment

    env.db.in_transaction.return_value = True

    with pytest.raises(RuntimeError):

        execute(env, payload)

    env.db.begin.assert_not_called()


def test_rate_limits_locked_before_second_authentication(
    environment,
    payload,
):

    env = environment

    order = []

    def validate(*args, **kwargs):

        order.append("validate_session")

        return env.session

    def acquire(*args, **kwargs):

        order.append("acquire_rate_limits")

        return env.records

    env.mocks[
        "validate_session"
    ].side_effect = validate

    env.mocks[
        "acquire_rate_limits"
    ].side_effect = acquire

    execute(env, payload)

    assert order == [
        "validate_session",
        "acquire_rate_limits",
        "validate_session",
    ]


def test_session_expires_during_hashing(
    environment,
    payload,
):

    env = environment

    env.mocks["utc_now"].side_effect = [
        env.now,
        env.now,
        env.session.expires_at,
    ]

    with pytest.raises(HTTPException) as exc:

        execute(env, payload)

    assert exc.value.status_code == 401

    assert env.user.password_hash == (
        "synthetic-old-hash"
    )

    env.mocks[
        "revoke_all_sessions"
    ].assert_not_called()

    assert env.events[-1] == "rollback"
