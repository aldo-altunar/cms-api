from typing import List, Optional

from app.posts.domain.entities import Post, PostStatus
from app.posts.domain.ports import PostRepository
from app.shared.domain.errors import NotFoundError

POST_NOT_FOUND = "Publicacion no encontrada"


def _get_or_raise(repository: PostRepository, post_id: int) -> Post:
    post = repository.get(post_id)
    if post is None:
        raise NotFoundError(POST_NOT_FOUND)
    return post


class ListPosts:
    def __init__(self, repository: PostRepository):
        self._repository = repository

    def execute(self, status: Optional[str] = None, include_drafts: bool = False) -> List[Post]:
        """Lista publicaciones. Sin ``include_drafts`` (peticion anonima) solo ve las publicadas."""
        if not status:
            return self._repository.list(None if include_drafts else PostStatus.PUBLISHED)
        try:
            requested = PostStatus(status)
        except ValueError:
            return []
        if requested is not PostStatus.PUBLISHED and not include_drafts:
            return []
        return self._repository.list(requested)


class GetPost:
    def __init__(self, repository: PostRepository):
        self._repository = repository

    def execute(self, post_id: int, include_drafts: bool = False) -> Post:
        """Un borrador pedido sin ``include_drafts`` responde como si no existiera."""
        post = _get_or_raise(self._repository, post_id)
        if not include_drafts and not post.is_published:
            raise NotFoundError(POST_NOT_FOUND)
        return post


class CreatePost:
    def __init__(self, repository: PostRepository):
        self._repository = repository

    def execute(self, post: Post) -> Post:
        return self._repository.add(post)


class UpdatePost:
    def __init__(self, repository: PostRepository):
        self._repository = repository

    def execute(self, post_id: int, changes: Post) -> Post:
        post = _get_or_raise(self._repository, post_id)
        post.replace_content(changes)
        return self._repository.update(post)


class DeletePost:
    def __init__(self, repository: PostRepository):
        self._repository = repository

    def execute(self, post_id: int) -> None:
        _get_or_raise(self._repository, post_id)
        self._repository.delete(post_id)
