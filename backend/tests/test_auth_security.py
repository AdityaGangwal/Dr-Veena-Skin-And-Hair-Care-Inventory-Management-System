import pytest

from argon2 import PasswordHasher

from app.modules.auth.security import (
    PasswordPolicyError,
    hash_password,
    needs_rehash,
    validate_password,
    verify_and_rehash,
    verify_password,
)


VALID_PASSWORD = "Synthetic Test Password 2026!"


@pytest.fixture(scope="module")
def stored_hash():
    return hash_password(VALID_PASSWORD)


def test_valid_password():
    validate_password(VALID_PASSWORD)


def test_minimum_password_length():
    validate_password("aB3!" * 3 + "xyz")


def test_maximum_password_length():
    validate_password("aB3!" * 32)


def test_short_password_rejected():
    with pytest.raises(PasswordPolicyError):
        validate_password("short")


def test_long_password_rejected():
    with pytest.raises(PasswordPolicyError):
        validate_password("a" * 129)


def test_common_password_rejected():
    with pytest.raises(PasswordPolicyError):
        validate_password("passwordpassword")


def test_common_password_case_insensitive():
    with pytest.raises(PasswordPolicyError):
        validate_password("PASSWORDPASSWORD")


def test_whitespace_only_password_rejected():
    with pytest.raises(PasswordPolicyError):
        validate_password(" " * 20)


def test_unicode_password_allowed():
    validate_password("नमस्ते Secure Password 2026")


def test_password_without_special_characters():
    validate_password("bluerivermangoforest")


def test_hash_uses_argon2id(stored_hash):
    assert stored_hash.startswith("$argon2id$")


def test_hash_is_not_plaintext(stored_hash):
    assert stored_hash != VALID_PASSWORD


def test_correct_password_verification(stored_hash):
    assert verify_password(
        VALID_PASSWORD,
        stored_hash,
    ) is True


def test_incorrect_password_verification(stored_hash):
    assert verify_password(
        "incorrect-password",
        stored_hash,
    ) is False


def test_password_is_case_sensitive(stored_hash):
    assert verify_password(
        VALID_PASSWORD.lower(),
        stored_hash,
    ) is False


def test_unique_salted_hashes(stored_hash):
    second_hash = hash_password(VALID_PASSWORD)

    assert stored_hash != second_hash


def test_malformed_hash_rejected():
    assert verify_password(
        VALID_PASSWORD,
        "invalid-hash",
    ) is False


def test_malformed_argon2id_hash_rejected():
    assert verify_password(
        VALID_PASSWORD,
        "$argon2id$invalid",
    ) is False


def test_current_hash_needs_no_rehash(stored_hash):
    assert needs_rehash(stored_hash) is False


def test_verify_and_rehash_current_hash(stored_hash):
    valid, updated_hash = verify_and_rehash(
        VALID_PASSWORD,
        stored_hash,
    )

    assert valid is True
    assert updated_hash is None


def test_verify_and_rehash_wrong_password(stored_hash):
    valid, updated_hash = verify_and_rehash(
        "wrong-password",
        stored_hash,
    )

    assert valid is False
    assert updated_hash is None


def test_legacy_hash_rehashed():
    legacy_hasher = PasswordHasher(
        time_cost=2,
        memory_cost=19456,
        parallelism=1,
    )

    old_hash = legacy_hasher.hash(VALID_PASSWORD)

    assert needs_rehash(old_hash) is True

    valid, updated_hash = verify_and_rehash(
        VALID_PASSWORD,
        old_hash,
    )

    assert valid is True
    assert updated_hash is not None
    assert updated_hash != old_hash

    assert verify_password(
        VALID_PASSWORD,
        updated_hash,
    ) is True

    assert needs_rehash(updated_hash) is False


def test_password_whitespace_preserved():
    password = "  Synthetic Password 2026  "

    stored_hash = hash_password(password)

    assert verify_password(
        password,
        stored_hash,
    ) is True

    assert verify_password(
        password.strip(),
        stored_hash,
    ) is False


def test_existing_short_password_can_be_verified():
    legacy_password = "old-pass"

    legacy_hasher = PasswordHasher(
        time_cost=2,
        memory_cost=19456,
        parallelism=1,
    )

    old_hash = legacy_hasher.hash(legacy_password)

    valid, updated_hash = verify_and_rehash(
        legacy_password,
        old_hash,
    )

    assert valid is True
    assert updated_hash is not None

    assert verify_password(
        legacy_password,
        updated_hash,
    ) is True


def test_oversized_password_verification_rejected(stored_hash):
    assert verify_password(
        "a" * 129,
        stored_hash,
    ) is False

def test_invalid_unicode_password_policy_rejected():
    with pytest.raises(PasswordPolicyError):
        validate_password("Synthetic Password \ud800")


def test_invalid_unicode_password_verification_rejected():
    assert not verify_password(
        "\ud800",
        "$argon2id$invalid",
    )