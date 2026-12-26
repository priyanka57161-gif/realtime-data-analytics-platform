from unittest.mock import MagicMock, patch

import pytest

from app.worker import connect_with_retry


@patch("app.worker.time.sleep")
def test_successful_first_connection(mock_sleep):
    service = MagicMock()
    service.start.return_value = True

    result = connect_with_retry(service)

    assert result is True
    service.start.assert_called_once()
    mock_sleep.assert_not_called()


@patch("app.worker.time.sleep")
def test_retry_after_connection_failure(mock_sleep):
    service = MagicMock()
    service.start.side_effect = [False, True]

    result = connect_with_retry(service)

    assert result is True
    assert service.start.call_count == 2
    mock_sleep.assert_called_once_with(2)


@patch("app.worker.time.sleep")
def test_exponential_backoff(mock_sleep):
    service = MagicMock()
    service.start.side_effect = [False, False, False, True]

    result = connect_with_retry(service)

    assert result is True
    assert service.start.call_count == 4

    assert [
        call.args[0] for call in mock_sleep.call_args_list
    ] == [2, 4, 8]


@patch("app.worker.time.sleep")
def test_retry_delay_is_capped_at_maximum(mock_sleep):
    service = MagicMock()
    service.start.side_effect = [False] * 6 + [True]

    result = connect_with_retry(service)

    assert result is True

    assert [
        call.args[0] for call in mock_sleep.call_args_list
    ] == [2, 4, 8, 16, 30, 30]


@patch("app.worker.time.sleep")
def test_retry_continues_until_connection_succeeds(mock_sleep):
    service = MagicMock()
    service.start.side_effect = [False] * 10 + [True]

    result = connect_with_retry(service)

    assert result is True
    assert service.start.call_count == 11
    assert mock_sleep.call_count == 10
