import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError

from app.activity.api.router import router as activity_router
from app.activity.infrastructure import orm as activity_orm  # noqa: F401  (registers the table)
from app.config import settings
from app.landing.api.router import DEFAULT_CONFIG_HEADER
from app.landing.api.router import router as landing_router
from app.landing.infrastructure import orm as landing_orm  # noqa: F401
from app.posts.api.router import router as posts_router
from app.posts.infrastructure import orm as posts_orm  # noqa: F401
from app.shared.api.router import router as auth_router
from app.shared.domain.errors import DomainValidationError, NotFoundError
from app.shared.infrastructure.database import Base, engine
from app.sites.api.router import router as sites_router
from app.sites.infrastructure import orm as sites_orm  # noqa: F401


logger = logging.getLogger("app")

DATABASE_UNAVAILABLE = "La base de datos no está disponible en este momento. Inténtalo de nuevo en unos segundos."


def _error_name(exc: OperationalError) -> str:
    # Solo el tipo de error: el mensaje del controlador puede incluir host y usuario.
    return type(exc.orig or exc).__name__


def create_missing_tables() -> None:
    """Crea las tablas que falten. Si la base no responde, el servidor arranca igual.

    Asi una base gratuita que tarda en despertar no hace fallar el despliegue: las
    peticiones que la necesiten responderan 503 hasta que vuelva.
    """
    try:
        Base.metadata.create_all(bind=engine)
    except OperationalError as exc:
        logger.warning("La base de datos no respondió al arrancar (%s); no se comprobaron las tablas.", _error_name(exc))


@asynccontextmanager
async def lifespan(_: FastAPI):
    create_missing_tables()
    yield


app = FastAPI(title="DevBlog CMS API", version="3.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=[DEFAULT_CONFIG_HEADER],
)


@app.exception_handler(NotFoundError)
async def handle_not_found(_: Request, exc: NotFoundError):
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(OperationalError)
async def handle_database_unavailable(_: Request, exc: OperationalError):
    logger.error("Error de conexión con la base de datos (%s).", _error_name(exc))
    return JSONResponse(status_code=503, content={"detail": DATABASE_UNAVAILABLE}, headers={"Retry-After": "10"})


@app.exception_handler(DomainValidationError)
async def handle_domain_validation(_: Request, exc: DomainValidationError):
    return JSONResponse(status_code=422, content={"detail": str(exc)})


app.include_router(auth_router)
app.include_router(posts_router)
app.include_router(sites_router)
app.include_router(activity_router)
app.include_router(landing_router)


@app.get("/")
def root():
    return {"status": "ok", "service": "DevBlog CMS API"}
