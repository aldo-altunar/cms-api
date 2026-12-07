from typing import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker

from app.config import settings

# connect_timeout: si la base no responde (p. ej. un plan gratuito que esta despertando),
# la peticion falla en segundos en lugar de quedarse colgada.
DB_CONNECT_TIMEOUT_SECONDS = 10

engine = create_engine(
    settings.database_url,
    connect_args={"client_encoding": "utf8", "connect_timeout": DB_CONNECT_TIMEOUT_SECONDS},
    pool_pre_ping=True,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db() -> Iterator[Session]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
