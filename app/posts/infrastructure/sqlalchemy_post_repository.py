from typing import List, Optional

from sqlalchemy.orm import Session

from app.posts.domain.entities import Post, PostStatus
from app.posts.infrastructure.orm import PostModel


def _to_entity(row: PostModel) -> Post:
    return Post(
        id=row.id,
        title=row.title,
        status=PostStatus(row.status),
        category=row.category,
        tags=list(row.tags or []),
        author=row.author,
        excerpt=row.excerpt,
        content=row.content,
        blocks=list(row.blocks or []),
        created_at=row.created_at,
    )


def _apply(row: PostModel, post: Post) -> None:
    row.title = post.title
    row.status = post.status.value
    row.category = post.category
    row.tags = list(post.tags)
    row.author = post.author
    row.excerpt = post.excerpt
    row.content = post.content
    row.blocks = list(post.blocks)


class SqlAlchemyPostRepository:
    def __init__(self, session: Session):
        self._session = session

    def list(self, status: Optional[PostStatus] = None) -> List[Post]:
        query = self._session.query(PostModel)
        if status is not None:
            query = query.filter(PostModel.status == status.value)
        return [_to_entity(row) for row in query.order_by(PostModel.id.desc()).all()]

    def get(self, post_id: int) -> Optional[Post]:
        row = self._session.get(PostModel, post_id)
        return _to_entity(row) if row else None

    def add(self, post: Post) -> Post:
        row = PostModel()
        _apply(row, post)
        self._session.add(row)
        self._session.commit()
        self._session.refresh(row)
        return _to_entity(row)

    def update(self, post: Post) -> Post:
        row = self._session.get(PostModel, post.id)
        _apply(row, post)
        self._session.commit()
        self._session.refresh(row)
        return _to_entity(row)

    def delete(self, post_id: int) -> None:
        row = self._session.get(PostModel, post_id)
        if row is not None:
            self._session.delete(row)
            self._session.commit()

    def count(self, status: Optional[PostStatus] = None) -> int:
        query = self._session.query(PostModel)
        if status is not None:
            query = query.filter(PostModel.status == status.value)
        return query.count()
