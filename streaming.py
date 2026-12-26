import logging

from app.services.kafka_consumer import EventConsumer
from app.services.event_processor import EventProcessor

logger = logging.getLogger(__name__)


class StreamingService:
    def __init__(self):
        self.consumer = EventConsumer()

    def start(self):
        """Connect to Kafka."""
        return self.consumer.connect()

    def process_batch(self, max_events=100):
        """
        Consume events, persist them, and commit Kafka offsets
        only after successful database processing.
        """
        if self.consumer.consumer is None:
            raise RuntimeError("Streaming service is not connected")

        events = self.consumer.consume_events(max_events=max_events)

        if not events:
            return {
                "total_received": 0,
                "processed": 0,
                "rejected": 0,
                "errors": [],
            }

        # Database processing must succeed before acknowledging Kafka offsets.
        result = EventProcessor.process_batch(events)

        # If database processing raises an exception, this line is not reached.
        self.consumer.commit()

        logger.info(
            "Streaming batch completed: received=%s processed=%s rejected=%s",
            result["total_received"],
            result["processed"],
            result["rejected"],
        )

        return result

    def stop(self):
        """Close the Kafka consumer."""
        self.consumer.close()
