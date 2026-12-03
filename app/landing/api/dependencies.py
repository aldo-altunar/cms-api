from fastapi import Depends
from sqlalchemy.orm import Session

from app.landing.application.use_cases import GetLandingConfig, SaveLandingConfig
from app.landing.infrastructure.sqlalchemy_landing_repository import SqlAlchemyLandingConfigRepository
from app.shared.infrastructure.database import get_db


def get_landing_repository(db: Session = Depends(get_db)) -> SqlAlchemyLandingConfigRepository:
    return SqlAlchemyLandingConfigRepository(db)


def get_get_landing_config(repository=Depends(get_landing_repository)) -> GetLandingConfig:
    return GetLandingConfig(repository)


def get_save_landing_config(repository=Depends(get_landing_repository)) -> SaveLandingConfig:
    return SaveLandingConfig(repository)
