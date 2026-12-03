from typing import Optional

from app.posts.domain.entities import PostStatus
from app.posts.domain.ports import PostRepository
from app.sites.domain.ports import SiteRepository


class RepositoryContentStats:
    def __init__(self, posts: PostRepository, sites: SiteRepository):
        self._posts = posts
        self._sites = sites

    def count_posts(self, status: Optional[str] = None) -> int:
        return self._posts.count(PostStatus(status) if status else None)

    def count_sites(self) -> int:
        return self._sites.count()
