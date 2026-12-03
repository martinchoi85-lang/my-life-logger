import asyncio
import os
import uuid
from abc import ABC, abstractmethod
from pathlib import Path

import aiofiles


class FileStorageRepository(ABC):
    """Abstract interface for binary image storage."""

    @abstractmethod
    async def save(self, user_id: uuid.UUID, ext: str, data: bytes) -> str: ...

    @abstractmethod
    async def read(self, storage_key: str) -> bytes | None: ...

    @abstractmethod
    async def delete(self, storage_key: str) -> None: ...


class LocalFileStorageRepository(FileStorageRepository):
    """Async local filesystem storage scoped under upload_dir."""

    def __init__(self, upload_dir: str) -> None:
        self._base_dir = Path(upload_dir).resolve()

    def _resolve_safe_path(self, storage_key: str) -> Path:
        target = (self._base_dir / storage_key).resolve()
        if not target.is_relative_to(self._base_dir):
            raise ValueError("Invalid storage key path")
        return target

    async def save(self, user_id: uuid.UUID, ext: str, data: bytes) -> str:
        safe_ext = ext.lstrip(".").lower()
        storage_key = f"{user_id}/{uuid.uuid4()}.{safe_ext}"
        target = self._resolve_safe_path(storage_key)
        await asyncio.to_thread(os.makedirs, target.parent, exist_ok=True)
        async with aiofiles.open(target, "wb") as f:
            await f.write(data)
        return storage_key

    async def read(self, storage_key: str) -> bytes | None:
        target = self._resolve_safe_path(storage_key)
        if not await asyncio.to_thread(target.is_file):
            return None
        async with aiofiles.open(target, "rb") as f:
            return await f.read()

    async def delete(self, storage_key: str) -> None:
        target = self._resolve_safe_path(storage_key)
        if await asyncio.to_thread(target.is_file):
            await asyncio.to_thread(target.unlink)

