from typing import Any, Dict, Optional

from sqlalchemy.orm import Session

from app.landing.domain.entities import LANDING_SETTING_KEY
from app.landing.infrastructure.orm import CmsSettingModel


class SqlAlchemyLandingConfigRepository:
    def __init__(self, session: Session, key: str = LANDING_SETTING_KEY):
        self._session = session
        self._key = key

    def get(self) -> Optional[Dict[str, Any]]:
        row = self._session.get(CmsSettingModel, self._key)
        return row.value if row else None

    def save(self, values: Dict[str, Any]) -> None:
        row = self._session.get(CmsSettingModel, self._key)
        if row:
            row.value = values
        else:
            self._session.add(CmsSettingModel(key=self._key, value=values))
        self._session.commit()
