import os
import json
import logging
from kafka import KafkaProducer
from kafka.errors import KafkaError

logger = logging.getLogger(__name__)

KAFKA_BOOTSTRAP_SERVERS = os.getenv(
    "KAFKA_BOOTSTRAP_SERVERS",
    "localhost:9092"
)

TOPIC_NAME = os.getenv(
    "KAFKA_TOPIC",
    "analytics-events"
)


class EventProducer:

    def __init__(self):
        self.producer = None

    def connect(self):
        try:
            self.producer = KafkaProducer(
                bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS.split(","),
                value_serializer=lambda value: json.dumps(
                    value
                ).encode("utf-8"),
                acks="all",
                retries=5,
                max_block_ms=3000
            )
            logger.info("Kafka producer connected.")
            return True

        except Exception:
            logger.exception("Kafka connection failed.")
            self.producer = None
            return False

    def publish_event(self, event):
        if self.producer is None:
            if not self.connect():
                return False

        try:
            future = self.producer.send(
                TOPIC_NAME,
                value=event
            )
            future.get(timeout=10)

            logger.info("Event published to Kafka.")
            return True

        except KafkaError:
            logger.exception("Kafka event publishing failed.")
            return False

        except Exception:
            logger.exception("Unexpected Kafka publishing error.")
            return False

    def close(self):
        if self.producer is not None:
            self.producer.flush()
            self.producer.close()
            self.producer = None


event_producer = EventProducer()
