from datetime import datetime, timezone

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.services.event_processor as processor_module
from app.database import Base
from app.models import AnalyticsEvent
from app.services.event_processor import EventProcessor


@pytest.fixture
def test_database(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    TestSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    monkeypatch.setattr(
        processor_module,
        "SessionLocal",
        TestSessionLocal,
    )

    yield TestSessionLocal

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_process_valid_event(test_database):
    event = {
        "source": "website",
        "event_type": "purchase",
        "value": 250.50,
        "category": "sales",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

    result = EventProcessor.process_batch([event])

    assert result["total_received"] == 1
    assert result["processed"] == 1
    assert result["rejected"] == 0

    db = test_database()
    try:
        assert db.query(AnalyticsEvent).count() == 1
    finally:
        db.close()


def test_reject_invalid_event(test_database):
    event = {
        "source": "",
        "event_type": "purchase",
        "value": 100,
    }

    result = EventProcessor.process_batch([event])

    assert result["total_received"] == 1
    assert result["processed"] == 0
    assert result["rejected"] == 1

    db = test_database()
    try:
        assert db.query(AnalyticsEvent).count() == 0
    finally:
        db.close()


def test_process_empty_batch(test_database):
    result = EventProcessor.process_batch([])

    assert result["total_received"] == 0
    assert result["processed"] == 0
    assert result["rejected"] == 0
    assert result["errors"] == []


def test_process_multiple_events(test_database):
    events = [
        {
            "source": "website",
            "event_type": "page_view",
            "value": 10,
            "category": "engagement",
        },
        {
            "source": "mobile_app",
            "event_type": "purchase",
            "value": 500,
            "category": "sales",
        },
    ]

    result = EventProcessor.process_batch(events)

    assert result["total_received"] == 2
    assert result["processed"] == 2
    assert result["rejected"] == 0

    db = test_database()
    try:
        assert db.query(AnalyticsEvent).count() == 2
    finally:
        db.close()


def test_reject_non_list_input():
    with pytest.raises(TypeError):
        EventProcessor.process_batch({"source": "website"})


def test_process_event_without_timestamp(test_database):
    event = {
        "source": "website",
        "event_type": "page_view",
        "value": 25,
        "category": "engagement",
    }

    result = EventProcessor.process_batch([event])

    assert result["processed"] == 1
    assert result["rejected"] == 0

    db = test_database()
    try:
        record = db.query(AnalyticsEvent).first()
        assert record is not None
        assert record.timestamp is not None
    finally:
        db.close()
