from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.main import app


@pytest.fixture
def mock_db():
    session = MagicMock(spec=Session)

    def override_get_db():
        yield session

    app.dependency_overrides[get_db] = override_get_db

    try:
        yield session
    finally:
        app.dependency_overrides.pop(get_db, None)


def test_readiness_success(mock_db):
    mock_db.execute.return_value.scalar_one.return_value = 1

    with TestClient(app) as client:
        response = client.get("/api/v1/ready")

    assert response.status_code == 200

    assert response.json() == {
        "status": "ready",
        "database": "connected"
    }

    mock_db.execute.assert_called_once()


def test_readiness_database_unavailable(mock_db):
    mock_db.execute.side_effect = OperationalError(
        statement="SELECT 1",
        params=None,
        orig=Exception("Simulated database failure")
    )

    with TestClient(app) as client:
        response = client.get("/api/v1/ready")

    assert response.status_code == 503

    assert response.json() == {
        "status": "not_ready",
        "database": "unavailable"
    }


def test_health_independent_of_database(mock_db):
    mock_db.execute.side_effect = OperationalError(
        statement="SELECT 1",
        params=None,
        orig=Exception("Simulated database failure")
    )

    with TestClient(app) as client:
        response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

    mock_db.execute.assert_not_called()
