import pytest
from datetime import datetime, timezone
from streamstats.models import validate_and_create_event, Event
from streamstats.errors import InvalidEventError, InvalidTimestampError

def test_validate_valid_event():
    raw = {
        "timestamp": "2026-10-07T12:00:00+03:00",
        "level": "INFO",
        "source": "loader",
        "message": "Start reading"
    }
    event = validate_and_create_event(raw)
    assert isinstance(event, Event)
    assert event.level == "INFO"
    assert event.source == "loader"

def test_validate_missing_field():
    raw = {
        "level": "INFO",
        "source": "loader",
        "message": "Start reading"
    }
    with pytest.raises(InvalidEventError):
        validate_and_create_event(raw)

def test_validate_invalid_level():
    raw = {
        "timestamp": "2026-10-07T12:00:00+03:00",
        "level": "UNKNOWN",
        "source": "loader",
        "message": "Start"
    }
    with pytest.raises(InvalidEventError):
        validate_and_create_event(raw)

def test_validate_empty_source():
    raw = {
        "timestamp": "2026-10-07T12:00:00+03:00",
        "level": "INFO",
        "source": "   ",
        "message": "Start"
    }
    with pytest.raises(InvalidEventError):
        validate_and_create_event(raw)

def test_validate_invalid_timestamp():
    raw = {
        "timestamp": "not-a-date",
        "level": "INFO",
        "source": "loader",
        "message": "Start"
    }
    with pytest.raises(InvalidTimestampError):
        validate_and_create_event(raw)