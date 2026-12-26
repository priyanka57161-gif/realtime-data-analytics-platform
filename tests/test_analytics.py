from datetime import datetime, timezone

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.services.analytics as analytics_module
from app.database import Base
from app.models import AnalyticsEvent
from app.services.analytics import AnalyticsService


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
        analytics_module,
        "SessionLocal",
        TestSessionLocal,
    )

    yield TestSessionLocal

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_analytics_summary_with_events(test_database):
    db = test_database()

    try:
        event = AnalyticsEvent(
            source="website",
            event_type="purchase",
            value=250.50,
            category="sales",
            timestamp=datetime.now(timezone.utc),
        )

        db.add(event)
        db.commit()
    finally:
        db.close()

    summary = AnalyticsService.get_summary()

    assert isinstance(summary, dict)
    assert len(summary) > 0


def test_analytics_summary_without_events(test_database):
    summary = AnalyticsService.get_summary()

    assert isinstance(summary, dict)
    assert len(summary) > 0
