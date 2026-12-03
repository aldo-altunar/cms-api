from dataclasses import asdict
from typing import Any, List, Optional

from sqlalchemy.orm import Session

from app.sites.domain.entities import Site, SiteSection
from app.sites.infrastructure.orm import SiteModel

_PLAIN_FIELDS = (
    "name",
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
    "generated_html",
)


def _section_from_json(item: Any) -> Optional[SiteSection]:
    if not isinstance(item, dict):
        return None
    return SiteSection(tag=item.get("tag"), title=item.get("title"), body=item.get("body"))


def _section_to_json(section: SiteSection) -> dict:
    return {key: value for key, value in asdict(section).items() if value is not None}


def _to_entity(row: SiteModel) -> Site:
    raw_sections = row.sections if isinstance(row.sections, list) else []
    return Site(
        id=row.id,
        template_key=row.blog_key,
        theme_settings=dict(row.theme_settings) if isinstance(row.theme_settings, dict) else {},
        sections=[section for section in map(_section_from_json, raw_sections) if section is not None],
        updated_at=row.updated_at,
        **{name: getattr(row, name) for name in _PLAIN_FIELDS},
    )


def _apply(row: SiteModel, site: Site) -> None:
    for name in _PLAIN_FIELDS:
        setattr(row, name, getattr(site, name))
    row.blog_key = site.template_key
    row.theme_settings = dict(site.theme_settings)
    row.sections = [_section_to_json(section) for section in site.sections]


class SqlAlchemySiteRepository:
    def __init__(self, session: Session):
        self._session = session

    def list(self, status: Optional[str] = None) -> List[Site]:
        query = self._session.query(SiteModel)
        if status:
            query = query.filter(SiteModel.status == status)
        return [_to_entity(row) for row in query.order_by(SiteModel.id.asc()).all()]

    def get(self, site_id: int) -> Optional[Site]:
        row = self._session.get(SiteModel, site_id)
        return _to_entity(row) if row else None

    def add(self, site: Site) -> Site:
        row = SiteModel()
        _apply(row, site)
        self._session.add(row)
        self._session.commit()
        self._session.refresh(row)
        return _to_entity(row)

    def update(self, site: Site) -> Site:
        row = self._session.get(SiteModel, site.id)
        _apply(row, site)
        self._session.commit()
        self._session.refresh(row)
        return _to_entity(row)

    def delete(self, site_id: int) -> None:
        row = self._session.get(SiteModel, site_id)
        if row is not None:
            self._session.delete(row)
            self._session.commit()

    def count(self) -> int:
        return self._session.query(SiteModel).count()
