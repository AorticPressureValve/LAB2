from datetime import datetime, timezone
from streamstats.analysis import EventAnalyzer
from streamstats.models import Event
from streamstats.report import create_report

def test_generate_report_empty():
    analyzer = EventAnalyzer()
    report = create_report(analyzer)
    assert report["total_events"] == 0
    assert report["earliest_timestamp"] is None
    assert report["latest_timestamp"] is None
    assert report["levels"] == {}
    assert report["top_error_sources"] == []

def test_generate_report_with_data():
    analyzer = EventAnalyzer()
    ts = datetime.fromisoformat("2026-10-07T12:00:00+03:00")
    analyzer.update(Event(ts, "ERROR", "db", "crash"))
    
    report = create_report(analyzer)
    assert report["total_events"] == 1
    assert report["earliest_timestamp"] == "2026-10-07T12:00:00+03:00"
    assert report["levels"] == {"ERROR": 1}
    assert report["top_error_sources"] == [{"source": "db", "count": 1}]
