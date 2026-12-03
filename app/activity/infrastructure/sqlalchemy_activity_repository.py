from typing import List

from sqlalchemy.orm import Session

from app.activity.domain.entities import ActivityEvent
from app.activity.infrastructure.orm import ActivityLogModel


def _to_entity(row: ActivityLogModel) -> ActivityEvent:
    return ActivityEvent(
        id=row.id,
        site_id=row.site_id,
        event_name=row.event_name,
        target=row.target,
        meta=row.meta if isinstance(row.meta, dict) else {},
        created_at=row.created_at,
    )


class SqlAlchemyActivityRepository:
    def __init__(self, session: Session):
        self._session = session

    def add(self, event: ActivityEvent) -> ActivityEvent:
        row = ActivityLogModel(
            site_id=event.site_id,
            event_name=event.event_name,
            target=event.target,
            meta=dict(event.meta),
        )
        self._session.add(row)
        self._session.commit()
        self._session.refresh(row)
        return _to_entity(row)

    def list_newest_first(self) -> List[ActivityEvent]:
        rows = self._session.query(ActivityLogModel).order_by(ActivityLogModel.id.desc()).all()
        return [_to_entity(row) for row in rows]
