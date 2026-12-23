"""Unit tests for interactive owner provisioning."""

import argparse
import warnings

from types import SimpleNamespace
from unittest.mock import MagicMock
from uuid import uuid4

import pytest

from sqlalchemy.exc import SQLAlchemyError

from app.cli.commands import create_owner as command

from app.cli.safeguards import UnsafeDatabaseError

from app.modules.auth.provisioning_service import (
    OwnerAlreadyExistsError,
)


TEST_PASSWORD = "SyntheticOwnerPassword!2026"


@pytest.fixture
def cli(monkeypatch):

    guard = MagicMock()

    user_input = MagicMock(
        side_effect=[
            "Owner123",
            "Synthetic Owner",
            "CREATE",
        ]
    )

    password_input = MagicMock(
        side_effect=[
            TEST_PASSWORD,
            TEST_PASSWORD,
        ]
    )

    session_factory = MagicMock()

    db = (
        session_factory.begin
        .return_value
        .__enter__
        .return_value
    )

    provision = MagicMock(
        return_value=SimpleNamespace(
            user_id=uuid4(),
            username="owner123",
            full_name="Synthetic Owner",
            role_code="OWNER",
        )
    )

    monkeypatch.setattr(
        command,
        "require_development_database",
        guard,
    )

    monkeypatch.setattr(
        "builtins.input",
        user_input,
    )

    monkeypatch.setattr(
        command,
        "getpass",
        password_input,
    )

    monkeypatch.setattr(
        command,
        "SessionLocal",
        session_factory,
    )

    monkeypatch.setattr(
        command,
        "provision_initial_owner",
        provision,
    )

    return SimpleNamespace(
        guard=guard,
        user_input=user_input,
        password_input=password_input,
        session_factory=session_factory,
        provision=provision,
        db=db,
    )


def execute():

    return command.execute(
        argparse.Namespace()
    )


def test_successful_owner_creation(cli, capsys):

    assert execute() == 0

    cli.provision.assert_called_once_with(
        cli.db,
        username="owner123",
        full_name="Synthetic Owner",
        password=TEST_PASSWORD,
    )

    cli.session_factory.begin.assert_called_once()

    output = capsys.readouterr()

    assert "[SUCCESS]" in output.out

    assert TEST_PASSWORD not in output.out

    assert TEST_PASSWORD not in output.err


def test_unsafe_database_rejected(cli):

    cli.guard.side_effect = UnsafeDatabaseError(
        "Unsafe database."
    )

    assert execute() == 1

    cli.user_input.assert_not_called()

    cli.password_input.assert_not_called()

    cli.session_factory.begin.assert_not_called()


def test_password_mismatch(cli):

    cli.password_input.side_effect = [
        TEST_PASSWORD,
        "DifferentSyntheticPassword!2026",
    ]

    assert execute() == 1

    cli.provision.assert_not_called()

    cli.session_factory.begin.assert_not_called()


def test_creation_cancelled(cli):

    cli.user_input.side_effect = [
        "owner",
        "Synthetic Owner",
        "CANCEL",
    ]

    assert execute() == 1

    cli.session_factory.begin.assert_not_called()


def test_invalid_username(cli):

    cli.user_input.side_effect = [
        "ab",
    ]

    assert execute() == 1

    cli.password_input.assert_not_called()

    cli.provision.assert_not_called()


def test_invalid_full_name(cli):

    cli.user_input.side_effect = [
        "owner",
        "",
    ]

    assert execute() == 1

    cli.password_input.assert_not_called()

    cli.provision.assert_not_called()


@pytest.mark.parametrize(
    "exception",
    [KeyboardInterrupt, EOFError],
)
def test_interrupted_input(cli, exception):

    cli.user_input.side_effect = exception

    assert execute() == 1

    cli.session_factory.begin.assert_not_called()


def test_secure_password_input_unavailable(cli):

    def insecure_password_input(prompt):

        warnings.warn(
            "Password input cannot be hidden.",
            command.GetPassWarning,
        )

    cli.password_input.side_effect = (
        insecure_password_input
    )

    assert execute() == 1

    cli.session_factory.begin.assert_not_called()


def test_duplicate_owner_rejected(cli, capsys):

    cli.provision.side_effect = (
        OwnerAlreadyExistsError(
            "An owner account already exists."
        )
    )

    assert execute() == 1

    output = capsys.readouterr()

    assert "already exists" in output.err

    assert "[SUCCESS]" not in output.out


def test_invalid_password_rejected(cli, capsys):

    cli.provision.side_effect = ValueError(
        "Synthetic invalid password."
    )

    assert execute() == 1

    output = capsys.readouterr()

    assert "[ERROR]" in output.err

    assert "[SUCCESS]" not in output.out


def test_database_failure_sanitized(cli, capsys):

    cli.provision.side_effect = SQLAlchemyError(
        "Synthetic sensitive database details."
    )

    assert execute() == 1

    output = capsys.readouterr()

    assert "[ERROR]" in output.err

    assert (
        "Synthetic sensitive database details."
        not in output.err
    )

    assert "[SUCCESS]" not in output.out


def test_commit_failure_not_reported_as_success(
    cli,
    capsys,
):

    transaction = (
        cli.session_factory.begin.return_value
    )

    transaction.__exit__.side_effect = (
        SQLAlchemyError(
            "Synthetic commit failure."
        )
    )

    assert execute() == 1

    output = capsys.readouterr()

    assert "[SUCCESS]" not in output.out

    assert "[ERROR]" in output.err