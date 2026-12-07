from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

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


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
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
