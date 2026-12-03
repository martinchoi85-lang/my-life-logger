from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_db
from app.repositories.post_repository import SQLAlchemyPostRepository
from app.repositories.storage_repository import LocalFileStorageRepository
from app.repositories.user_repository import SQLAlchemyUserRepository
from app.services.auth_service import AuthService
from app.services.image_service import ImageService
from app.services.post_service import PostService


def get_storage_repo() -> LocalFileStorageRepository:
    settings = get_settings()
    return LocalFileStorageRepository(settings.upload_dir)


def get_auth_service(db: AsyncSession = Depends(get_db)) -> AuthService:
    return AuthService(SQLAlchemyUserRepository(db))


def get_post_service(db: AsyncSession = Depends(get_db)) -> PostService:
    return PostService(SQLAlchemyPostRepository(db), get_storage_repo())


def get_image_service(db: AsyncSession = Depends(get_db)) -> ImageService:
    return ImageService(SQLAlchemyPostRepository(db), get_storage_repo())

