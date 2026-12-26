import os
import json
import logging
from kafka import KafkaConsumer
from kafka.errors import KafkaError

logger = logging.getLogger(__name__)

KAFKA_SERVERS = os.getenv(
    "KAFKA_BOOTSTRAP_SERVERS",
    "localhost:9092"
)

KAFKA_TOPIC = os.getenv(
    "KAFKA_TOPIC",
    "analytics-events"
)


class EventConsumer:

    def __init__(self):
        self.consumer = None

    def connect(self):
        try:
            self.consumer = KafkaConsumer(
                KAFKA_TOPIC,
                bootstrap_servers=KAFKA_SERVERS.split(","),
                auto_offset_reset="earliest",
                enable_auto_commit=False,
                group_id="analytics-consumer-group",
                value_deserializer=lambda message: json.loads(
                    message.decode("utf-8")
                ),
                consumer_timeout_ms=1000
            )
            logger.info("Kafka consumer connected.")
            return True

        except Exception:
            logger.exception("Kafka consumer connection failed.")
            self.consumer = None
            return False

    def consume_events(self, max_events=100):
        if self.consumer is None:
            if not self.connect():
                return []

        events = []

        try:
            for message in self.consumer:
                events.append(message.value)

                if len(events) >= max_events:
                    break

            if events:
                self.consumer.commit()

            return events

        except KafkaError:
            logger.exception("Kafka consumption failed.")
            return events

        except Exception:
            logger.exception("Unexpected consumer error.")
            return events

    def close(self):
        if self.consumer is not None:
            self.consumer.close()
            self.consumer = None
