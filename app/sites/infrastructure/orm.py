from sqlalchemy import JSON, Column, DateTime, Integer, String, Text, func, text

from app.shared.infrastructure.database import Base


class SiteModel(Base):
    __tablename__ = "site_templates"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(160), nullable=False)
    blog_key = Column(String(80), nullable=False, default="product-landing")
    style_label = Column(String(120), nullable=False, default="Landing Moderna")
    description = Column(Text, nullable=False, default="")
    status = Column(String(32), nullable=False, default="active")
    hero_title = Column(String(255), nullable=False, default="Proyecto Estatico")
    hero_subtitle = Column(Text, nullable=False, default="Sitio estatico independiente creado desde el CMS.")
    cta_label = Column(String(100), nullable=False, default="Explorar mas")
    cta_url = Column(String(255), nullable=False, default="#secciones")
    theme_mode = Column(String(24), nullable=False, default="dark")
    accent_color = Column(String(32), nullable=False, default="#a3e635")
    theme_settings = Column(JSON, nullable=False, default=dict, server_default=text("'{}'"))
    media_url = Column(Text, nullable=False, default="")
    media_type = Column(String(24), nullable=False, default="none")
    sections = Column(JSON, nullable=False, default=list)
    custom_html = Column(Text, nullable=False, default="")
    generated_html = Column(Text, nullable=False, default="")
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
