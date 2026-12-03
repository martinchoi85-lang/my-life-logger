import uuid

from fastapi import HTTPException, UploadFile, status

from app.core.config import get_settings
from app.models.post import Visibility
from app.models.post_image import PostImage
from app.repositories.post_repository import PostRepository
from app.repositories.storage_repository import FileStorageRepository

ALLOWED_MIME_TYPES: dict[str, str] = {
    "image/webp": "webp",
    "image/jpeg": "jpg",
    "image/png": "png",
}


def _matches_magic_bytes(content_type: str, data: bytes) -> bool:
    """Verify binary header matches the declared image MIME type."""
    if content_type == "image/webp":
        return len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP"
    if content_type == "image/jpeg":
        return len(data) >= 3 and data[:3] == b"\xff\xd8\xff"
    if content_type == "image/png":
        return len(data) >= 8 and data[:8] == b"\x89PNG\r\n\x1a\n"
    return False


class ImageService:
    """Business logic for validated image upload, deletion, and access-controlled retrieval."""

    def __init__(
        self, post_repo: PostRepository, storage_repo: FileStorageRepository
    ) -> None:
        self._post_repo = post_repo
        self._storage_repo = storage_repo

    async def upload_image(
        self,
        user_id: uuid.UUID,
        post_id: uuid.UUID,
        file: UploadFile,
        content_length: int | None = None,
        sort_order: int = 0,
    ) -> PostImage:
        settings = get_settings()
        max_bytes = settings.max_upload_bytes

        post = await self._post_repo.get_by_id(user_id, post_id)
        if post is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found",
            )

        if content_length is not None and content_length > max_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"Image exceeds maximum size of {max_bytes} bytes",
            )

        content_type = (file.content_type or "").lower()
        if content_type not in ALLOWED_MIME_TYPES:
            raise HTTPException(
                status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                detail="Unsupported image format; allowed: image/webp, image/jpeg, image/png",
            )

        data = await file.read(max_bytes + 1)
        if len(data) > max_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"Image exceeds maximum size of {max_bytes} bytes",
            )

        if not _matches_magic_bytes(content_type, data):
            raise HTTPException(
                status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                detail="File signature does not match declared MIME type",
            )

        ext = ALLOWED_MIME_TYPES[content_type]
        storage_key = await self._storage_repo.save(user_id, ext, data)
        try:
            return await self._post_repo.add_image(
                user_id=user_id,
                post_id=post_id,
                storage_key=storage_key,
                content_type=content_type,
                size_bytes=len(data),
                sort_order=sort_order,
            )
        except Exception:
            await self._storage_repo.delete(storage_key)
            raise

    async def delete_image(
        self, user_id: uuid.UUID, post_id: uuid.UUID, image_id: uuid.UUID
    ) -> None:
        deleted = await self._post_repo.delete_image(user_id, post_id, image_id)
        if deleted is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Image not found",
            )
        await self._storage_repo.delete(deleted.storage_key)

    async def get_image(
        self, image_id: uuid.UUID, requester_user_id: uuid.UUID | None
    ) -> tuple[PostImage, bytes]:
        image = await self._post_repo.get_image_by_id(image_id)
        if image is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Image not found",
            )

        is_public = image.post.visibility == Visibility.PUBLIC
        is_owner = requester_user_id is not None and requester_user_id == image.user_id
        if not (is_public or is_owner):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Image not found",
            )

        data = await self._storage_repo.read(image.storage_key)
        if data is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Image file not found",
            )
        return image, data

