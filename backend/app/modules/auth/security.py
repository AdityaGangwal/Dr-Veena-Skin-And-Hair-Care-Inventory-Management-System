"""Password security utilities for Veena Business OS."""

from argon2 import PasswordHasher
from argon2.exceptions import (
    InvalidHashError,
    VerificationError,
    VerifyMismatchError,
)
from argon2.low_level import Type


MIN_PASSWORD_LENGTH = 15
MAX_PASSWORD_LENGTH = 128


COMMON_PASSWORDS = frozenset({
    "password",
    "password123",
    "password12345678",
    "123456789012345",
    "1234567890123456",
    "qwertyuiopasdfgh",
    "adminadminadmin",
    "administrator123",
    "letmeinletmein123",
    "correct horse battery staple",
    "iloveyouiloveyou",
    "passwordpassword",
    "welcome123456789",
    "qwerty1234567890",
    "111111111111111",
    "000000000000000",
})


password_hasher = PasswordHasher(
    time_cost=3,
    memory_cost=65536,
    parallelism=4,
    hash_len=32,
    salt_len=16,
    type=Type.ID,
)


class PasswordPolicyError(ValueError):
    """Raised when a password violates the password policy."""


def validate_password(password: str) -> None:
    """Validate a new password against the password policy."""

    try:
        password.encode("utf-8")
    except UnicodeEncodeError:
        raise PasswordPolicyError(
            "Invalid password encoding."
        ) from None

    if len(password) < MIN_PASSWORD_LENGTH:
        raise PasswordPolicyError(
            f"Password must contain at least "
            f"{MIN_PASSWORD_LENGTH} characters."
        )

    if len(password) > MAX_PASSWORD_LENGTH:
        raise PasswordPolicyError(
            f"Password must not exceed "
            f"{MAX_PASSWORD_LENGTH} characters."
        )

    if password.casefold() in COMMON_PASSWORDS:
        raise PasswordPolicyError(
            "This password is too common. "
            "Choose a different password."
        )

    if not password.strip():
        raise PasswordPolicyError(
            "Password cannot contain only whitespace."
        )


def hash_password(password: str) -> str:
    """Validate and hash a new password using Argon2id."""

    validate_password(password)

    return password_hasher.hash(password)


def verify_password(
    password: str,
    password_hash: str,
) -> bool:
    """Verify a password against its stored hash."""
    
    try:
        password.encode("utf-8")
    except UnicodeEncodeError:
        return False

    if len(password) > MAX_PASSWORD_LENGTH:
        return False

    if not password_hash.startswith("$argon2id$"):
        return False

    try:
        return password_hasher.verify(
            password_hash,
            password,
        )

    except (
        VerifyMismatchError,
        VerificationError,
        InvalidHashError,
    ):
        return False


def needs_rehash(password_hash: str) -> bool:
    """Check whether a stored hash uses outdated parameters."""

    if not password_hash.startswith("$argon2id$"):
        return False

    try:
        return password_hasher.check_needs_rehash(
            password_hash
        )

    except (InvalidHashError, ValueError):
        return False


def verify_and_rehash(
    password: str,
    password_hash: str,
) -> tuple[bool, str | None]:
    """Verify a password and return an updated hash if needed."""

    if not verify_password(password, password_hash):
        return False, None

    if needs_rehash(password_hash):
        updated_hash = password_hasher.hash(password)

        return True, updated_hash

    return True, None
