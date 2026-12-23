"""Authentication business logic for Veena Business OS."""

import secrets

from dataclasses import dataclass, field
from enum import Enum
from threading import BoundedSemaphore

from sqlalchemy import select, text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.core.config import Settings

from app.modules.auth.models import User

from app.modules.auth.schemas import (
    LoginRequest,
    LoginResponse,
    UserResponse,
)

from app.modules.auth.security import (
    password_hasher,
    verify_password,
    verify_and_rehash,
)

from app.modules.auth.session_service import (
    create_session,
)

from app.modules.auth.rate_limit import (
    acquire_rate_limits,
    check_rate_limits,
    get_database_time,
    normalize_ip_address,
    record_login_failure,
    record_login_success,
)

from app.modules.auth.password_capacity import (
    PasswordCapacityError,
    password_operation_slot,
)


class LoginStatus(str, Enum):
    """Possible authentication outcomes."""

    SUCCESS = "SUCCESS"
    INVALID_CREDENTIALS = "INVALID_CREDENTIALS"
    RATE_LIMITED = "RATE_LIMITED"
    UNAVAILABLE = "UNAVAILABLE"


@dataclass(frozen=True)
class LoginResult:
    """Internal authentication result."""

    status: LoginStatus

    response: LoginResponse | None = field(
        default=None,
        repr=False,
    )

    session_token: str | None = field(
        default=None,
        repr=False,
    )

    retry_after_seconds: int = 0


def generate_dummy_password_hash() -> str:
    """Create an Argon2id hash for enumeration mitigation."""

    dummy_password = secrets.token_urlsafe(32)

    return password_hasher.hash(dummy_password)


def configure_transaction_timeouts(
    db: Session,
) -> None:
    """Bound database lock and statement wait times."""

    db.execute(
        text("SET LOCAL lock_timeout = '3s'")
    )

    db.execute(
        text("SET LOCAL statement_timeout = '5s'")
    )


def find_user_for_login(
    db: Session,
    username: str,
) -> User | None:
    """Find and lock the user during authentication."""

    statement = (
        select(User)
        .where(User.username == username)
        .with_for_update()
        .execution_options(populate_existing=True)
    )

    return db.scalar(statement)


def _authenticate_in_transaction(
    db: Session,
    request: LoginRequest,
    client_ip: str,
    user_agent: str | None,
    settings: Settings,
    dummy_password_hash: str,
) -> LoginResult:
    """Perform login inside an existing transaction."""

    configure_transaction_timeouts(db)

    records = acquire_rate_limits(
        db,
        request.username,
        client_ip,
        settings,
    )

    now = get_database_time(db)

    decision = check_rate_limits(
        records,
        now,
        settings,
    )

    if not decision.allowed:
        return LoginResult(
            status=LoginStatus.RATE_LIMITED,
            retry_after_seconds=(
                decision.retry_after_seconds
            ),
        )

    user = find_user_for_login(
        db,
        request.username,
    )

    password = request.password.get_secret_value()

    if user is None or not user.is_active:

        # Perform comparable password verification work.
        verify_password(
            password,
            dummy_password_hash,
        )

        record_login_failure(
            records,
            get_database_time(db),
            settings,
        )

        return LoginResult(
            status=LoginStatus.INVALID_CREDENTIALS,
        )

    valid, updated_hash = verify_and_rehash(
        password,
        user.password_hash,
    )

    if not valid:

        record_login_failure(
            records,
            get_database_time(db),
            settings,
        )

        return LoginResult(
            status=LoginStatus.INVALID_CREDENTIALS,
        )

    now = get_database_time(db)

    if updated_hash is not None:
        user.password_hash = updated_hash

    user.last_login_at = now

    # Flush pending user changes before create_session()
    # refreshes the locked user object.
    db.flush()

    created_session = create_session(
        db,
        user.id,
        ip_address=client_ip,
        user_agent=user_agent,
    )

    record_login_success(
        records,
        now,
    )

    db.flush()

    public_user = UserResponse.model_validate(user)

    response = LoginResponse(
        user=public_user,
        csrf_token=created_session.csrf_token,
        expires_at=created_session.expires_at,
    )

    return LoginResult(
        status=LoginStatus.SUCCESS,
        response=response,
        session_token=created_session.token,
    )


def authenticate_user(
    db: Session,
    request: LoginRequest,
    *,
    client_ip: str,
    user_agent: str | None,
    settings: Settings,
    semaphore: BoundedSemaphore,
    dummy_password_hash: str,
) -> LoginResult:
    """Authenticate credentials and create a secure session."""

    if db.in_transaction():
        raise RuntimeError(
            "Authentication requires a fresh transaction."
        )

    normalized_ip = normalize_ip_address(client_ip)

    if user_agent is not None:
        user_agent = (
            user_agent
            .replace("\x00", "")
            .encode("utf-8", errors="replace")
            .decode("utf-8")[:512]
        )

    try:
        with password_operation_slot(semaphore):

            with db.begin():

                result = _authenticate_in_transaction(
                    db=db,
                    request=request,
                    client_ip=normalized_ip,
                    user_agent=user_agent,
                    settings=settings,
                    dummy_password_hash=dummy_password_hash,
                )

            # Transaction has committed successfully.
            return result

    except PasswordCapacityError:

        return LoginResult(
            status=LoginStatus.UNAVAILABLE,
            retry_after_seconds=1,
        )

    except OperationalError:

        # The transaction context rolls back on error.
        # Never expose database exception details.
        return LoginResult(
            status=LoginStatus.UNAVAILABLE,
            retry_after_seconds=3,
        )
