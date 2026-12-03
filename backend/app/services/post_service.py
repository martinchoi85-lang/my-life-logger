import re
import uuid
from datetime import date

from fastapi import HTTPException, status

from app.models.post import Post, Visibility
from app.repositories.post_repository import UNSET, PostRepository
from app.repositories.storage_repository import FileStorageRepository
from app.schemas.post import PostCreateRequest, PostUpdateRequest

HASHTAG_PATTERN = re.compile(r"#([0-9A-Za-z가-힣_-]+)")


def extract_hashtags(content: str, explicit_tags: list[str] | None = None) -> list[str]:
    """Parse #hashtags from content and merge with any explicit tag names."""
    parsed = HASHTAG_PATTERN.findall(content)
    combined: list[str] = []
    for raw in [*(explicit_tags or []), *parsed]:
        cleaned = raw.lstrip("#").strip()
        if cleaned and cleaned not in combined:
            combined.append(cleaned[:64])
    return combined


class PostService:
    """Business logic for private/public life log posts and tags."""

    def __init__(
        self, post_repo: PostRepository, storage_repo: FileStorageRepository
    ) -> None:
        self._post_repo = post_repo
        self._storage_repo = storage_repo

    async def create_post(
        self, user_id: uuid.UUID, payload: PostCreateRequest
    ) -> Post:
        tag_names = extract_hashtags(payload.content, payload.tags)
        tags = await self._post_repo.get_or_create_tags(user_id, tag_names)
        return await self._post_repo.create(
            user_id=user_id,
            entry_date=payload.entry_date,
            title=payload.title,
            content=payload.content,
            visibility=payload.visibility,
            tags=tags,
        )

    async def get_post(self, user_id: uuid.UUID, post_id: uuid.UUID) -> Post:
        post = await self._post_repo.get_by_id(user_id, post_id)
        if post is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found",
            )
        return post

    async def list_posts(
        self,
        user_id: uuid.UUID,
        visibility: Visibility | None = None,
        tag: str | None = None,
        year: int | None = None,
        month: int | None = None,
        order: str = "desc",
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[Post], int]:
        return await self._post_repo.list_by_user(
            user_id=user_id,
            visibility=visibility,
            tag=tag,
            year=year,
            month=month,
            order=order,
            limit=limit,
            offset=offset,
        )

    async def get_entry_dates(
        self,
        user_id: uuid.UUID,
        year: int | None = None,
        month: int | None = None,
    ) -> list[date]:
        return await self._post_repo.get_entry_dates(user_id, year=year, month=month)

    async def update_post(
        self,
        user_id: uuid.UUID,
        post_id: uuid.UUID,
        payload: PostUpdateRequest,
    ) -> Post:
        post = await self.get_post(user_id, post_id)
        fields = payload.model_fields_set

        next_content = payload.content if "content" in fields and payload.content is not None else post.content
        next_tags: list | object = UNSET
        if "content" in fields or "tags" in fields:
            tag_names = extract_hashtags(next_content, payload.tags if "tags" in fields else None)
            next_tags = await self._post_repo.get_or_create_tags(user_id, tag_names)

        return await self._post_repo.update(
            post,
            entry_date=payload.entry_date if "entry_date" in fields else UNSET,
            title=payload.title if "title" in fields else UNSET,
            content=payload.content if "content" in fields else UNSET,
            visibility=payload.visibility if "visibility" in fields else UNSET,
            tags=next_tags,
        )

    async def delete_post(self, user_id: uuid.UUID, post_id: uuid.UUID) -> None:
        post = await self.get_post(user_id, post_id)
        storage_keys = [img.storage_key for img in post.images]
        await self._post_repo.delete(post)
        for key in storage_keys:
            await self._storage_repo.delete(key)

    async def list_public_posts(
        self,
        tag: str | None = None,
        year: int | None = None,
        month: int | None = None,
        order: str = "desc",
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[Post], int]:
        return await self._post_repo.list_public(
            tag=tag,
            year=year,
            month=month,
            order=order,
            limit=limit,
            offset=offset,
        )

    async def get_public_post(self, post_id: uuid.UUID) -> Post:
        post = await self._post_repo.get_public_by_id(post_id)
        if post is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Public post not found",
            )
        return post

