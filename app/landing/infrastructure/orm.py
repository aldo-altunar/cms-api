from sqlalchemy import JSON, Column, String

from app.shared.infrastructure.database import Base


class CmsSettingModel(Base):
    __tablename__ = "cms_settings"

    key = Column(String(80), primary_key=True)
    value = Column(JSON, nullable=False)
