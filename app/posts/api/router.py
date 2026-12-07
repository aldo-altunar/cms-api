from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status

from app.posts.api.dependencies import (
    get_create_post,
    get_delete_post,
    get_get_post,
    get_list_posts,
    get_update_post,
)
from app.posts.api.schemas import PostCreate, PostResponse, PostUpdate
from app.posts.application.use_cases import CreatePost, DeletePost, GetPost, ListPosts, UpdatePost
from app.shared.api.auth import ADMIN_RESPONSES, optional_admin, require_admin

router = APIRouter(prefix="/api/posts", tags=["Posts"])


@router.get("", response_model=List[PostResponse])
def read_posts(
    post_status: Optional[str] = Query(default=None, alias="status"),
    is_admin: bool = Depends(optional_admin),
    use_case: ListPosts = Depends(get_list_posts),
):
    """Sin token solo devuelve publicaciones `published`; con token, también los borradores."""
    return [PostResponse.from_entity(post) for post in use_case.execute(post_status, include_drafts=is_admin)]


@router.get("/{post_id}", response_model=PostResponse)
def read_post(post_id: int, is_admin: bool = Depends(optional_admin), use_case: GetPost = Depends(get_get_post)):
    """Sin token, un borrador responde 404 como si no existiera."""
    return PostResponse.from_entity(use_case.execute(post_id, include_drafts=is_admin))


@router.post(
    "",
    response_model=PostResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
    responses=ADMIN_RESPONSES,
)
def create_post(payload: PostCreate, use_case: CreatePost = Depends(get_create_post)):
    return PostResponse.from_entity(use_case.execute(payload.to_entity()))


@router.put("/{post_id}", response_model=PostResponse, dependencies=[Depends(require_admin)], responses=ADMIN_RESPONSES)
def update_post(post_id: int, payload: PostUpdate, use_case: UpdatePost = Depends(get_update_post)):
    return PostResponse.from_entity(use_case.execute(post_id, payload.to_entity()))


@router.delete("/{post_id}", dependencies=[Depends(require_admin)], responses=ADMIN_RESPONSES)
def delete_post(post_id: int, use_case: DeletePost = Depends(get_delete_post)):
    use_case.execute(post_id)
    return {"message": f"Publicacion #{post_id} eliminada correctamente"}
