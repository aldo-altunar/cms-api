from dataclasses import asdict
from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field, model_validator

from app.sites.domain.entities import Site, SiteSection
from app.shared.domain.media_constraints import validate_site_media

HEX_COLOR_PATTERN = r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$"


class SiteSectionItem(BaseModel):
    tag: str = "Modulo"
    title: str = "Seccion personalizada"
    body: str = "Contenido editable desde el CMS para este sitio estatico."


class SiteVisualSettings(BaseModel):
    background_color: str = Field(default="#090d16", pattern=HEX_COLOR_PATTERN)
    text_color: str = Field(default="#f8fafc", pattern=HEX_COLOR_PATTERN)
    gradient_enabled: bool = False
    gradient_angle: int = Field(default=135, ge=0, le=360)
    gradient_intensity: int = Field(default=35, ge=0, le=100)
    card_radius: int = Field(default=14, ge=0, le=32)
    button_radius: int = Field(default=10, ge=0, le=32)
    density: Literal["compact", "comfortable", "spacious"] = "comfortable"


class SiteTemplateBase(BaseModel):
    name: str
    blog_key: str = "product-landing"
    style_label: str = "Landing Moderna"
    description: str = ""
    status: str = "active"
    hero_title: str = "Proyecto Estatico"
    hero_subtitle: str = "Sitio estatico independiente creado desde el CMS."
    cta_label: str = "Explorar mas"
    cta_url: str = "#secciones"
    theme_mode: str = "dark"
    accent_color: str = "#a3e635"
    theme_settings: SiteVisualSettings = Field(default_factory=SiteVisualSettings)
    media_url: str = ""
    media_type: str = "none"
    sections: List[SiteSectionItem] = Field(default_factory=list)
    custom_html: str = ""

    def to_entity(self) -> Site:
        return Site(
            name=self.name,
            template_key=self.blog_key,
            style_label=self.style_label,
            description=self.description,
            status=self.status,
            hero_title=self.hero_title,
            hero_subtitle=self.hero_subtitle,
            cta_label=self.cta_label,
            cta_url=self.cta_url,
            theme_mode=self.theme_mode,
            accent_color=self.accent_color,
            theme_settings=self.theme_settings.model_dump(),
            media_url=self.media_url,
            media_type=self.media_type,
            sections=[SiteSection(**section.model_dump()) for section in self.sections],
            custom_html=self.custom_html,
        )


class SiteTemplateCatalogItem(BaseModel):
    key: str
    name: str
    description: str
    layout: str
    defaults: SiteTemplateBase


class SiteTemplateCreate(SiteTemplateBase):
    @model_validator(mode="after")
    def _validate_media(self) -> "SiteTemplateCreate":
        validate_site_media(self.media_type, self.media_url)
        return self


class SiteTemplateUpdate(SiteTemplateBase):
    @model_validator(mode="after")
    def _validate_media(self) -> "SiteTemplateUpdate":
        validate_site_media(self.media_type, self.media_url)
        return self


def _section_item(section: SiteSection) -> SiteSectionItem:
    return SiteSectionItem(**{key: value for key, value in asdict(section).items() if value is not None})


class SiteTemplateResponse(SiteTemplateBase):
    id: int
    generated_html: str = ""
    updated_at: Optional[datetime] = None
    theme_settings: Dict[str, Any] = Field(default_factory=dict)

    @classmethod
    def from_entity(cls, site: Site) -> "SiteTemplateResponse":
        return cls(
            id=site.id,
            name=site.name,
            blog_key=site.template_key,
            style_label=site.style_label,
            description=site.description,
            status=site.status,
            hero_title=site.hero_title,
            hero_subtitle=site.hero_subtitle,
            cta_label=site.cta_label,
            cta_url=site.cta_url,
            theme_mode=site.theme_mode,
            accent_color=site.accent_color,
            theme_settings=site.theme_settings,
            media_url=site.media_url,
            media_type=site.media_type,
            sections=[_section_item(section) for section in site.sections],
            custom_html=site.custom_html,
            generated_html=site.generated_html,
            updated_at=site.updated_at,
        )
