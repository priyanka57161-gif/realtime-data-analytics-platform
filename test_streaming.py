from unittest.mock import MagicMock, patch

import pytest

from app.services.streaming import StreamingService


@patch("app.services.streaming.EventProcessor.process_batch")
@patch("app.services.streaming.EventConsumer")
def test_successful_batch_processing(
    mock_consumer_class,
    mock_process_batch,
):
    mock_consumer = mock_consumer_class.return_value
    mock_consumer.consumer = MagicMock()
    mock_consumer.consume_events.return_value = [
        {"source": "website", "event_type": "click", "value": 100}
    ]

    mock_process_batch.return_value = {
        "total_received": 1,
        "processed": 1,
        "rejected": 0,
        "errors": [],
    }

    service = StreamingService()
    result = service.process_batch()

    assert result["processed"] == 1
    mock_process_batch.assert_called_once()
    mock_consumer.commit.assert_called_once()


@patch("app.services.streaming.EventProcessor.process_batch")
@patch("app.services.streaming.EventConsumer")
def test_offsets_not_committed_on_processing_failure(
    mock_consumer_class,
    mock_process_batch,
):
    mock_consumer = mock_consumer_class.return_value
    mock_consumer.consumer = MagicMock()
    mock_consumer.consume_events.return_value = [
        {"source": "website", "event_type": "click", "value": 100}
    ]

    mock_process_batch.side_effect = RuntimeError(
        "Database processing failed"
    )

    service = StreamingService()

    with pytest.raises(RuntimeError):
        service.process_batch()

    mock_consumer.commit.assert_not_called()


@patch("app.services.streaming.EventConsumer")
def test_empty_batch_does_not_commit(mock_consumer_class):
    mock_consumer = mock_consumer_class.return_value
    mock_consumer.consumer = MagicMock()
    mock_consumer.consume_events.return_value = []

    service = StreamingService()
    result = service.process_batch()

    assert result["total_received"] == 0
    assert result["processed"] == 0
    assert result["rejected"] == 0
    mock_consumer.commit.assert_not_called()


@patch("app.services.streaming.EventConsumer")
def test_start_streaming_service(mock_consumer_class):
    mock_consumer = mock_consumer_class.return_value
    mock_consumer.connect.return_value = True

    service = StreamingService()

    assert service.start() is True
    mock_consumer.connect.assert_called_once()


@patch("app.services.streaming.EventConsumer")
def test_stop_streaming_service(mock_consumer_class):
    mock_consumer = mock_consumer_class.return_value

    service = StreamingService()
    service.stop()

    mock_consumer.close.assert_called_once()


@patch("app.services.streaming.EventConsumer")
def test_process_batch_without_connection(mock_consumer_class):
    mock_consumer = mock_consumer_class.return_value
    mock_consumer.consumer = None

    service = StreamingService()

    with pytest.raises(RuntimeError, match="not connected"):
        service.process_batch()

    mock_consumer.consume_events.assert_not_called()


@patch("app.services.streaming.EventProcessor.process_batch")
@patch("app.services.streaming.EventConsumer")
def test_custom_batch_size(
    mock_consumer_class,
    mock_process_batch,
):
    mock_consumer = mock_consumer_class.return_value
    mock_consumer.consumer = MagicMock()
    mock_consumer.consume_events.return_value = []

    service = StreamingService()
    service.process_batch(max_events=25)

    mock_consumer.consume_events.assert_called_once_with(
        max_events=25
    )
    mock_process_batch.assert_not_called()
