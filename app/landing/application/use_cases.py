import copy
from typing import Any, Dict

from app.landing.domain.defaults import DEFAULT_LANDING_CONFIG
from app.landing.domain.entities import LandingPageConfig
from app.landing.domain.ports import LandingConfigRepository


class GetLandingConfig:
    def __init__(self, repository: LandingConfigRepository):
        self._repository = repository

    def execute(self) -> LandingPageConfig:
        stored = self._repository.get()
        if stored is None:
            return LandingPageConfig(values=copy.deepcopy(DEFAULT_LANDING_CONFIG), is_default=True)
        return LandingPageConfig(values=stored, is_default=False)


class SaveLandingConfig:
    def __init__(self, repository: LandingConfigRepository):
        self._repository = repository

    def execute(self, values: Dict[str, Any]) -> LandingPageConfig:
        self._repository.save(values)
        return LandingPageConfig(values=values, is_default=False)
