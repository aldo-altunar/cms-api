"""Autenticacion por token para las operaciones de administracion.

El token se lee de la variable de entorno ADMIN_TOKEN (ver app/config.py) y se
envia en la cabecera ``Authorization: Bearer <token>``.
"""

import secrets
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config import settings

MISSING_TOKEN = "Esta operación requiere el token de administración."
INVALID_TOKEN = "El token de administración no es válido."
NOT_CONFIGURED = "La administración no está configurada en el servidor."

_UNAUTHORIZED_HEADERS = {"WWW-Authenticate": "Bearer"}

admin_bearer = HTTPBearer(
    auto_error=False,
    scheme_name="AdminToken",
    description="Token de administración (variable ADMIN_TOKEN del servidor). "
    "Se envía como `Authorization: Bearer <token>`.",
)

ADMIN_RESPONSES = {
    401: {
        "description": "Falta el token de administración o no es válido.",
        "content": {"application/json": {"example": {"detail": MISSING_TOKEN}}},
    },
}


def resolve_admin(credentials: Optional[HTTPAuthorizationCredentials], expected_token: str) -> bool:
    """True si la peticion trae un token valido, False si no trae token.

    Un token presente pero incorrecto responde 401 en lugar de tratarse como
    anonimo, para que el CMS sepa que la contrasena ya no es valida.
    """
    if credentials is None or not credentials.credentials:
        return False
    if not expected_token:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=NOT_CONFIGURED)
    if not secrets.compare_digest(credentials.credentials.encode("utf-8"), expected_token.encode("utf-8")):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=INVALID_TOKEN, headers=_UNAUTHORIZED_HEADERS)
    return True


def optional_admin(credentials: Optional[HTTPAuthorizationCredentials] = Depends(admin_bearer)) -> bool:
    return resolve_admin(credentials, settings.admin_token)


def require_admin(is_admin: bool = Depends(optional_admin)) -> None:
    if not is_admin:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=MISSING_TOKEN, headers=_UNAUTHORIZED_HEADERS)
