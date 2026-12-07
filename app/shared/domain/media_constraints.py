import base64
import re
from typing import Any, Iterable
from urllib.parse import parse_qs, urlsplit

MAX_IMAGE_BYTES = 1 * 1024 * 1024
MAX_IMAGE_BASE64_CHARS = 4 * ((MAX_IMAGE_BYTES + 2) // 3)
YOUTUBE_VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")
IMAGE_DATA_URL = re.compile(r"^data:(image/[a-z0-9.+-]+);base64,([A-Za-z0-9+/]*={0,2})$", re.IGNORECASE)
MEDIA_MARKER = re.compile(r"^\s*\[(imagen|video)\]:\s*(.*?)\s*$", re.IGNORECASE)


def is_youtube_url(value: str) -> bool:
    try:
        parsed = urlsplit(value.strip())
        if parsed.scheme != "https" or parsed.username or parsed.password or parsed.port:
            return False
        hostname = (parsed.hostname or "").lower()
        if hostname == "youtu.be":
            video_id = parsed.path[1:] if parsed.path.startswith("/") else ""
            return bool(YOUTUBE_VIDEO_ID.fullmatch(video_id))
        if hostname in {"youtube.com", "www.youtube.com"} and parsed.path == "/watch":
            video_id = parse_qs(parsed.query).get("v", [""])[0]
            return bool(YOUTUBE_VIDEO_ID.fullmatch(video_id))
    except ValueError:
        return False
    return False


def youtube_video_id(value: str) -> str:
    parsed = urlsplit(value.strip())
    hostname = (parsed.hostname or "").lower()
    if hostname == "youtu.be":
        return parsed.path[1:]
    return parse_qs(parsed.query).get("v", [""])[0]


def validate_image_reference(value: str) -> None:
    image_url = value.strip()
    if image_url.lower().startswith("data:"):
        match = IMAGE_DATA_URL.fullmatch(image_url)
        if not match:
            raise ValueError("La imagen debe ser una URL válida o un archivo de imagen en base64.")
        encoded = match.group(2)
        if not encoded:
            raise ValueError("El archivo de imagen no puede estar vacío.")
        if len(encoded) > MAX_IMAGE_BASE64_CHARS:
            raise ValueError(f"Cada imagen debe pesar como máximo {MAX_IMAGE_BYTES // (1024 * 1024)} MB.")
        try:
            image_bytes = base64.b64decode(encoded, validate=True)
        except (ValueError, base64.binascii.Error) as exc:
            raise ValueError("El archivo de imagen no tiene un formato base64 válido.") from exc
        if len(image_bytes) > MAX_IMAGE_BYTES:
            raise ValueError(f"Cada imagen debe pesar como máximo {MAX_IMAGE_BYTES // (1024 * 1024)} MB.")
        return

    parsed = urlsplit(image_url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("La dirección de la imagen debe empezar por http:// o https://.")


def validate_video_reference(value: str) -> None:
    if not is_youtube_url(value):
        raise ValueError("Los videos deben añadirse con un enlace seguro de YouTube.")


def validate_site_media(media_type: str, media_url: str) -> None:
    if media_type not in {"none", "image", "video"}:
        raise ValueError("El tipo de multimedia debe ser imagen, video o ninguno.")
    if media_type == "none":
        if media_url.strip().lower().startswith("data:"):
            validate_image_reference(media_url)
        return
    if not media_url.strip():
        return
    if media_type == "image":
        validate_image_reference(media_url)
    elif media_type == "video":
        validate_video_reference(media_url)


def _validate_post_marker(kind: str, value: str) -> None:
    if kind.lower() == "imagen":
        validate_image_reference(value)
    else:
        validate_video_reference(value)


def _walk_media_blocks(value: Any) -> Iterable[tuple[str, str]]:
    if isinstance(value, dict):
        block_type = value.get("type")
        if block_type in {"image", "video"}:
            url = value.get("url")
            if isinstance(url, str) and url.strip():
                yield block_type, url
        for nested in value.values():
            yield from _walk_media_blocks(nested)
    elif isinstance(value, list):
        for nested in value:
            yield from _walk_media_blocks(nested)


def validate_post_media(content: str, blocks: Any) -> None:
    in_code = False
    for line in content.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        match = MEDIA_MARKER.fullmatch(line)
        if match:
            _validate_post_marker(match.group(1), match.group(2))

    for kind, url in _walk_media_blocks(blocks):
        _validate_post_marker("imagen" if kind == "image" else "video", url)
