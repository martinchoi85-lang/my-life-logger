import uuid
from abc import ABC, abstractmethod
from datetime import date

from sqlalchemy import distinct, extract, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.post import Post, Visibility
from app.models.post_image import PostImage
from app.models.tag import Tag

UNSET = object()


class PostRepository(ABC):
    """Abstract interface for post, tag, and image metadata persistence."""

    @abstractmethod
    async def create(
        self,
        user_id: uuid.UUID,
        entry_date: date,
        title: str | None,
        content: str,
        visibility: Visibility,
        tags: list[Tag],
    ) -> Post: ...

    @abstractmethod
    async def get_by_id(self, user_id: uuid.UUID, post_id: uuid.UUID) -> Post | None: ...

    @abstractmethod
    async def list_by_user(
        self,
        user_id: uuid.UUID,
        visibility: Visibility | None = None,
        tag: str | None = None,
        year: int | None = None,
        month: int | None = None,
        order: str = "desc",
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[Post], int]: ...

    @abstractmethod
    async def get_entry_dates(
        self,
        user_id: uuid.UUID,
        year: int | None = None,
        month: int | None = None,
    ) -> list[date]: ...

    @abstractmethod
    async def update(
        self,
        post: Post,
        *,
        entry_date: date | object = UNSET,
        title: str | None | object = UNSET,
        content: str | object = UNSET,
        visibility: Visibility | object = UNSET,
        tags: list[Tag] | object = UNSET,
    ) -> Post: ...

    @abstractmethod
    async def delete(self, post: Post) -> None: ...

    @abstractmethod
    async def list_public(
        self,
        tag: str | None = None,
        year: int | None = None,
        month: int | None = None,
        order: str = "desc",
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[Post], int]: ...

    @abstractmethod
    async def get_public_by_id(self, post_id: uuid.UUID) -> Post | None: ...

    @abstractmethod
    async def get_or_create_tags(
        self, user_id: uuid.UUID, tag_names: list[str]
    ) -> list[Tag]: ...

    @abstractmethod
    async def add_image(
        self,
        user_id: uuid.UUID,
        post_id: uuid.UUID,
        storage_key: str,
        content_type: str,
        size_bytes: int,
        sort_order: int = 0,
    ) -> PostImage: ...

    @abstractmethod
    async def get_image_by_id(self, image_id: uuid.UUID) -> PostImage | None: ...

    @abstractmethod
    async def delete_image(
        self, user_id: uuid.UUID, post_id: uuid.UUID, image_id: uuid.UUID
    ) -> PostImage | None: ...


