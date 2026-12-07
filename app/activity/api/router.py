from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.activity.api.dependencies import get_get_metrics, get_record_activity
from app.activity.api.schemas import ActivityCreate, ActivityResponse, metrics_to_json
from app.activity.application.use_cases import GetMetrics, RecordActivity
from app.shared.api.auth import ADMIN_RESPONSES, optional_admin, require_admin
from app.shared.api.rate_limit import SlidingWindowRateLimiter, client_key

# Sin token solo se aceptan visitas, y como mucho ANONYMOUS_LIMIT por conexion cada minuto.
ANONYMOUS_EVENTS = frozenset({"navigation_view"})
ANONYMOUS_LIMIT = 30
ANONYMOUS_WINDOW_SECONDS = 60
ANONYMOUS_EVENT_REQUIRES_TOKEN = "Sin el token de administración solo se pueden registrar visitas (navigation_view)."
TOO_MANY_VISITS = "Demasiadas visitas registradas desde esta conexión. Inténtalo de nuevo en un minuto."

anonymous_limiter = SlidingWindowRateLimiter(ANONYMOUS_LIMIT, ANONYMOUS_WINDOW_SECONDS)

router = APIRouter(prefix="/api", tags=["Activity & Metrics"])


@router.post(
    "/activity",
    response_model=ActivityResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        **ADMIN_RESPONSES,
        429: {
            "description": "Límite de visitas anónimas superado.",
            "content": {"application/json": {"example": {"detail": TOO_MANY_VISITS}}},
        },
    },
)
def log_activity(
    payload: ActivityCreate,
    request: Request,
    is_admin: bool = Depends(optional_admin),
    use_case: RecordActivity = Depends(get_record_activity),
):
    """Registra un evento. Sin token solo acepta `navigation_view` y limita las peticiones por conexión."""
    if not is_admin:
        if payload.event_name not in ANONYMOUS_EVENTS:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=ANONYMOUS_EVENT_REQUIRES_TOKEN,
                headers={"WWW-Authenticate": "Bearer"},
            )
        if not anonymous_limiter.allow(client_key(request)):
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=TOO_MANY_VISITS,
                headers={"Retry-After": str(ANONYMOUS_WINDOW_SECONDS)},
            )
    return ActivityResponse.from_entity(use_case.execute(payload.to_entity()))


@router.get("/metrics", dependencies=[Depends(require_admin)], responses=ADMIN_RESPONSES)
def get_metrics(use_case: GetMetrics = Depends(get_get_metrics)):
    return metrics_to_json(use_case.execute())
