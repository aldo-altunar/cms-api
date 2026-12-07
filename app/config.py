import os
from dataclasses import dataclass
from typing import List, Mapping, Optional, Union

from dotenv import load_dotenv
from sqlalchemy.engine import URL

load_dotenv()

DEFAULT_PUBLIC_API_URL = "http://localhost:8000/api"


def _database_url() -> Union[str, URL]:
    database_url = os.getenv("DATABASE_URL")
    if database_url:
        if database_url.startswith(("postgres://", "postgresql://")):
            database_url = database_url.replace("postgres://", "postgresql+psycopg2://", 1)
            database_url = database_url.replace("postgresql://", "postgresql+psycopg2://", 1)
        return database_url
    return URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", ""),
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "cms_db"),
    )


PRODUCTION = "production"
LOCAL_DEV_ORIGINS = ("http://localhost:3000", "http://127.0.0.1:3000")
MIN_ADMIN_TOKEN_LENGTH = 16


class ConfigurationError(RuntimeError):
    """Configuracion invalida: el servidor no debe arrancar con ella."""


def _app_env(environ: Mapping[str, str]) -> str:
    return environ.get("APP_ENV", "development").strip().lower() or "development"


def _cors_origins(environ: Mapping[str, str], app_env: str) -> List[str]:
    origins = [origin.strip().rstrip("/") for origin in environ.get("CORS_ORIGINS", "").split(",") if origin.strip()]
    if app_env != PRODUCTION:
        return origins or list(LOCAL_DEV_ORIGINS)
    if not origins:
        raise ConfigurationError("CORS_ORIGINS es obligatoria en producción: indica los orígenes exactos del frontend.")
    if "*" in origins:
        raise ConfigurationError("CORS_ORIGINS no puede ser '*' en producción: indica los orígenes exactos del frontend.")
    return origins


def _admin_token(environ: Mapping[str, str], app_env: str) -> str:
    token = environ.get("ADMIN_TOKEN", "").strip()
    if app_env == PRODUCTION and len(token) < MIN_ADMIN_TOKEN_LENGTH:
        raise ConfigurationError(
            f"ADMIN_TOKEN es obligatoria en producción y debe tener al menos {MIN_ADMIN_TOKEN_LENGTH} caracteres."
        )
    return token


def _public_api_url(environ: Mapping[str, str], app_env: str) -> Optional[str]:
    """URL publica de la API que se escribe en el HTML de los sitios generados.

    En desarrollo se deduce de cada peticion (sirve tambien desde otra laptop de la red).
    En produccion es obligatoria y https: detras del proxy de la plataforma la peticion
    llega como http y el navegador bloquearia la llamada desde una pagina https.
    """
    url = environ.get("PUBLIC_API_URL", "").strip().rstrip("/") or None
    if app_env == PRODUCTION and (not url or not url.startswith("https://")):
        raise ConfigurationError("PUBLIC_API_URL es obligatoria en producción y debe empezar por https:// (con /api al final).")
    return url


def _client_ip_header(environ: Mapping[str, str]) -> Optional[str]:
    return environ.get("TRUSTED_CLIENT_IP_HEADER", "").strip() or None


@dataclass(frozen=True)
class Settings:
    database_url: Union[str, URL]
    cors_origins: List[str]
    public_api_url: Optional[str]
    app_env: str = "development"
    admin_token: str = ""
    client_ip_header: Optional[str] = None

    @property
    def is_production(self) -> bool:
        return self.app_env == PRODUCTION


def load_settings(environ: Mapping[str, str]) -> Settings:
    app_env = _app_env(environ)
    return Settings(
        database_url=_database_url(),
        cors_origins=_cors_origins(environ, app_env),
        public_api_url=_public_api_url(environ, app_env),
        app_env=app_env,
        admin_token=_admin_token(environ, app_env),
        client_ip_header=_client_ip_header(environ),
    )


settings = load_settings(os.environ)
