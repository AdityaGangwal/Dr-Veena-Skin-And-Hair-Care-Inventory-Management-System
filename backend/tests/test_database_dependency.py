from contextlib import contextmanager
from unittest.mock import MagicMock, patch

import pytest
from sqlalchemy.orm import Session

from app.db.dependencies import get_db


def test_database_dependency_cleanup():
    mock_session = MagicMock(spec=Session)

    with patch(
        "app.db.dependencies.SessionLocal",
        return_value=mock_session
    ):
        database_context = contextmanager(get_db)

        with database_context() as session:
            assert session is mock_session

    mock_session.close.assert_called_once()
    mock_session.rollback.assert_not_called()
    mock_session.commit.assert_not_called()


def test_database_dependency_rollback_on_error():
    mock_session = MagicMock(spec=Session)

    with patch(
        "app.db.dependencies.SessionLocal",
        return_value=mock_session
    ):
        database_context = contextmanager(get_db)

        with pytest.raises(RuntimeError):
            with database_context() as session:
                assert session is mock_session

                raise RuntimeError(
                    "Simulated business operation failure"
                )

    mock_session.rollback.assert_called_once()
    mock_session.close.assert_called_once()
    mock_session.commit.assert_not_called()
