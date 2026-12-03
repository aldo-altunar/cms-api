from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class PostStatus(str, Enum):
    DRAFT = "draft"
    PUBLISHED = "published"


@dataclass
class Post:
    title: str
    status: PostStatus
    category: str
    author: str
    excerpt: str
    content: str
    tags: List[str] = field(default_factory=list)
    blocks: List[Dict[str, Any]] = field(default_factory=list)
    id: Optional[int] = None
    created_at: Optional[datetime] = None

    @property
    def is_published(self) -> bool:
        return self.status is PostStatus.PUBLISHED

    def replace_content(self, changes: "Post") -> None:
        self.title = changes.title
        self.status = changes.status
        self.category = changes.category
        self.tags = list(changes.tags)
        self.author = changes.author
        self.excerpt = changes.excerpt
        self.content = changes.content
        self.blocks = list(changes.blocks)
