from collections import Counter
from datetime import datetime
from typing import Optional

from streamstats.models import Event


class EventAnalyzer:
    """анализ логов потоком"""

    def __init__(self) -> None:

        self.total_count: int = 0
        self.skipped_count: int = 0

        #подсчет количества событий
        self.level_counts: Counter[str] = Counter()
        self.source_counts: Counter[str] = Counter()

        #подсчет ошибок
        self.error_source_counts: Counter[str] = Counter()

        #первый и последний timestamp
        self.first_timestamp: Optional[datetime] = None
        self.last_timestamp: Optional[datetime] = None

    def update(self, event: Event) -> None:
        """обновление статистики событием"""

        self.total_count += 1
        self.level_counts[event.level] += 1
        self.source_counts[event.source] += 1

        #первый и последний timestamp
        if self.first_timestamp is None or event.timestamp < self.first_timestamp:
            self.first_timestamp = event.timestamp

        if self.last_timestamp is None or event.timestamp > self.last_timestamp:
            self.last_timestamp = event.timestamp

        #фиксация ошибки ддля топ 5
        if event.level in {"ERROR", "CRITICAL"}:
            self.error_source_counts[event.source] += 1

    def get_top_error_sources(self, n: int = 5) -> list[tuple[str, int]]:
        """возвращает топ источников ошибок"""

        sorted_sources = sorted(
            self.error_source_counts.items(),
            key=lambda x: (-x[1], x[0])
        )
        return sorted_sources[:n]
