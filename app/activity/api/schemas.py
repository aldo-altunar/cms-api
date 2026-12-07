import json
from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field, field_validator

from app.activity.domain.entities import ActivityEvent, MetricsReport


MAX_META_BYTES = 1024


class ActivityCreate(BaseModel):
    site_id: Optional[int] = None
    event_name: str = Field(default="navigation_view", min_length=1, max_length=120)
    target: str = Field(default="/", max_length=255)
    meta: Dict[str, Any] = Field(default_factory=dict, description=f"Datos extra; como máximo {MAX_META_BYTES} bytes en JSON.")

    @field_validator("meta")
    @classmethod
    def _limit_meta_size(cls, value: Dict[str, Any]) -> Dict[str, Any]:
        if len(json.dumps(value, ensure_ascii=False).encode("utf-8")) > MAX_META_BYTES:
            raise ValueError(f"meta no puede superar {MAX_META_BYTES} bytes")
        return value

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
