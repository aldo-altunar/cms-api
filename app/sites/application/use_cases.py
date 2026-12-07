from typing import Any, Dict, List, Optional

from app.shared.domain.errors import NotFoundError
from app.sites.domain.entities import ALL_STATUSES, Site, StaticBundle
from app.sites.domain.ports import ActivityRecorder, SiteRenderer, SiteRepository
from app.sites.domain.template_catalog import get_template, list_templates

SITE_NOT_FOUND = "Plantilla/sitio no encontrado"


def _get_or_raise(repository: SiteRepository, site_id: int) -> Site:
    site = repository.get(site_id)
    if site is None:
        raise NotFoundError(SITE_NOT_FOUND)
    return site


class ListTemplates:
    def execute(self) -> List[Dict[str, Any]]:
        return list_templates()


class ListSites:
    def __init__(self, repository: SiteRepository):
        self._repository = repository

    def execute(self, status: Optional[str] = None) -> List[Site]:
        return self._repository.list(None if not status or status == ALL_STATUSES else status)


class PreviewSite:
    def __init__(self, renderer: SiteRenderer):
        self._renderer = renderer

    def execute(self, site: Site, api_base_url: str) -> str:
        get_template(site.template_key)
        return self._renderer.render(site, api_base_url, track_activity=False)


class CreateSite:
    def __init__(self, repository: SiteRepository, renderer: SiteRenderer):
        self._repository = repository
        self._renderer = renderer

    def execute(self, site: Site, api_base_url: str) -> Site:
        get_template(site.template_key)
        site.generated_html = self._renderer.render(site, api_base_url)
        return self._repository.add(site)


class UpdateSite:
    def __init__(self, repository: SiteRepository, renderer: SiteRenderer):
        self._repository = repository
        self._renderer = renderer

    def execute(self, site_id: int, changes: Site, api_base_url: str) -> Site:
        site = _get_or_raise(self._repository, site_id)
        get_template(changes.template_key)
        site.replace_content(changes)
        site.generated_html = self._renderer.render(site, api_base_url)
        return self._repository.update(site)


class DeleteSite:
    def __init__(self, repository: SiteRepository):
        self._repository = repository

    def execute(self, site_id: int) -> None:
        _get_or_raise(self._repository, site_id)
        self._repository.delete(site_id)


class GenerateSiteHtml:
    def __init__(self, repository: SiteRepository, renderer: SiteRenderer, activity: ActivityRecorder):
        self._repository = repository
        self._renderer = renderer
        self._activity = activity

    def execute(self, site_id: int, api_base_url: str) -> Site:
        site = _get_or_raise(self._repository, site_id)
        get_template(site.template_key)
        site.generated_html = self._renderer.render(site, api_base_url)
        site = self._repository.update(site)
        self._activity.record(site.id, "generate_static_site", "index.html")
        return site


class BuildStaticBundle:
    def __init__(self, repository: SiteRepository, renderer: SiteRenderer, activity: ActivityRecorder):
        self._repository = repository
        self._renderer = renderer
        self._activity = activity

    def execute(self, site_id: int, api_base_url: str) -> StaticBundle:
        site = _get_or_raise(self._repository, site_id)
        get_template(site.template_key)
        bundle = StaticBundle(
            site_id=site.id,
            site_name=site.name,
            template_key=site.template_key,
            index_html=self._renderer.render(site, api_base_url),
        )
        site.generated_html = bundle.index_html
        self._repository.update(site)
        self._activity.record(site.id, "build_static_bundle", f"site#{site.id}")
        return bundle


class RenderSiteIndex:
    def __init__(self, repository: SiteRepository, renderer: SiteRenderer, activity: ActivityRecorder):
        self._repository = repository
        self._renderer = renderer
        self._activity = activity

    def execute(self, site_id: int, api_base_url: str, public_only: bool = False) -> str:
        """Con ``public_only`` (pagina publica) un sitio archivado responde como si no existiera."""
        site = _get_or_raise(self._repository, site_id)
        if public_only and not site.is_public:
            raise NotFoundError(SITE_NOT_FOUND)
        get_template(site.template_key)
        html_doc = self._renderer.render(site, api_base_url)
        self._activity.record(site.id, "navigation_view", f"/sites/{site.id}/index.html")
        return html_doc
