import os
from dataclasses import dataclass
from typing import List, Union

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


def _cors_origins() -> List[str]:
    return [origin.strip() for origin in os.getenv("CORS_ORIGINS", "*").split(",") if origin.strip()]


@dataclass(frozen=True)
class Settings:
    database_url: Union[str, URL]
    cors_origins: List[str]
    public_api_url: str


settings = Settings(
    database_url=_database_url(),
    cors_origins=_cors_origins(),
    public_api_url=os.getenv("PUBLIC_API_URL", DEFAULT_PUBLIC_API_URL),
)
