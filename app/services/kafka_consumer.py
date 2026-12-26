import json
import os
import logging

from kafka import KafkaConsumer
from kafka.errors import KafkaError

logger = logging.getLogger(__name__)


class EventConsumer:
    def __init__(self):
        self.bootstrap_servers = os.getenv(
            "KAFKA_BOOTSTRAP_SERVERS",
            "localhost:9092"
        )
        self.topic = os.getenv(
            "KAFKA_TOPIC",
            "analytics-events"
        )
        self.group_id = os.getenv(
            "KAFKA_CONSUMER_GROUP",
            "analytics-consumer-group"
        )
        self.consumer = None

    def connect(self):
        try:
            self.consumer = KafkaConsumer(
                self.topic,
                bootstrap_servers=self.bootstrap_servers.split(","),
                auto_offset_reset="earliest",
                enable_auto_commit=False,
                group_id=self.group_id,
                value_deserializer=lambda value: json.loads(
                    value.decode("utf-8")
                ),
                consumer_timeout_ms=1000,
                max_poll_records=100
            )

            logger.info("Kafka consumer connected successfully")
            return True

        except Exception:
            logger.exception("Kafka consumer connection failed")
            self.consumer = None
            return False

    def consume_events(self, max_events=100):
        if self.consumer is None:
            raise RuntimeError("Kafka consumer is not connected")

        if max_events < 1:
            raise ValueError("max_events must be greater than zero")

        try:
            records = self.consumer.poll(
                timeout_ms=1000,
                max_records=max_events
            )

            events = []

            for messages in records.values():
                for message in messages:
                    events.append(message.value)

            return events

        except KafkaError:
            logger.exception("Error while consuming Kafka events")
            raise

    def commit(self):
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
