import logging

from app.services.kafka_consumer import EventConsumer
from app.services.event_processor import EventProcessor

logger = logging.getLogger(__name__)


class StreamingService:
    def __init__(self):
        self.consumer = EventConsumer()

    def start(self):
        return self.consumer.connect()

    def process_batch(self, max_events=100):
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

        result = EventProcessor.process_batch(events)

        self.consumer.commit()

        logger.info(
            "Batch completed: received=%s processed=%s rejected=%s",
            result["total_received"],
            result["processed"],
            result["rejected"],
        )

        return result

    def stop(self):
        self.consumer.close()
