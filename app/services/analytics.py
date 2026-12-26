
from sqlalchemy import func
from app.database import SessionLocal
from app.models import AnalyticsEvent


class AnalyticsService:

    @staticmethod
    def get_summary():
        db = SessionLocal()

        try:
            total_events = (
                db.query(func.count(AnalyticsEvent.id)).scalar() or 0
            )

            total_value = (
                db.query(func.sum(AnalyticsEvent.value)).scalar() or 0
            )

            average_value = (
                db.query(func.avg(AnalyticsEvent.value)).scalar() or 0
            )

            unique_sources = (
                db.query(
                    func.count(
                        func.distinct(AnalyticsEvent.source)
                    )
                ).scalar() or 0
            )

            category_data = (
                db.query(
                    AnalyticsEvent.category,
                    func.count(AnalyticsEvent.id).label("event_count"),
                    func.sum(AnalyticsEvent.value).label("total_value")
                )
                .group_by(AnalyticsEvent.category)
                .all()
            )

            event_type_data = (
                db.query(
                    AnalyticsEvent.event_type,
                    func.count(AnalyticsEvent.id).label("count")
                )
                .group_by(AnalyticsEvent.event_type)
                .all()
            )

            return {
                "total_events": total_events,
                "total_value": round(float(total_value), 2),
                "average_value": round(float(average_value), 2),
                "unique_sources": unique_sources,
                "categories": [
                    {
                        "category": row.category,
                        "event_count": row.event_count,
                        "total_value": round(float(row.total_value or 0), 2)
                    }
                    for row in category_data
                ],
                "event_types": [
                    {
                        "event_type": row.event_type,
                        "count": row.count
                    }
                    for row in event_type_data
                ]
            }

        finally:
            db.close()
