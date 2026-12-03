from sqlalchemy import JSON, Column, DateTime, Integer, String, Text, func

from app.shared.infrastructure.database import Base


class PostModel(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    status = Column(String(32), nullable=False, default="published")
    category = Column(String(120), nullable=False, default="Ingenieria & UX")
    tags = Column(JSON, nullable=False, default=list)
    author = Column(String(120), nullable=False, default="Aldo Cruz Altunar")
    excerpt = Column(Text, nullable=False)
    content = Column(Text, nullable=False)
    blocks = Column(JSON, nullable=False, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
