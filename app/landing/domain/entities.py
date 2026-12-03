from dataclasses import dataclass, field
from typing import Any, Dict

LANDING_SETTING_KEY = "landing-page"


@dataclass
class LandingPageConfig:
    values: Dict[str, Any] = field(default_factory=dict)
    is_default: bool = False
