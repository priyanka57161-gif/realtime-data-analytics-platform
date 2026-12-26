import logging
import time

from app.services.streaming import StreamingService

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

INITIAL_RETRY_DELAY = 2
MAX_RETRY_DELAY = 30


def connect_with_retry(streaming_service):
    retry_delay = INITIAL_RETRY_DELAY

    while True:
        if streaming_service.start():
            logger.info("Successfully connected to Kafka.")
            return True

        logger.warning(
            "Kafka connection failed. Retrying in %s seconds.",
            retry_delay
        )

        time.sleep(retry_delay)

        retry_delay = min(
            retry_delay * 2,
            MAX_RETRY_DELAY
        )


def main():
    streaming_service = StreamingService()

    try:
        if not connect_with_retry(streaming_service):
            return

        logger.info("Kafka streaming worker started.")

        while True:
            try:
                result = streaming_service.process_batch(
                    max_events=100
                )

                if result["total_received"] == 0:
                    time.sleep(1)

            except Exception:
                logger.exception(
                    "Error while processing event batch."
                )
                time.sleep(2)

    except KeyboardInterrupt:
        logger.info("Worker shutdown requested.")

    finally:
        streaming_service.stop()
        logger.info("Kafka streaming worker stopped.")


if __name__ == "__main__":
    main()
