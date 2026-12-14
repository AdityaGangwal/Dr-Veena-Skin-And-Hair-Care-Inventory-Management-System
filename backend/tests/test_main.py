from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to Veena Business OS API",
        "version": "0.1.0",
    }


def test_health_endpoint():
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "service": "veena-business-os-backend",
        "version": "0.1.0",
    }


def test_unknown_endpoint():
    response = client.get("/api/v1/nonexistent")

    assert response.status_code == 404


def test_openapi_documentation():
    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert response.json()["info"]["title"] == "Veena Business OS API"
    assert "/api/v1/health" in response.json()["paths"]
