import os
import time
import uuid

import pytest
import requests
from sqlalchemy import create_engine, text


if os.getenv("RUN_INTEGRATION_TESTS", "false").lower() != "true":
    pytest.skip(
        "Integration tests are disabled.",
        allow_module_level=True
    )


API_URL = os.getenv(
    "API_BASE_URL",
    "http://localhost:8000"
)

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://analytics_user:change_me@localhost:5432/analytics_db"
)


@pytest.fixture(scope="module")
def services_ready():
    deadline = time.time() + 120

    while time.time() < deadline:
        try:
            response = requests.get(
                f"{API_URL}/health",
                timeout=3
            )
            if response.status_code == 200:
                break
        except requests.RequestException:
            pass

        time.sleep(2)
    else:
        pytest.fail("API did not become ready within 120 seconds")

    engine = create_engine(DATABASE_URL)

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception as exc:
        engine.dispose()
        pytest.fail(f"PostgreSQL is not ready: {exc}")

    yield
    engine.dispose()


def test_api_health(services_ready):
    response = requests.get(
        f"{API_URL}/health",
        timeout=5
    )

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_event_ingestion_and_database_persistence(services_ready):
    unique_source = f"integration-{uuid.uuid4().hex[:10]}"

    payload = {
        "source": unique_source,
        "event_type": "integration_test",
        "value": 125.50,
        "category": "integration"
    }

    response = requests.post(
        f"{API_URL}/api/v1/events",
        json=payload,
        timeout=10
    )

    assert response.status_code == 202
    assert response.json()["status"] == "queued"

    engine = create_engine(DATABASE_URL)

    try:
        deadline = time.time() + 60
        saved_event = None

        while time.time() < deadline:
            with engine.connect() as connection:
                saved_event = connection.execute(
                    text("""
                        SELECT source, event_type, value, category
                        FROM analytics_events
                        WHERE source = :source
                    """),
                    {"source": unique_source}
                ).fetchone()

            if saved_event:
                break

            time.sleep(2)

        assert saved_event is not None, (
            "Event was not persisted by the Kafka worker."
        )

        assert saved_event.source == unique_source
        assert saved_event.event_type == "integration_test"
        assert float(saved_event.value) == pytest.approx(125.50)
        assert saved_event.category == "integration"

    finally:
        engine.dispose()
