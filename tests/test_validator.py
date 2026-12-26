import pytest

from app.services.validator import EventValidator


@pytest.fixture
def valid_event():
    return {
        "source": "website",
        "event_type": "page_view",
        "value": 250.50,
        "category": "engagement",
    }


def test_valid_event(valid_event):
    result = EventValidator.validate(valid_event)

    assert result["valid"] is True
    assert result["errors"] == []


def test_missing_source():
    event = {
        "event_type": "purchase",
        "value": 100,
    }

    result = EventValidator.validate(event)

    assert result["valid"] is False
    assert len(result["errors"]) > 0


def test_missing_event_type():
    event = {
        "source": "website",
        "value": 100,
    }

    result = EventValidator.validate(event)

    assert result["valid"] is False


def test_missing_value():
    event = {
        "source": "website",
        "event_type": "click",
    }

    result = EventValidator.validate(event)

    assert result["valid"] is False


@pytest.mark.parametrize(
    "invalid_value",
    ["invalid", None, float("inf"), float("-inf"), float("nan")],
)
def test_invalid_event_value(valid_event, invalid_value):
    valid_event["value"] = invalid_value

    result = EventValidator.validate(valid_event)

    assert result["valid"] is False


def test_empty_source(valid_event):
    valid_event["source"] = "   "

    result = EventValidator.validate(valid_event)

    assert result["valid"] is False


def test_empty_event_type(valid_event):
    valid_event["event_type"] = ""

    result = EventValidator.validate(valid_event)

    assert result["valid"] is False


def test_invalid_event_input():
    result = EventValidator.validate("invalid")

    assert result["valid"] is False


def test_unexpected_field(valid_event):
    valid_event["unexpected"] = "data"

    result = EventValidator.validate(valid_event)

    assert result["valid"] is False
