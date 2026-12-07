from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.activity.api.dependencies import get_record_activity
from app.activity.application.use_cases import RecordActivity
from app.config import DEFAULT_PUBLIC_API_URL, settings
from app.shared.infrastructure.database import get_db
from app.sites.application.use_cases import (
    BuildStaticBundle,
    CreateSite,
    DeleteSite,
    GenerateSiteHtml,
    ListSites,
    ListTemplates,
    PreviewSite,
    RenderSiteIndex,
    UpdateSite,
)
from app.sites.infrastructure.rendering.html_renderer import HtmlSiteRenderer
from app.sites.infrastructure.sqlalchemy_site_repository import SqlAlchemySiteRepository

_renderer = HtmlSiteRenderer(default_api_url=settings.public_api_url or DEFAULT_PUBLIC_API_URL)


def get_api_base_url(request: Request) -> str:
    """URL de la API que se escribe en el HTML generado: fija en produccion, deducida en desarrollo."""
    if settings.is_production and settings.public_api_url:
        return settings.public_api_url
    return f"{str(request.base_url).rstrip('/')}/api"


def get_site_repository(db: Session = Depends(get_db)) -> SqlAlchemySiteRepository:
    return SqlAlchemySiteRepository(db)


def get_renderer() -> HtmlSiteRenderer:
    return _renderer


def get_list_templates() -> ListTemplates:
    return ListTemplates()


def get_list_sites(repository=Depends(get_site_repository)) -> ListSites:
    return ListSites(repository)


def get_preview_site(renderer=Depends(get_renderer)) -> PreviewSite:
    return PreviewSite(renderer)


def get_create_site(repository=Depends(get_site_repository), renderer=Depends(get_renderer)) -> CreateSite:
    return CreateSite(repository, renderer)


def get_update_site(repository=Depends(get_site_repository), renderer=Depends(get_renderer)) -> UpdateSite:
    return UpdateSite(repository, renderer)


def get_delete_site(repository=Depends(get_site_repository)) -> DeleteSite:
    return DeleteSite(repository)


def get_generate_site_html(
    repository=Depends(get_site_repository),
    renderer=Depends(get_renderer),
    activity: RecordActivity = Depends(get_record_activity),
) -> GenerateSiteHtml:
    return GenerateSiteHtml(repository, renderer, activity)


def get_build_static_bundle(
    repository=Depends(get_site_repository),
    renderer=Depends(get_renderer),
    activity: RecordActivity = Depends(get_record_activity),
) -> BuildStaticBundle:
    return BuildStaticBundle(repository, renderer, activity)


def get_render_site_index(
    repository=Depends(get_site_repository),
    renderer=Depends(get_renderer),
    activity: RecordActivity = Depends(get_record_activity),
) -> RenderSiteIndex:
    return RenderSiteIndex(repository, renderer, activity)
