import uuid
from typing import Literal

from fastapi import APIRouter, Depends, File, Form, Query, Request, Response, UploadFile, status

from app.api.v1.deps import get_image_service, get_post_service
from app.core.security import get_current_user
from app.models.post import Visibility
from app.models.user import User
from app.schemas.post import (
    EntryDatesResponse,
    PostCreateRequest,
    PostImageResponse,
    PostListResponse,
    PostResponse,
    PostUpdateRequest,
)
from app.services.image_service import ImageService
from app.services.post_service import PostService

router = APIRouter(prefix="/posts", tags=["posts"])


@router.post("", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
async def create_post(
    payload: PostCreateRequest,
    current_user: User = Depends(get_current_user),
    post_service: PostService = Depends(get_post_service),
) -> PostResponse:
    post = await post_service.create_post(current_user.id, payload)
    return PostResponse.model_validate(post)


@router.get("", response_model=PostListResponse)
async def list_posts(
    visibility: Visibility | None = None,
    tag: str | None = None,
    year: int | None = Query(default=None, ge=1900, le=2100),
    month: int | None = Query(default=None, ge=1, le=12),
    order: Literal["asc", "desc"] = "desc",
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    post_service: PostService = Depends(get_post_service),
) -> PostListResponse:
    items, total = await post_service.list_posts(
        user_id=current_user.id,
        visibility=visibility,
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


@router.get("/dates", response_model=EntryDatesResponse)
async def get_entry_dates(
    year: int | None = Query(default=None, ge=1900, le=2100),
    month: int | None = Query(default=None, ge=1, le=12),
    current_user: User = Depends(get_current_user),
    post_service: PostService = Depends(get_post_service),
) -> EntryDatesResponse:
    dates = await post_service.get_entry_dates(current_user.id, year=year, month=month)
    return EntryDatesResponse(user_id=current_user.id, dates=dates)


@router.get("/{post_id}", response_model=PostResponse)
async def get_post(
    post_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    post_service: PostService = Depends(get_post_service),
) -> PostResponse:
    post = await post_service.get_post(current_user.id, post_id)
    return PostResponse.model_validate(post)


@router.patch("/{post_id}", response_model=PostResponse)
async def update_post(
    post_id: uuid.UUID,
    payload: PostUpdateRequest,
    current_user: User = Depends(get_current_user),
    post_service: PostService = Depends(get_post_service),
) -> PostResponse:
    post = await post_service.update_post(current_user.id, post_id, payload)
    return PostResponse.model_validate(post)


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(
    post_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    post_service: PostService = Depends(get_post_service),
) -> Response:
    await post_service.delete_post(current_user.id, post_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/{post_id}/images",
    response_model=PostImageResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_post_image(
    post_id: uuid.UUID,
    request: Request,
    file: UploadFile = File(...),
    sort_order: int = Form(0),
    current_user: User = Depends(get_current_user),
    image_service: ImageService = Depends(get_image_service),
) -> PostImageResponse:
    raw_len = request.headers.get("content-length")
    content_length = int(raw_len) if raw_len and raw_len.isdigit() else None
    image = await image_service.upload_image(
        user_id=current_user.id,
        post_id=post_id,
        file=file,
        content_length=content_length,
        sort_order=sort_order,
    )
    return PostImageResponse.model_validate(image)


@router.delete(
    "/{post_id}/images/{image_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_post_image(
    post_id: uuid.UUID,
    image_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    image_service: ImageService = Depends(get_image_service),
) -> Response:
    await image_service.delete_image(current_user.id, post_id, image_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

