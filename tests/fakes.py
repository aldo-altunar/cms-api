from dataclasses import replace
from datetime import datetime, timezone
from typing import Dict, List, Optional

from app.activity.domain.entities import ActivityEvent
from app.posts.domain.entities import Post, PostStatus
from app.sites.domain.entities import Site


def _now() -> datetime:
    return datetime(2026, 1, 1, tzinfo=timezone.utc)


class InMemoryPostRepository:
    def __init__(self, posts: Optional[List[Post]] = None):
        self.items: Dict[int, Post] = {}
        for post in posts or []:
            self.add(post)

    def list(self, status: Optional[PostStatus] = None) -> List[Post]:
        rows = [replace(post) for post in self.items.values() if status is None or post.status is status]
        return sorted(rows, key=lambda post: post.id, reverse=True)

    def get(self, post_id: int) -> Optional[Post]:
        post = self.items.get(post_id)
        return replace(post) if post else None

    def add(self, post: Post) -> Post:
        stored = replace(post, id=len(self.items) + 1, created_at=_now())
        self.items[stored.id] = stored
        return replace(stored)

    def update(self, post: Post) -> Post:
        self.items[post.id] = replace(post)
        return replace(post)

    def delete(self, post_id: int) -> None:
        self.items.pop(post_id, None)

    def count(self, status: Optional[PostStatus] = None) -> int:
        return len(self.list(status))


class InMemorySiteRepository:
    def __init__(self, sites: Optional[List[Site]] = None):
        self.items: Dict[int, Site] = {}
        self.next_id = 1
        for site in sites or []:
            self.add(site)

    def list(self, status: Optional[str] = None) -> List[Site]:
        rows = [replace(site) for site in self.items.values() if not status or site.status == status]
        return sorted(rows, key=lambda site: site.id)

    def get(self, site_id: int) -> Optional[Site]:
        site = self.items.get(site_id)
        return replace(site) if site else None

    def add(self, site: Site) -> Site:
        stored = replace(site, id=self.next_id, updated_at=_now())
        self.next_id += 1
        self.items[stored.id] = stored
        return replace(stored)

    def update(self, site: Site) -> Site:
        self.items[site.id] = replace(site, updated_at=_now())
        return replace(self.items[site.id])

    def delete(self, site_id: int) -> None:
        self.items.pop(site_id, None)

    def count(self) -> int:
        return len(self.items)


class RecordingRenderer:
    def __init__(self):
        self.calls = []

    def render(self, site: Site, api_base_url: Optional[str] = None, track_activity: bool = True) -> str:
        self.calls.append((site.id, api_base_url, track_activity))
        return f"<html>{site.name}|{site.id}|{track_activity}</html>"


class RecordingActivity:
    def __init__(self):
        self.events = []

    def record(self, site_id: Optional[int], event_name: str, target: str) -> None:
        self.events.append((site_id, event_name, target))


class InMemoryActivityRepository:
    def __init__(self):
        self.items: List[ActivityEvent] = []

    def add(self, event: ActivityEvent) -> ActivityEvent:
        stored = replace(event, id=len(self.items) + 1, created_at=_now())
        self.items.append(stored)
        return stored

    def list_newest_first(self) -> List[ActivityEvent]:
        return sorted(self.items, key=lambda event: event.id, reverse=True)


class InMemoryLandingRepository:
    def __init__(self, stored=None):
        self.stored = stored

    def get(self):
        return self.stored

    def save(self, values) -> None:
        self.stored = values
