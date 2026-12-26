import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_root_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200
    assert isinstance(response.json(), dict)


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert isinstance(response.json(), dict)


def test_create_event_with_empty_payload(client):
    response = client.post(
        "/api/v1/events",
        json={},
    )

    assert response.status_code == 422


def test_create_event_with_missing_required_fields(client):
    response = client.post(
        "/api/v1/events",
        json={
            "source": "website",
        },
    )

    assert response.status_code == 422
