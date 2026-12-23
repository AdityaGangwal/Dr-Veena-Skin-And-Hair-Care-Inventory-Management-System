"""Secure administrative owner password recovery."""

from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.auth.models import Role, User

from app.modules.auth.roles import RoleCode

from app.modules.auth.security import hash_password

from app.modules.auth.session_service import (
    revoke_all_sessions,
)

from app.modules.auth.rate_limit import (
    get_database_time,
)

from app.modules.auth.auth_service import (
    configure_transaction_timeouts,
)

from app.modules.auth.provisioning_service import (
    normalize_owner_username,
)


class RecoveryError(Exception):
    """Base exception for account recovery."""


class OwnerNotFoundError(RecoveryError):
    """Requested owner account does not exist."""


class InactiveOwnerError(RecoveryError):
    """Inactive owner accounts cannot be recovered."""


@dataclass(frozen=True, slots=True)
class OwnerRecoveryResult:
    """Safe result of owner password recovery."""

    user_id: UUID
    username: str
    revoked_sessions: int


def reset_owner_password(
    db: Session,
    *,
    username: str,
    new_password: str,
) -> OwnerRecoveryResult:
    """Reset an active owner's password.

    Password replacement and session revocation
    must occur within the same transaction.

    The caller owns the transaction.
    """

    if not db.in_transaction():

        raise RuntimeError(
            "Password recovery requires "
            "an active transaction."
        )

    normalized_username = normalize_owner_username(
        username
    )

    configure_transaction_timeouts(db)

    statement = (
        select(User)
        .join(Role, User.role_id == Role.id)
        .where(
            User.username == normalized_username,
            Role.code == RoleCode.OWNER.value,
        )
        .with_for_update(of=User)
        .execution_options(populate_existing=True)
    )

    user = db.scalar(statement)

    if user is None:

        raise OwnerNotFoundError(
            "Owner account not found."
        )

    if not user.is_active:

        raise InactiveOwnerError(
            "Inactive owner accounts cannot be recovered."
        )

    new_hash = hash_password(new_password)

    now = get_database_time(db)

    user.password_hash = new_hash

    user.password_changed_at = now

    # Persist pending changes before the session
    # revocation service refreshes the user object.
    db.flush()

    revoked_count = revoke_all_sessions(
        db,
        user.id,
    )

    db.flush()

    return OwnerRecoveryResult(
        user_id=user.id,
        username=user.username,
        revoked_sessions=revoked_count,
    )