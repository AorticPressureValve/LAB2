import pytest
from streamstats.parsers import read_jsonl_file, read_csv_file
from streamstats.analysis import EventAnalyzer
from streamstats.errors import InvalidEventError

def test_read_jsonl_valid(tmp_path):
    file_path = tmp_path / "valid.jsonl"
    data = '{"timestamp":"2026-10-07T12:00:00+00:00","level":"INFO","source":"cli","message":"ok"}\n'
    file_path.write_text(data, encoding="utf-8")
    
    analyzer = EventAnalyzer()
    events = list(read_jsonl_file(file_path, skip_invalid=False, analyzer=analyzer))
    assert len(events) == 1
    assert events[0].source == "cli"

def test_read_jsonl_invalid_raise(tmp_path):
    file_path = tmp_path / "invalid.jsonl"
    file_path.write_text('{"level":"INFO"}\n', encoding="utf-8")
    
    analyzer = EventAnalyzer()
    with pytest.raises(InvalidEventError):
        list(read_jsonl_file(file_path, skip_invalid=False, analyzer=analyzer))

def test_read_jsonl_skip_invalid(tmp_path):
    file_path = tmp_path / "mixed.jsonl"
    data = '{"level":"INFO"}\n{"timestamp":"2026-10-07T12:00:00+00:00","level":"INFO","source":"cli","message":"ok"}\n'
    file_path.write_text(data, encoding="utf-8")
    
    analyzer = EventAnalyzer()
    events = list(read_jsonl_file(file_path, skip_invalid=True, analyzer=analyzer))
    assert len(events) == 1
    assert analyzer.skipped_count == 1

def test_read_csv_empty_file(tmp_path):
    file_path = tmp_path / "empty.csv"
    file_path.write_text("timestamp,level,source,message\n", encoding="utf-8")
    
    analyzer = EventAnalyzer()
    events = list(read_csv_file(file_path, skip_invalid=False, analyzer=analyzer))
    assert len(events) == 0




def test_multiple_csv_aggregation(tmp_path):
    file1 = tmp_path / "1.csv"
    file1.write_text("timestamp,level,source,message\n2026-10-07T12:00:00+00:00,INFO,srv1,m1\n", encoding="utf-8")
    
    file2 = tmp_path / "2.csv"
    file2.write_text("timestamp,level,source,message\n2026-10-07T13:00:00+00:00,WARNING,srv2,m2\n", encoding="utf-8")
    
    analyzer = EventAnalyzer()
    
    for path in [file1, file2]:
        for event in read_csv_file(path, skip_invalid=False, analyzer=analyzer):
            analyzer.update(event)
            
    assert analyzer.total_count == 2
    assert analyzer.source_counts["srv1"] == 1
    assert analyzer.source_counts["srv2"] == 1

