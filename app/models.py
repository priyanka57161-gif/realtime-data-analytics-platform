from sqlalchemy import Column, Integer, String, Float, DateTime, Index
from app.database import Base


class AnalyticsEvent(Base):
    __tablename__ = "analytics_events"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String(100), nullable=False, index=True)
    event_type = Column(String(100), nullable=False, index=True)
    value = Column(Float, nullable=False)
    category = Column(
        String(100),
        nullable=False,
        default="general",
        index=True
    )
    timestamp = Column(
        DateTime(timezone=True),
        nullable=False,
        index=True
    )

    __table_args__ = (
        Index("idx_event_category_time", "category", "timestamp"),
    )

    def __repr__(self):
        return (
            f"<AnalyticsEvent(id={self.id}, "
            f"type='{self.event_type}', value={self.value})>"
        )
