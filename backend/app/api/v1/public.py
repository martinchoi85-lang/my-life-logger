import uuid
from typing import Literal

from fastapi import APIRouter, Depends, Query, Response

from app.api.v1.deps import get_image_service, get_post_service
from app.core.security import get_optional_current_user
from app.models.post import Visibility
from app.models.user import User
from app.schemas.post import PostListResponse, PostResponse
from app.services.image_service import ImageService
from app.services.post_service import PostService

router = APIRouter(tags=["public"])


@router.get("/public/posts", response_model=PostListResponse)
async def list_public_posts(
    tag: str | None = None,
    year: int | None = Query(default=None, ge=1900, le=2100),
    month: int | None = Query(default=None, ge=1, le=12),
    order: Literal["asc", "desc"] = "desc",
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    post_service: PostService = Depends(get_post_service),
) -> PostListResponse:
    items, total = await post_service.list_public_posts(
        tag=tag,
        year=year,
        month=month,
        order=order,
        limit=limit,
        offset=offset,
    )
    return PostListResponse(
        items=[PostResponse.model_validate(item) for item in items],
        total=total,
    )


@router.get("/public/posts/{post_id}", response_model=PostResponse)
async def get_public_post(
    post_id: uuid.UUID,
    post_service: PostService = Depends(get_post_service),
) -> PostResponse:
    post = await post_service.get_public_post(post_id)
    return PostResponse.model_validate(post)


@router.get("/images/{image_id}")
async def get_image(
    image_id: uuid.UUID,
    current_user: User | None = Depends(get_optional_current_user),
    image_service: ImageService = Depends(get_image_service),
) -> Response:
    requester_id = current_user.id if current_user is not None else None
    image, data = await image_service.get_image(image_id, requester_id)
    cache_control = (
        "public, max-age=3600"
        if image.post.visibility == Visibility.PUBLIC
        else "private, no-store"
    )
    return Response(
        content=data,
        media_type=image.content_type,
        headers={"Cache-Control": cache_control},
    )

