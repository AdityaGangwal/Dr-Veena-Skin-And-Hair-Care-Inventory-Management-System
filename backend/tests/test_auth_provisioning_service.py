"""Unit tests for initial owner provisioning."""

from types import SimpleNamespace
from unittest.mock import MagicMock
from uuid import uuid4

import pytest

from app.modules.auth import provisioning_service as service


TEST_PASSWORD = "SyntheticOwnerPassword!2026"


@pytest.fixture
def db():

    session = MagicMock()

    session.in_transaction.return_value = True

    return session


@pytest.fixture
def owner_role():

    return SimpleNamespace(
        id=uuid4(),
        code="OWNER",
    )


@pytest.mark.parametrize(
    ("username", "expected"),
    [
        ("Admin", "admin"),
        ("  Owner123  ", "owner123"),
        ("veena.owner", "veena.owner"),
        ("veena_owner", "veena_owner"),
        ("veena-owner", "veena-owner"),
    ],
)
def test_valid_username(username, expected):

    assert service.normalize_owner_username(
        username
    ) == expected


@pytest.mark.parametrize(
    "username",
    [
        "",
        "ab",
        "a" * 51,
        "veena owner",
        "admin@123",
        "_admin",
        "admin!",
        None,
    ],
)
def test_invalid_username(username):

    with pytest.raises(
        service.InvalidOwnerDetailsError
    ):

        service.normalize_owner_username(username)


def test_full_name_normalization():

    assert service.normalize_owner_full_name(
        "  Synthetic Owner  "
    ) == "Synthetic Owner"


@pytest.mark.parametrize(
    "full_name",
    [
        "",
        "   ",
        "a" * 151,
        "Owner\x00Name",
        "Owner\nName",
        None,
    ],
)
def test_invalid_full_name(full_name):

    with pytest.raises(
        service.InvalidOwnerDetailsError
    ):

        service.normalize_owner_full_name(full_name)


def test_missing_owner_role(db):

    db.scalar.return_value = None

    with pytest.raises(
        service.OwnerRoleNotFoundError
    ):

        service.provision_initial_owner(
            db,
            username="owner",
            full_name="Synthetic Owner",
            password=TEST_PASSWORD,
        )

    db.add.assert_not_called()


def test_existing_owner_rejected(db, owner_role):

    db.scalar.side_effect = [
        owner_role,
        uuid4(),
    ]

    with pytest.raises(
        service.OwnerAlreadyExistsError
    ):

        service.provision_initial_owner(
            db,
            username="owner",
            full_name="Synthetic Owner",
            password=TEST_PASSWORD,
        )

    db.add.assert_not_called()


def test_existing_username_rejected(db, owner_role):

    db.scalar.side_effect = [
        owner_role,
        None,
        uuid4(),
    ]

    with pytest.raises(
        service.UsernameAlreadyExistsError
    ):

        service.provision_initial_owner(
            db,
            username="owner",
            full_name="Synthetic Owner",
            password=TEST_PASSWORD,
        )

    db.add.assert_not_called()


def test_transaction_required(db):

    db.in_transaction.return_value = False

    with pytest.raises(RuntimeError):

        service.provision_initial_owner(
            db,
            username="owner",
            full_name="Synthetic Owner",
            password=TEST_PASSWORD,
        )

    db.scalar.assert_not_called()


def test_successful_owner_provisioning(
    db,
    owner_role,
    monkeypatch,
):

    db.scalar.side_effect = [
        owner_role,
        None,
        None,
    ]

    user_id = uuid4()

    password_hasher = MagicMock(
        return_value="$argon2id$synthetic-hash"
    )

    monkeypatch.setattr(
        service,
        "hash_password",
        password_hasher,
    )

    def simulate_flush():

        user = db.add.call_args.args[0]

        user.id = user_id

    db.flush.side_effect = simulate_flush

    result = service.provision_initial_owner(
        db,
        username="  Owner123  ",
        full_name="  Synthetic Owner  ",
        password=TEST_PASSWORD,
    )

    user = db.add.call_args.args[0]

    assert user.id == user_id

    assert user.username == "owner123"

    assert user.full_name == "Synthetic Owner"

    assert user.role_id == owner_role.id

    assert user.is_active is True

    assert user.password_hash == (
        "$argon2id$synthetic-hash"
    )

    password_hasher.assert_called_once_with(
        TEST_PASSWORD
    )

    assert result.user_id == user_id

    assert result.username == "owner123"

    assert result.role_code == "OWNER"

    assert not hasattr(result, "password")

    assert not hasattr(result, "password_hash")

    db.flush.assert_called_once()

    db.commit.assert_not_called()

    db.rollback.assert_not_called()


def test_password_validation_failure(
    db,
    owner_role,
    monkeypatch,
):

    db.scalar.side_effect = [
        owner_role,
        None,
        None,
    ]

    monkeypatch.setattr(
        service,
        "hash_password",
        MagicMock(
            side_effect=ValueError(
                "Invalid password."
            )
        ),
    )

    with pytest.raises(ValueError):

        service.provision_initial_owner(
            db,
            username="owner",
            full_name="Synthetic Owner",
            password="short",
        )

    db.add.assert_not_called()

    db.flush.assert_not_called()


def test_owner_role_is_locked(db):

    from sqlalchemy.dialects import postgresql

    db.scalar.return_value = None

    with pytest.raises(
        service.OwnerRoleNotFoundError
    ):

        service.provision_initial_owner(
            db,
            username="owner",
            full_name="Synthetic Owner",
            password=TEST_PASSWORD,
        )

    statement = db.scalar.call_args.args[0]

    sql = str(
        statement.compile(
            dialect=postgresql.dialect()
        )
    )

    assert "FOR UPDATE" in sql