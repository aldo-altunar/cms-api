import html
import re
from typing import Any
from urllib.parse import urlsplit


def safe_href(value: str) -> str:
    raw_url = (value or "").strip()
    parsed = urlsplit(raw_url)
    if parsed.scheme and parsed.scheme.lower() not in ("http", "https", "mailto", "tel"):
        return "#secciones"
    if raw_url.startswith("//"):
        return "#secciones"
    return html.escape(raw_url or "#secciones")


def safe_hex_color(value: str, fallback: str) -> str:
    color = (value or "").strip()
    return color if re.fullmatch(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})", color) else fallback


def bounded_int(value: Any, fallback: int, minimum: int, maximum: int) -> int:
    try:
        return max(minimum, min(maximum, int(value)))
    except (TypeError, ValueError):
        return fallback
