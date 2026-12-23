"""Secure authenticated password change."""

import logging

from dataclasses import dataclass
from enum import StrEnum
from threading import BoundedSemaphore

from fastapi import Request

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import get_settings

from app.modules.auth.auth_service import (
    configure_transaction_timeouts,
)

from app.modules.auth.csrf import (
    require_mutation_method,
)

from app.modules.auth.dependencies import (
    build_auth_context,
    extract_auth_token,
    unauthorized,
)

from app.modules.auth.http_security import (
    get_client_ip,
    require_trusted_origin,
    require_valid_csrf,
)

from app.modules.auth.password_capacity import (
    PasswordCapacityError,
    password_operation_slot,
)

from app.modules.auth.rate_limit import (
    acquire_rate_limits,
    check_rate_limits,
    get_database_time,
    record_login_failure,
    record_login_success,
)

from app.modules.auth.schemas import (
    ChangePasswordRequest,
)

from app.modules.auth.security import (
    hash_password,
    verify_password,
)

from app.modules.auth.session_security import (
    is_session_expired,
    utc_now,
)

from app.modules.auth.session_service import (
    validate_session,
    revoke_all_sessions,
)


logger = logging.getLogger(__name__)


class PasswordChangeStatus(StrEnum):
    """Possible password change outcomes."""

    SUCCESS = "SUCCESS"

    INVALID_PASSWORD = "INVALID_PASSWORD"

    RATE_LIMITED = "RATE_LIMITED"

    UNAVAILABLE = "UNAVAILABLE"


@dataclass(frozen=True, slots=True)
class PasswordChangeResult:
    """Internal password change result."""

    status: PasswordChangeStatus

    retry_after_seconds: int = 0


def _authenticate_password_request(
    db: Session,
    request: Request,
    token: str,
):
    """Validate the session and CSRF inside a transaction."""

    session = validate_session(
        db,
        token,
        touch=False,
    )

    if session is None:
        raise unauthorized()

    auth = build_auth_context(session)

    require_valid_csrf(
        request,
        auth.csrf_token,
    )

    if is_session_expired(
        last_activity_at=session.last_activity_at,
        expires_at=session.expires_at,
        now=utc_now(),
    ):
        raise unauthorized()

    return session, auth


def change_account_password(
    db: Session,
    request: Request,
    payload: ChangePasswordRequest,
    *,
    semaphore: BoundedSemaphore,
) -> PasswordChangeResult:
    """Change a password and revoke all sessions atomically."""

    if db.in_transaction():
        raise RuntimeError(
            "Password change requires "
            "a clean database session."
        )

    settings = get_settings()

    require_mutation_method(request)

    require_trusted_origin(
        request,
        settings,
    )

    token = extract_auth_token(request)

    client_ip = get_client_ip(request)

    try:

        # Transaction 1:
        # Identify the authenticated account.
        with db.begin():

            configure_transaction_timeouts(db)

            _, preliminary_auth = (
                _authenticate_password_request(
                    db,
                    request,
                    token,
                )
            )

        # No user/session locks remain held here.

        with password_operation_slot(semaphore):

            # Transaction 2:
            # Rate limits -> user -> session.
            with db.begin():

                configure_transaction_timeouts(db)

                records = acquire_rate_limits(
                    db,
                    preliminary_auth.username,
                    client_ip,
                    settings,
                )

                session, auth = (
                    _authenticate_password_request(
                        db,
                        request,
                        token,
                    )
                )

                # Ensure the account did not change
                # between the two transactions.
                if (
                    auth.user_id
                    != preliminary_auth.user_id
                    or auth.username
                    != preliminary_auth.username
                    or auth.session_id
                    != preliminary_auth.session_id
                ):
                    raise unauthorized()

                decision = check_rate_limits(
                    records,
                    get_database_time(db),
                    settings,
                )

                if not decision.allowed:

                    return PasswordChangeResult(
                        status=(
                            PasswordChangeStatus
                            .RATE_LIMITED
                        ),
                        retry_after_seconds=(
                            decision.retry_after_seconds
                        ),
                    )

                user = session.user

                current_password = (
                    payload.current_password
                    .get_secret_value()
                )

                valid = verify_password(
                    current_password,
                    user.password_hash,
                )

                if not valid:

                    record_login_failure(
                        records,
                        get_database_time(db),
                        settings,
                    )

                    db.flush()

                    # Returning normally commits
                    # the failed-attempt counters.
                    return PasswordChangeResult(
                        status=(
                            PasswordChangeStatus
                            .INVALID_PASSWORD
                        ),
                    )

                new_password = (
                    payload.new_password
                    .get_secret_value()
                )

                new_hash = hash_password(
                    new_password
                )

                # Recheck expiry after expensive
                # password verification and hashing.
                if is_session_expired(
                    last_activity_at=(
                        session.last_activity_at
                    ),
                    expires_at=session.expires_at,
                    now=utc_now(),
                ):
                    raise unauthorized()

                now = get_database_time(db)

                user.password_hash = new_hash

                user.password_changed_at = now

                # Flush before revoke_all_sessions()
                # refreshes the locked user record.
                db.flush()

                revoke_all_sessions(
                    db,
                    auth.user_id,
                )

                record_login_success(
                    records,
                    now,
                )

                db.flush()

            # Password update and revocation
            # have committed successfully.
            return PasswordChangeResult(
                status=PasswordChangeStatus.SUCCESS,
            )

    except PasswordCapacityError:

        return PasswordChangeResult(
            status=PasswordChangeStatus.UNAVAILABLE,
            retry_after_seconds=1,
        )

    except SQLAlchemyError as exc:

        logger.error(
            "Password change failed: %s",
            type(exc).__name__,
        )

        return PasswordChangeResult(
            status=PasswordChangeStatus.UNAVAILABLE,
            retry_after_seconds=3,
        )
