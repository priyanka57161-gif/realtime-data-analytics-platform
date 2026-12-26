import argparse
import logging
import random
import time
from datetime import datetime, timezone

from app.services.kafka_producer import EventProducer


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)

SOURCES = ["website", "mobile_app", "iot_device", "payment_service"]
EVENT_TYPES = ["page_view", "click", "purchase", "login", "sensor_reading"]
CATEGORIES = ["sales", "engagement", "operations", "monitoring"]


def generate_event():
    return {
        "source": random.choice(SOURCES),
        "event_type": random.choice(EVENT_TYPES),
        "value": round(random.uniform(1, 1000), 2),
        "category": random.choice(CATEGORIES),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def main():
    parser = argparse.ArgumentParser(
        description="Generate sample real-time analytics events."
    )
    parser.add_argument(
        "--count",
        type=int,
        default=100,
        help="Number of events to generate. Use 0 for continuous generation.",
    )
    parser.add_argument(
        "--interval",
        type=float,
        default=1.0,
        help="Delay between events in seconds.",
    )
    args = parser.parse_args()

    if args.count < 0 or args.interval < 0:
        parser.error("Count and interval cannot be negative.")

    producer = EventProducer()

    try:
        producer.connect()
        logger.info("Starting event generation...")

        generated = 0

        while args.count == 0 or generated < args.count:
            event = generate_event()
            producer.publish_event(event)
            generated += 1

            logger.info("Generated event %s: %s", generated, event)

            if args.count == 0 or generated < args.count:
                time.sleep(args.interval)

        logger.info("Completed. Total events generated: %s", generated)

    except KeyboardInterrupt:
        logger.info("Event generation stopped by user.")

    except Exception:
        logger.exception("Event generation failed.")
        raise

    finally:
        producer.close()


if __name__ == "__main__":
    main()
