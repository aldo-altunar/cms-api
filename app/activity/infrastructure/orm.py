from sqlalchemy import JSON, Column, DateTime, Integer, String, func

from app.shared.infrastructure.database import Base


class ActivityLogModel(Base):
    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    site_id = Column(Integer, nullable=True)
    event_name = Column(String(120), nullable=False, default="navigation_view")
    target = Column(String(255), nullable=False, default="/")
    meta = Column(JSON, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
