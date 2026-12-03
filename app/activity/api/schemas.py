from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field

from app.activity.domain.entities import ActivityEvent, MetricsReport


class ActivityCreate(BaseModel):
    site_id: Optional[int] = None
    event_name: str = "navigation_view"
    target: str = "/"
    meta: Dict[str, Any] = Field(default_factory=dict)

    def to_entity(self) -> ActivityEvent:
        return ActivityEvent(site_id=self.site_id, event_name=self.event_name, target=self.target, meta=dict(self.meta))


class ActivityResponse(ActivityCreate):
    id: int
    created_at: datetime

    @classmethod
    def from_entity(cls, event: ActivityEvent) -> "ActivityResponse":
        return cls(
            id=event.id,
            created_at=event.created_at,
            site_id=event.site_id,
            event_name=event.event_name,
            target=event.target,
            meta=event.meta,
        )


def metrics_to_json(report: MetricsReport) -> Dict[str, Any]:
    return {
        "total_posts": report.total_posts,
        "published_posts": report.published_posts,
        "draft_posts": report.draft_posts,
        "total_sites": report.total_sites,
        "total_activities": report.total_activities,
        "navigation_views": report.navigation_views,
        "top_pages": [{"route": route, "visits": visits} for route, visits in report.top_pages],
        "event_counts": [{"event_name": name, "count": count} for name, count in report.event_counts],
        "recent_activity": [
            {
                "id": event.id,
                "site_id": event.site_id,
                "event_name": event.event_name,
                "target": event.target,
                "created_at": event.created_at.isoformat() if event.created_at else "",
            }
            for event in report.recent_activity
        ],
    }