class SQLAlchemyPostRepository(PostRepository):
    """SQLAlchemy async implementation of PostRepository."""

    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    @staticmethod
    def _post_load_options():
        return (selectinload(Post.images), selectinload(Post.tags))

    @staticmethod
    def _apply_filters(
        stmt,
        *,
        user_id: uuid.UUID | None = None,
        visibility: Visibility | None = None,
        tag: str | None = None,
        year: int | None = None,
        month: int | None = None,
    ):
        if user_id is not None:
            stmt = stmt.where(Post.user_id == user_id)
        if visibility is not None:
            stmt = stmt.where(Post.visibility == visibility)
        if year is not None:
            stmt = stmt.where(extract("year", Post.entry_date) == year)
        if month is not None:
            stmt = stmt.where(extract("month", Post.entry_date) == month)
        if tag is not None:
            stmt = stmt.where(Post.tags.any(Tag.name == tag))
        return stmt

    async def _list_posts(
        self,
        *,
        user_id: uuid.UUID | None,
        visibility: Visibility | None,
        tag: str | None,
        year: int | None,
        month: int | None,
        order: str,
        limit: int,
        offset: int,
    ) -> tuple[list[Post], int]:
        count_stmt = self._apply_filters(
            select(func.count(Post.id)),
            user_id=user_id,
            visibility=visibility,
            tag=tag,
            year=year,
            month=month,
        )
        total = (await self._db.execute(count_stmt)).scalar_one()

        ordering = (
            (Post.entry_date.asc(), Post.created_at.asc())
            if order == "asc"
            else (Post.entry_date.desc(), Post.created_at.desc())
        )
        data_stmt = (
            self._apply_filters(
                select(Post).options(*self._post_load_options()),
                user_id=user_id,
                visibility=visibility,
                tag=tag,
                year=year,
                month=month,
            )
            .order_by(*ordering)
            .limit(limit)
            .offset(offset)
        )
        items = list((await self._db.execute(data_stmt)).scalars().all())
        return items, total

    async def create(
        self,
        user_id: uuid.UUID,
        entry_date: date,
        title: str | None,
        content: str,
        visibility: Visibility,
        tags: list[Tag],
    ) -> Post:
        post = Post(
            user_id=user_id,
            entry_date=entry_date,
            title=title,
            content=content,
            visibility=visibility,
            tags=tags,
        )
        self._db.add(post)
        await self._db.commit()
        return await self.get_by_id(user_id, post.id)  # type: ignore[return-value]

    async def get_by_id(self, user_id: uuid.UUID, post_id: uuid.UUID) -> Post | None:
        stmt = (
            select(Post)
            .options(*self._post_load_options())
            .where(Post.id == post_id, Post.user_id == user_id)
        )
        return (await self._db.execute(stmt)).scalar_one_or_none()

    async def list_by_user(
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
        return await self._list_posts(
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
        stmt = (
            self._apply_filters(
                select(distinct(Post.entry_date)),
                user_id=user_id,
                year=year,
                month=month,
            )
            .order_by(Post.entry_date.desc())
        )
        return list((await self._db.execute(stmt)).scalars().all())

    async def update(
        self,
        post: Post,
        *,
        entry_date: date | object = UNSET,
        title: str | None | object = UNSET,
        content: str | object = UNSET,
        visibility: Visibility | object = UNSET,
        tags: list[Tag] | object = UNSET,
    ) -> Post:
        if entry_date is not UNSET:
            post.entry_date = entry_date  # type: ignore[assignment]
        if title is not UNSET:
            post.title = title  # type: ignore[assignment]
        if content is not UNSET:
            post.content = content  # type: ignore[assignment]
        if visibility is not UNSET:
            post.visibility = visibility  # type: ignore[assignment]
        if tags is not UNSET:
            post.tags = tags  # type: ignore[assignment]

        await self._db.commit()
        return await self.get_by_id(post.user_id, post.id)  # type: ignore[return-value]

    async def delete(self, post: Post) -> None:
        await self._db.delete(post)
        await self._db.commit()

    async def list_public(
        self,
        tag: str | None = None,
        year: int | None = None,
        month: int | None = None,
        order: str = "desc",
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[Post], int]:
        return await self._list_posts(
            user_id=None,
            visibility=Visibility.PUBLIC,
            tag=tag,
            year=year,
            month=month,
            order=order,
            limit=limit,
            offset=offset,
        )

    async def get_public_by_id(self, post_id: uuid.UUID) -> Post | None:
        stmt = (
            select(Post)
            .options(*self._post_load_options())
            .where(Post.id == post_id, Post.visibility == Visibility.PUBLIC)
        )
        return (await self._db.execute(stmt)).scalar_one_or_none()

    async def get_or_create_tags(
        self, user_id: uuid.UUID, tag_names: list[str]
    ) -> list[Tag]:
        unique_names = list(dict.fromkeys(name.strip() for name in tag_names if name.strip()))
        if not unique_names:
            return []

        stmt = select(Tag).where(Tag.user_id == user_id, Tag.name.in_(unique_names))
        existing = list((await self._db.execute(stmt)).scalars().all())
        existing_map = {tag.name: tag for tag in existing}

        tags: list[Tag] = []
        for name in unique_names:
            if name in existing_map:
                tags.append(existing_map[name])
            else:
                new_tag = Tag(user_id=user_id, name=name)
                self._db.add(new_tag)
                tags.append(new_tag)
        await self._db.flush()
        return tags

    async def add_image(
        self,
        user_id: uuid.UUID,
        post_id: uuid.UUID,
        storage_key: str,
        content_type: str,
        size_bytes: int,
        sort_order: int = 0,
    ) -> PostImage:
        image = PostImage(
            user_id=user_id,
            post_id=post_id,
            storage_key=storage_key,
            content_type=content_type,
            size_bytes=size_bytes,
            sort_order=sort_order,
        )
        self._db.add(image)
        await self._db.commit()
        await self._db.refresh(image)
        return image

    async def get_image_by_id(self, image_id: uuid.UUID) -> PostImage | None:
        stmt = (
            select(PostImage)
            .options(selectinload(PostImage.post))
            .where(PostImage.id == image_id)
        )
        return (await self._db.execute(stmt)).scalar_one_or_none()

    async def delete_image(
        self, user_id: uuid.UUID, post_id: uuid.UUID, image_id: uuid.UUID
    ) -> PostImage | None:
        stmt = select(PostImage).where(
            PostImage.id == image_id,
            PostImage.post_id == post_id,
            PostImage.user_id == user_id,
        )
        image = (await self._db.execute(stmt)).scalar_one_or_none()
        if image is None:
            return None
        await self._db.delete(image)
        await self._db.commit()
        return image

