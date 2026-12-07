from fastapi import APIRouter, Depends, Response

from app.landing.api.dependencies import get_get_landing_config, get_save_landing_config
from app.landing.api.schemas import LandingConfigUpdate
from app.landing.application.use_cases import GetLandingConfig, SaveLandingConfig
from app.shared.api.auth import ADMIN_RESPONSES, require_admin

DEFAULT_CONFIG_HEADER = "X-CMS-Config-Default"

router = APIRouter(prefix="/api/landing", tags=["Landing Page"])


@router.get("")
def get_landing_config(response: Response, use_case: GetLandingConfig = Depends(get_get_landing_config)):
    config = use_case.execute()
    response.headers[DEFAULT_CONFIG_HEADER] = "true" if config.is_default else "false"
    return config.values


@router.put("", dependencies=[Depends(require_admin)], responses=ADMIN_RESPONSES)
def save_landing_config(payload: LandingConfigUpdate, use_case: SaveLandingConfig = Depends(get_save_landing_config)):
    return use_case.execute(payload.config).values
