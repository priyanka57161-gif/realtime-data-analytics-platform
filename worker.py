import logging
import time

from app.services.streaming import StreamingService

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


def main():
    streaming_service = StreamingService()

    if not streaming_service.start():
        logger.error("Unable to connect to Kafka. Worker stopped.")
        return

    logger.info("Kafka streaming worker started.")

    try:
        while True:
            try:
                result = streaming_service.process_batch(
                    max_events=100
                )

                if result["total_received"] == 0:
                    time.sleep(1)

            except Exception:
                logger.exception("Error while processing event batch.")
                time.sleep(2)

    except KeyboardInterrupt:
        logger.info("Worker shutdown requested.")

    finally:
        streaming_service.stop()
        logger.info("Kafka streaming worker stopped.")


if __name__ == "__main__":
    main()
