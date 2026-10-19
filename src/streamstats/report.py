from typing import Any, Dict

from streamstats.analysis import EventAnalyzer


def create_report(analyzer: EventAnalyzer) -> Dict[str, Any]:
    first_ts = analyzer.first_timestamp.isoformat() if analyzer.first_timestamp else None
    last_ts = analyzer.last_timestamp.isoformat() if analyzer.last_timestamp else None

    top_errors = [
        {"source": source, "count": count}
        for source, count in analyzer.get_top_error_sources(n=5)
    ]

    return {
        "total_events": analyzer.total_count,
        "skipped_invalid": analyzer.skipped_count,
        "earliest_timestamp": first_ts,
        "latest_timestamp": last_ts,
        "levels": dict(analyzer.level_counts),
        "sources": dict(analyzer.source_counts),
        "top_error_sources": top_errors
    }
