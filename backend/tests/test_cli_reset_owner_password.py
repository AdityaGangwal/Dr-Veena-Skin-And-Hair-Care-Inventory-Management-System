"""Tests for the owner password recovery CLI."""

import argparse
import warnings

from types import SimpleNamespace
from unittest.mock import MagicMock
from uuid import uuid4

import pytest

from sqlalchemy.exc import SQLAlchemyError

from app.cli.commands import (
    reset_owner_password as command,
)

from app.cli.safeguards import UnsafeDatabaseError

from app.modules.auth.recovery_service import (
    OwnerNotFoundError,
    InactiveOwnerError,
)


NEW_PASSWORD = "SyntheticRecoveryPassword!2026"


@pytest.fixture
def cli(monkeypatch):

    guard = MagicMock()

    user_input = MagicMock(
        side_effect=[
            "Owner",
            "RESET",
        ]
    )

    password_input = MagicMock(
        side_effect=[
            NEW_PASSWORD,
            NEW_PASSWORD,
        ]
    )

    session_factory = MagicMock()

    db = (
        session_factory.begin
        .return_value
        .__enter__
        .return_value
    )

    recovery = MagicMock(
        return_value=SimpleNamespace(
            user_id=uuid4(),
            username="owner",
            revoked_sessions=3,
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
        "reset_owner_password",
        recovery,
    )

    return SimpleNamespace(
        guard=guard,
        user_input=user_input,
        password_input=password_input,
        session_factory=session_factory,
        recovery=recovery,
        db=db,
    )


def execute():

    return command.execute(
        argparse.Namespace()
    )


def test_successful_recovery(cli, capsys):

    assert execute() == 0

    cli.recovery.assert_called_once_with(
        cli.db,
        username="owner",
        new_password=NEW_PASSWORD,
    )

    output = capsys.readouterr()

    assert "[SUCCESS]" in output.out

    assert "Revoked sessions: 3" in output.out

    assert NEW_PASSWORD not in output.out

    assert NEW_PASSWORD not in output.err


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
        NEW_PASSWORD,
        "DifferentSyntheticPassword!2026",
    ]

    assert execute() == 1

    cli.recovery.assert_not_called()

    cli.session_factory.begin.assert_not_called()


def test_recovery_cancelled(cli):

    cli.user_input.side_effect = [
        "owner",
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


@pytest.mark.parametrize(
    "exception",
    [KeyboardInterrupt, EOFError],
)
def test_interrupted_input(cli, exception):

    cli.user_input.side_effect = exception

    assert execute() == 1

    cli.session_factory.begin.assert_not_called()


def test_insecure_password_input_rejected(cli):

    def insecure_input(prompt):

        warnings.warn(
            "Password input cannot be hidden.",
            command.GetPassWarning,
        )

    cli.password_input.side_effect = insecure_input

    assert execute() == 1

    cli.session_factory.begin.assert_not_called()


def test_missing_owner_rejected(cli, capsys):

    cli.recovery.side_effect = OwnerNotFoundError(
        "Owner account not found."
    )

    assert execute() == 1

    output = capsys.readouterr()

    assert "Owner account not found." in output.err

    assert "[SUCCESS]" not in output.out


def test_inactive_owner_rejected(cli, capsys):

    cli.recovery.side_effect = InactiveOwnerError(
        "Inactive owner accounts cannot be recovered."
    )

    assert execute() == 1

    output = capsys.readouterr()

    assert "Inactive owner" in output.err

    assert "[SUCCESS]" not in output.out


def test_invalid_password_rejected(cli, capsys):

    cli.recovery.side_effect = ValueError(
        "Synthetic invalid password."
    )

    assert execute() == 1

    output = capsys.readouterr()

    assert "[ERROR]" in output.err

    assert "[SUCCESS]" not in output.out


def test_database_failure_sanitized(cli, capsys):

    cli.recovery.side_effect = SQLAlchemyError(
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