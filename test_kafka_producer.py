from unittest.mock import MagicMock, patch

from app.services.kafka_producer import EventProducer


@patch("app.services.kafka_producer.KafkaProducer")
def test_connect_success(mock_kafka_producer):
    producer = EventProducer()

    result = producer.connect()

    assert result is True
    mock_kafka_producer.assert_called_once()


@patch("app.services.kafka_producer.KafkaProducer")
def test_publish_event_success(mock_kafka_producer):
    mock_instance = MagicMock()
    mock_instance.send.return_value = MagicMock()
    mock_kafka_producer.return_value = mock_instance

    producer = EventProducer()
    producer.connect()

    event = {
        "source": "website",
        "event_type": "purchase",
        "value": 250,
        "category": "sales",
    }

    producer.publish_event(event)

    mock_instance.send.assert_called_once()


@patch("app.services.kafka_producer.KafkaProducer")
def test_close_producer(mock_kafka_producer):
    mock_instance = MagicMock()
    mock_kafka_producer.return_value = mock_instance

    producer = EventProducer()
    producer.connect()
    producer.close()

    mock_instance.close.assert_called_once()
