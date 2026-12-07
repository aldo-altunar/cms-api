from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional

ALL_STATUSES = "all"
ARCHIVED_STATUS = "archived"


@dataclass
class SiteSection:
    tag: Optional[str] = None
    title: Optional[str] = None
    body: Optional[str] = None


@dataclass
class Site:
    name: str
    template_key: str
    style_label: str = ""
    description: str = ""
    status: str = "active"
    hero_title: str = ""
    hero_subtitle: str = ""
    cta_label: str = ""
    cta_url: str = ""
    theme_mode: str = "dark"
    accent_color: str = ""
    theme_settings: Dict[str, Any] = field(default_factory=dict)
    media_url: str = ""
    media_type: str = "none"
    sections: List[SiteSection] = field(default_factory=list)
    custom_html: str = ""
    generated_html: str = ""
    id: Optional[int] = None
    updated_at: Optional[datetime] = None

    @property
    def is_public(self) -> bool:
        return self.status != ARCHIVED_STATUS

    def replace_content(self, changes: "Site") -> None:
        for name in (
            "name",
            "template_key",
            "style_label",
            "description",
            "status",
            "hero_title",
            "hero_subtitle",
            "cta_label",
            "cta_url",
            "theme_mode",
            "accent_color",
            "media_url",
            "media_type",
            "custom_html",
        ):
            setattr(self, name, getattr(changes, name))
        self.theme_settings = dict(changes.theme_settings)
        self.sections = list(changes.sections)


@dataclass
class StaticBundle:
    site_id: Optional[int]
    site_name: str
    template_key: str
    index_html: str
    pages_count: int = 1
    post_pages: List[Dict[str, Any]] = field(default_factory=list)
