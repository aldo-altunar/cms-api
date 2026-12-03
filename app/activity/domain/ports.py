from typing import List, Optional, Protocol

from app.activity.domain.entities import ActivityEvent


class ActivityRepository(Protocol):
    def add(self, event: ActivityEvent) -> ActivityEvent: ...

    def list_newest_first(self) -> List[ActivityEvent]: ...


class ContentStats(Protocol):
    def count_posts(self, status: Optional[str] = None) -> int: ...

    def count_sites(self) -> int: ...
