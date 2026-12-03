from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

NAVIGATION_EVENTS = ("navigation_view", "navigate", "page_view", "open_post")


@dataclass
class ActivityEvent:
    site_id: Optional[int] = None
    event_name: str = "navigation_view"
    target: str = "/"
    meta: Dict[str, Any] = field(default_factory=dict)
    id: Optional[int] = None
    created_at: Optional[datetime] = None

    @property
    def is_navigation(self) -> bool:
        return self.event_name in NAVIGATION_EVENTS

    @property
    def route(self) -> str:
        return (self.target or "/").strip() or "/"


@dataclass
class MetricsReport:
    total_posts: int
    published_posts: int
    draft_posts: int
    total_sites: int
    total_activities: int
    navigation_views: int
    top_pages: List[Tuple[str, int]]
    event_counts: List[Tuple[str, int]]
    recent_activity: List[ActivityEvent]
