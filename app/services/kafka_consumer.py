import json
import os
import logging

from kafka import KafkaConsumer
from kafka.errors import KafkaError

logger = logging.getLogger(__name__)


class EventConsumer:
    def __init__(self):
        self.bootstrap_servers = os.getenv(
            "KAFKA_BOOTSTRAP_SERVERS", "localhost:9092"
        )
        self.topic = os.getenv("KAFKA_TOPIC", "analytics-events")
        self.consumer = None

    def connect(self):
        try:
            self.consumer = KafkaConsumer(
                self.topic,
                bootstrap_servers=self.bootstrap_servers,
                auto_offset_reset="earliest",
                enable_auto_commit=False,
                group_id="analytics-consumer-group",
                value_deserializer=lambda value: json.loads(
                    value.decode("utf-8")
                ),
                consumer_timeout_ms=1000,
            )
            logger.info("Kafka consumer connected successfully")
            return True

        except KafkaError:
            logger.exception("Kafka consumer connection failed")
            self.consumer = None
            return False

    def consume_events(self, max_events=100):
        if self.consumer is None:
            raise RuntimeError("Kafka consumer is not connected")

        events = []

        try:
            for message in self.consumer:
                events.append(message.value)

                if len(events) >= max_events:
                    break

        except KafkaError:
            logger.exception("Error while consuming Kafka events")
            raise

        return events

    def commit(self):
        """Commit offsets only after successful database processing."""
        if self.consumer is None:
            raise RuntimeError("Kafka consumer is not connected")

        try:
            self.consumer.commit()
            logger.info("Kafka offsets committed successfully")
        except KafkaError:
            logger.exception("Kafka offset commit failed")
            raise

    def close(self):
        if self.consumer is not None:
            self.consumer.close()
            self.consumer = None
            logger.info("Kafka consumer closed")
