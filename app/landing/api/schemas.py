from typing import Any, Dict

from pydantic import BaseModel


class LandingConfigUpdate(BaseModel):
    config: Dict[str, Any]
