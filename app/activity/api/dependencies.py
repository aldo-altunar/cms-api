from fastapi import Depends
from sqlalchemy.orm import Session

from app.activity.application.use_cases import GetMetrics, RecordActivity
from app.activity.infrastructure.repository_content_stats import RepositoryContentStats
from app.activity.infrastructure.sqlalchemy_activity_repository import SqlAlchemyActivityRepository
from app.posts.infrastructure.sqlalchemy_post_repository import SqlAlchemyPostRepository
from app.shared.infrastructure.database import get_db
from app.sites.infrastructure.sqlalchemy_site_repository import SqlAlchemySiteRepository


def get_activity_repository(db: Session = Depends(get_db)) -> SqlAlchemyActivityRepository:
    return SqlAlchemyActivityRepository(db)


def get_record_activity(repository=Depends(get_activity_repository)) -> RecordActivity:
    return RecordActivity(repository)


def get_get_metrics(db: Session = Depends(get_db), repository=Depends(get_activity_repository)) -> GetMetrics:
    stats = RepositoryContentStats(SqlAlchemyPostRepository(db), SqlAlchemySiteRepository(db))
    return GetMetrics(repository, stats)
