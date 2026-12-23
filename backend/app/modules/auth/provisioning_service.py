"""Secure initial owner account provisioning."""

import re

from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.auth.models import Role, User
from app.modules.auth.roles import RoleCode
from app.modules.auth.security import hash_password


USERNAME_PATTERN = re.compile(
    r"[a-z0-9][a-z0-9_.-]{2,49}"
)


class ProvisioningError(Exception):
    """Base exception for account provisioning."""


class InvalidOwnerDetailsError(ProvisioningError):
    """Invalid owner account details."""


class OwnerAlreadyExistsError(ProvisioningError):
    """An owner account already exists."""


class UsernameAlreadyExistsError(ProvisioningError):
    """The requested username is unavailable."""


class OwnerRoleNotFoundError(ProvisioningError):
    """The predefined owner role is missing."""


@dataclass(frozen=True, slots=True)
class OwnerProvisionResult:
    """Safe result of owner account provisioning."""

    user_id: UUID
    username: str
    full_name: str
    role_code: str


def normalize_owner_username(username: str) -> str:
    """Normalize and validate an owner username."""

    if not isinstance(username, str):
        raise InvalidOwnerDetailsError(
            "Username must be a string."
        )

    if len(username) > 256:
        raise InvalidOwnerDetailsError(
            "Invalid username."
        )

    normalized = username.strip().lower()

    if USERNAME_PATTERN.fullmatch(normalized) is None:
        raise InvalidOwnerDetailsError(
            "Username must contain 3 to 50 valid characters."
        )

    return normalized


def normalize_owner_full_name(full_name: str) -> str:
    """Normalize and validate the owner's full name."""

    if not isinstance(full_name, str):
        raise InvalidOwnerDetailsError(
            "Full name must be a string."
        )

    normalized = full_name.strip()

    if not normalized or len(normalized) > 150:
        raise InvalidOwnerDetailsError(
            "Full name must contain 1 to 150 characters."
        )

    if any(
        ord(character) < 32 or ord(character) == 127
        for character in normalized
    ):
        raise InvalidOwnerDetailsError(
            "Full name contains invalid characters."
        )

    try:
        normalized.encode("utf-8")

    except UnicodeEncodeError:
        raise InvalidOwnerDetailsError(
            "Full name contains invalid characters."
        ) from None

    return normalized


def provision_initial_owner(
    db: Session,
    *,
    username: str,
    full_name: str,
    password: str,
) -> OwnerProvisionResult:
    """Create the initial owner account.

    The caller owns the database transaction.
    Existing owner accounts are never overwritten.
    """

    if not db.in_transaction():
        raise RuntimeError(
            "Owner provisioning requires an active transaction."
        )

    normalized_username = normalize_owner_username(
        username
    )

    normalized_full_name = normalize_owner_full_name(
        full_name
    )

    owner_role = db.scalar(
        select(Role)
        .where(Role.code == RoleCode.OWNER.value)
        .with_for_update()
    )

    if owner_role is None:
        raise OwnerRoleNotFoundError(
            "OWNER role is missing. Run role seeding first."
        )

    existing_owner = db.scalar(
        select(User.id)
        .where(User.role_id == owner_role.id)
        .limit(1)
    )

    if existing_owner is not None:
        raise OwnerAlreadyExistsError(
            "An owner account already exists."
        )

    existing_username = db.scalar(
        select(User.id)
        .where(User.username == normalized_username)
        .limit(1)
    )

    if existing_username is not None:
        raise UsernameAlreadyExistsError(
            "Username is already in use."
        )

    password_hash = hash_password(password)

    user = User(
        role_id=owner_role.id,
        username=normalized_username,
        full_name=normalized_full_name,
        password_hash=password_hash,
        is_active=True,
    )

    db.add(user)

    db.flush()

    return OwnerProvisionResult(
        user_id=user.id,
        username=user.username,
        full_name=user.full_name,
        role_code=RoleCode.OWNER.value,
    )