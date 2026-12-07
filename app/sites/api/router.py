from dataclasses import asdict
from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import HTMLResponse

from app.shared.api.auth import ADMIN_RESPONSES, require_admin
from app.sites.api.dependencies import (
    get_api_base_url,
    get_build_static_bundle,
    get_create_site,
    get_delete_site,
    get_generate_site_html,
    get_list_sites,
    get_list_templates,
    get_preview_site,
    get_render_site_index,
    get_update_site,
)
from app.sites.api.schemas import (
    SiteTemplateCatalogItem,
    SiteTemplateCreate,
    SiteTemplateResponse,
    SiteTemplateUpdate,
)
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

ADMIN = {"dependencies": [Depends(require_admin)], "responses": ADMIN_RESPONSES}

router = APIRouter(prefix="/api/sites", tags=["Sites & Static Generator"])


@router.get("/templates", response_model=List[SiteTemplateCatalogItem])
def list_site_templates(use_case: ListTemplates = Depends(get_list_templates)):
    return use_case.execute()


@router.get("", response_model=List[SiteTemplateResponse], **ADMIN)
def list_sites(
    site_status: Optional[str] = Query(default=None, alias="status"),
    use_case: ListSites = Depends(get_list_sites),
):
    return [SiteTemplateResponse.from_entity(site) for site in use_case.execute(site_status)]


@router.post("/preview", **ADMIN)
def preview_site(
    payload: SiteTemplateCreate,
    api_base_url: str = Depends(get_api_base_url),
    use_case: PreviewSite = Depends(get_preview_site),
):
    return {"html": use_case.execute(payload.to_entity(), api_base_url)}


@router.post("", response_model=SiteTemplateResponse, status_code=status.HTTP_201_CREATED, **ADMIN)
def create_site(
    payload: SiteTemplateCreate,
    api_base_url: str = Depends(get_api_base_url),
    use_case: CreateSite = Depends(get_create_site),
):
    return SiteTemplateResponse.from_entity(use_case.execute(payload.to_entity(), api_base_url))


@router.put("/{site_id}", response_model=SiteTemplateResponse, **ADMIN)
def update_site(
    site_id: int,
    payload: SiteTemplateUpdate,
    api_base_url: str = Depends(get_api_base_url),
    use_case: UpdateSite = Depends(get_update_site),
):
    return SiteTemplateResponse.from_entity(use_case.execute(site_id, payload.to_entity(), api_base_url))


@router.delete("/{site_id}", **ADMIN)
def delete_site(site_id: int, use_case: DeleteSite = Depends(get_delete_site)):
    use_case.execute(site_id)
    return {"message": f"Plantilla #{site_id} eliminada"}


@router.post("/{site_id}/generate-html", response_model=SiteTemplateResponse, **ADMIN)
def generate_site_html(
    site_id: int,
    api_base_url: str = Depends(get_api_base_url),
    use_case: GenerateSiteHtml = Depends(get_generate_site_html),
):
    return SiteTemplateResponse.from_entity(use_case.execute(site_id, api_base_url))


@router.get("/{site_id}/static-bundle", **ADMIN)
def get_static_site_bundle(
    site_id: int,
    api_base_url: str = Depends(get_api_base_url),
    use_case: BuildStaticBundle = Depends(get_build_static_bundle),
):
    return asdict(use_case.execute(site_id, api_base_url))


@router.get("/{site_id}/index.html", response_class=HTMLResponse)
def serve_site_index(
    site_id: int,
    api_base_url: str = Depends(get_api_base_url),
    use_case: RenderSiteIndex = Depends(get_render_site_index),
):
    """Página pública del sitio. Los sitios archivados responden 404."""
    return HTMLResponse(content=use_case.execute(site_id, api_base_url, public_only=True))
