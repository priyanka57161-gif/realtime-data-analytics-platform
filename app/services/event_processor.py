import logging
from datetime import datetime, timezone

from app.database import SessionLocal
from app.models import AnalyticsEvent
from app.services.validator import EventValidator

logger = logging.getLogger(__name__)


class EventProcessor:

    @staticmethod
    def process_batch(events):

        if not isinstance(events, list):
            raise TypeError("Events must be provided as a list.")

        if not events:
            return {
                "total_received": 0,
                "processed": 0,
                "rejected": 0,
                "errors": []
            }

        db = SessionLocal()

        processed = 0
        rejected = 0
        errors = []

        try:
            for event in events:

                validation = EventValidator.validate(event)

                if not validation["valid"]:
                    rejected += 1
                    errors.append({
                        "event": event,
                        "errors": validation["errors"]
                    })
                    continue

                try:
                    timestamp = event.get("timestamp")

                    if timestamp:
                        timestamp = datetime.fromisoformat(
                            timestamp.replace("Z", "+00:00")
                        )
                    else:
                        timestamp = datetime.now(timezone.utc)

                    if timestamp.tzinfo is None:
                        timestamp = timestamp.replace(
                            tzinfo=timezone.utc
                        )

                    record = AnalyticsEvent(
                        source=event["source"].strip(),
                        event_type=event["event_type"].strip(),
                        value=float(event["value"]),
                        category=event.get(
                            "category", "general"
                        ).strip(),
                        timestamp=timestamp
                    )

                    db.add(record)
                    processed += 1

                except (ValueError, TypeError, AttributeError) as exc:
                    rejected += 1
                    errors.append({
                        "event": event,
                        "errors": [str(exc)]
                    })

            db.commit()

            logger.info(
                "Batch processed: received=%s processed=%s rejected=%s",
                len(events),
                processed,
                rejected
            )

            return {
                "total_received": len(events),
                "processed": processed,
                "rejected": rejected,
                "errors": errors
            }

        except Exception:
            db.rollback()
            logger.exception("Batch processing failed.")
            raise

        finally:
            db.close()
