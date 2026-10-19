from datetime import datetime, timezone
from streamstats.models import Event
from streamstats.analysis import EventAnalyzer

def test_analyzer_initial_state():
    analyzer = EventAnalyzer()
    assert analyzer.total_count == 0
    assert analyzer.skipped_count == 0
    assert analyzer.first_timestamp is None
    assert analyzer.last_timestamp is None

def test_analyzer_update_metrics():
    analyzer = EventAnalyzer()
    ts1 = datetime.fromisoformat("2026-10-07T12:00:00+00:00")
    ts2 = datetime.fromisoformat("2026-10-07T13:00:00+00:00")
    
    analyzer.update(Event(ts2, "INFO", "loader", "Msg1"))
    analyzer.update(Event(ts1, "ERROR", "loader", "Msg2"))
    
    assert analyzer.total_count == 2
    assert analyzer.level_counts["INFO"] == 1
    assert analyzer.level_counts["ERROR"] == 1
    assert analyzer.source_counts["loader"] == 2
    assert analyzer.first_timestamp == ts1
    assert analyzer.last_timestamp == ts2

def test_analyzer_top_error_sources_deterministic():
    analyzer = EventAnalyzer()
    ts = datetime.fromisoformat("2026-10-07T12:00:00+00:00")
    
    analyzer.update(Event(ts, "ERROR", "b_service", "Error"))
    analyzer.update(Event(ts, "CRITICAL", "b_service", "Error"))
    analyzer.update(Event(ts, "ERROR", "a_service", "Error"))
    analyzer.update(Event(ts, "CRITICAL", "a_service", "Error"))
    analyzer.update(Event(ts, "INFO", "c_service", "Info"))
    
    top = analyzer.get_top_error_sources(n=5)
    assert len(top) == 2
    assert top[0] == ("a_service", 2)
    assert top[1] == ("b_service", 2)
