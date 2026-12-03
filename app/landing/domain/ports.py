from typing import Any, Dict, Optional, Protocol


class LandingConfigRepository(Protocol):
    def get(self) -> Optional[Dict[str, Any]]: ...

    def save(self, values: Dict[str, Any]) -> None: ...
