from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from datetime import datetime, timezone
from typing import Optional
import logging

from app.database import init_db, get_db
from app.models import AnalyticsEvent
from app.services.analytics import AnalyticsService
from app.services.kafka_producer import event_producer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Real-Time Data Analytics Platform",
    description=(
        "A real-time data ingestion, processing, "
        "validation and intelligent analytics platform."
    ),
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class EventRequest(BaseModel):
    source: str = Field(..., min_length=1, max_length=100)
    event_type: str = Field(..., min_length=1, max_length=100)
    value: float = Field(..., allow_inf_nan=False)
    category: Optional[str] = Field(
        default="general",
        max_length=100
    )


@app.on_event("startup")
def startup():
    try:
        init_db()
        logger.info("Database initialized successfully.")
    except Exception:
        logger.exception("Database initialization failed.")


@app.get("/")
def home():
    return {
        "message": "Real-Time Data Analytics Platform",
        "status": "running",
        "version": "1.0.0",
        "documentation": "/docs"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


@app.post("/api/v1/events", status_code=202)
def ingest_event(event: EventRequest):
    event_data = event.dict()
    event_data["timestamp"] = datetime.now(
        timezone.utc
    ).isoformat()

    try:
        published = event_producer.publish_event(event_data)

        if not published:
            raise HTTPException(
                status_code=503,
                detail="Kafka is unavailable. Event was not accepted."
            )

        return {
            "message": "Event accepted and published to Kafka",
            "status": "queued",
            "event": event_data
        }

    except HTTPException:
        raise

    except Exception as exc:
        logger.exception("Event ingestion failed")
        raise HTTPException(
            status_code=503,
            detail="Unable to publish event to Kafka"
        ) from exc


@app.get("/api/v1/analytics/summary")
def analytics_summary():
    try:
        return AnalyticsService.get_summary()
    except Exception as exc:
        logger.exception("Analytics summary failed")
        raise HTTPException(
            status_code=500,
            detail="Unable to generate analytics summary"
        ) from exc


@app.get("/api/v1/analytics/events")
def get_events(limit: int = 100):
    if limit < 1 or limit > 1000:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 1000"
        )

    try:
        db = get_db()
        try:
            records = (
                db.query(AnalyticsEvent)
                .order_by(AnalyticsEvent.id.desc())
                .limit(limit)
                .all()
            )

            return {
                "total_returned": len(records),
                "events": [
                    {
                        "id": item.id,
                        "source": item.source,
                        "event_type": item.event_type,
                        "value": item.value,
                        "category": item.category,
                        "timestamp": item.timestamp.isoformat()
                    }
                    for item in records
                ]
            }
        finally:
            db.close()

    except Exception as exc:
        logger.exception("Event retrieval failed")
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve events"
        ) from exc
