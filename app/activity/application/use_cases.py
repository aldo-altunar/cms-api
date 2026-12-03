from collections import Counter
from typing import Optional

from app.activity.domain.entities import ActivityEvent, MetricsReport
from app.activity.domain.ports import ActivityRepository, ContentStats

TOP_PAGES_LIMIT = 8
EVENT_COUNTS_LIMIT = 8
RECENT_ACTIVITY_LIMIT = 25


class RecordActivity:
    def __init__(self, repository: ActivityRepository):
        self._repository = repository

    def execute(self, event: ActivityEvent) -> ActivityEvent:
        return self._repository.add(event)

    def record(self, site_id: Optional[int], event_name: str, target: str) -> None:
        self.execute(ActivityEvent(site_id=site_id, event_name=event_name, target=target))


class GetMetrics:
    def __init__(self, repository: ActivityRepository, stats: ContentStats):
        self._repository = repository
        self._stats = stats

    def execute(self) -> MetricsReport:
        events = self._repository.list_newest_first()
        navigation = [event for event in events if event.is_navigation]
        page_counts = Counter(event.route for event in navigation)
        event_counts = Counter(event.event_name or "unknown" for event in events)
        return MetricsReport(
            total_posts=self._stats.count_posts(),
            published_posts=self._stats.count_posts("published"),
            draft_posts=self._stats.count_posts("draft"),
            total_sites=self._stats.count_sites(),
            total_activities=len(events),
            navigation_views=len(navigation),
            top_pages=page_counts.most_common(TOP_PAGES_LIMIT),
            event_counts=event_counts.most_common(EVENT_COUNTS_LIMIT),
            recent_activity=events[:RECENT_ACTIVITY_LIMIT],
        )
