from fastapi import APIRouter, Depends

from app.shared.api.auth import ADMIN_RESPONSES, require_admin

router = APIRouter(prefix="/api/auth", tags=["Auth"])


@router.get("/session", dependencies=[Depends(require_admin)], responses=ADMIN_RESPONSES)
def check_admin_session():
    """Comprueba el token de administración. El CMS la usa al pedir la contraseña."""
    return {"authenticated": True}
