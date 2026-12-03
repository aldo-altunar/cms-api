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

    def execute(self, status: Optional[str] = None) -> List[Post]:
        if not status:
            return self._repository.list()
        try:
            return self._repository.list(PostStatus(status))
        except ValueError:
            return []


class GetPost:
    def __init__(self, repository: PostRepository):
        self._repository = repository

    def execute(self, post_id: int) -> Post:
        return _get_or_raise(self._repository, post_id)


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
