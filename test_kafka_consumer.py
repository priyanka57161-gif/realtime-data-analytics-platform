from unittest.mock import MagicMock, patch

import pytest

from app.services.kafka_consumer import EventConsumer


@patch("app.services.kafka_consumer.KafkaConsumer")
def test_connect_success(mock_kafka_consumer):
    consumer = EventConsumer()

    result = consumer.connect()

    assert result is True
    mock_kafka_consumer.assert_called_once()


@patch("app.services.kafka_consumer.KafkaConsumer")
def test_consume_events(mock_kafka_consumer):
    mock_instance = MagicMock()
    mock_instance.poll.return_value = {
        "partition-0": [
            MagicMock(value={"source": "website", "value": 100}),
            MagicMock(value={"source": "mobile_app", "value": 200}),
        ]
    }
    mock_kafka_consumer.return_value = mock_instance

    consumer = EventConsumer()
    consumer.connect()

    events = consumer.consume_events(max_events=10)

    assert len(events) == 2
    assert events[0]["source"] == "website"
    mock_instance.poll.assert_called_once_with(
        timeout_ms=1000,
        max_records=10
    )
    mock_instance.commit.assert_not_called()


@patch("app.services.kafka_consumer.KafkaConsumer")
def test_commit_offsets(mock_kafka_consumer):
    mock_instance = MagicMock()
    mock_kafka_consumer.return_value = mock_instance

    consumer = EventConsumer()
    consumer.connect()
    consumer.commit()

    mock_instance.commit.assert_called_once()


@patch("app.services.kafka_consumer.KafkaConsumer")
def test_close_consumer(mock_kafka_consumer):
    mock_instance = MagicMock()
    mock_kafka_consumer.return_value = mock_instance

    consumer = EventConsumer()
    consumer.connect()
    consumer.close()

    mock_instance.close.assert_called_once()
    assert consumer.consumer is None


def test_consume_without_connection():
    consumer = EventConsumer()

    with pytest.raises(RuntimeError):
        consumer.consume_events()


def test_invalid_batch_size():
    consumer = EventConsumer()
    consumer.consumer = MagicMock()

    with pytest.raises(ValueError):
        consumer.consume_events(max_events=0)


@patch("app.services.kafka_consumer.KafkaConsumer")
def test_consume_empty_batch(mock_kafka_consumer):
    mock_instance = MagicMock()
    mock_instance.poll.return_value = {}
    mock_kafka_consumer.return_value = mock_instance

    consumer = EventConsumer()
    consumer.connect()

    assert consumer.consume_events() == []
