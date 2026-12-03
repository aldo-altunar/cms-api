from datetime import datetime
from typing import Any, Dict, List, Literal

from pydantic import BaseModel, Field

from app.posts.domain.entities import Post, PostStatus


class PostBase(BaseModel):
    title: str
    status: Literal["draft", "published"] = "published"
    category: str = "Ingenieria & UX"
    tags: List[str] = Field(default_factory=list)
    author: str = "Aldo Cruz Altunar"
    excerpt: str
    content: str
    blocks: List[Dict[str, Any]] = Field(default_factory=list)

    def to_entity(self) -> Post:
        return Post(
            title=self.title,
            status=PostStatus(self.status),
            category=self.category,
            tags=list(self.tags),
            author=self.author,
            excerpt=self.excerpt,
            content=self.content,
            blocks=list(self.blocks),
        )


class PostCreate(PostBase):
    pass


class PostUpdate(PostBase):
    pass


class PostResponse(PostBase):
    id: int
    created_at: datetime

    @classmethod
    def from_entity(cls, post: Post) -> "PostResponse":
        return cls(
            id=post.id,
            created_at=post.created_at,
            title=post.title,
            status=post.status.value,
            category=post.category,
            tags=post.tags,
            author=post.author,
            excerpt=post.excerpt,
            content=post.content,
            blocks=post.blocks,
        )
