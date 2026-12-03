from fastapi import Depends
from sqlalchemy.orm import Session

from app.posts.application.use_cases import CreatePost, DeletePost, GetPost, ListPosts, UpdatePost
from app.posts.infrastructure.sqlalchemy_post_repository import SqlAlchemyPostRepository
from app.shared.infrastructure.database import get_db


def get_post_repository(db: Session = Depends(get_db)) -> SqlAlchemyPostRepository:
    return SqlAlchemyPostRepository(db)


def get_list_posts(repository: SqlAlchemyPostRepository = Depends(get_post_repository)) -> ListPosts:
    return ListPosts(repository)


def get_get_post(repository: SqlAlchemyPostRepository = Depends(get_post_repository)) -> GetPost:
    return GetPost(repository)


def get_create_post(repository: SqlAlchemyPostRepository = Depends(get_post_repository)) -> CreatePost:
    return CreatePost(repository)


def get_update_post(repository: SqlAlchemyPostRepository = Depends(get_post_repository)) -> UpdatePost:
    return UpdatePost(repository)


def get_delete_post(repository: SqlAlchemyPostRepository = Depends(get_post_repository)) -> DeletePost:
    return DeletePost(repository)
