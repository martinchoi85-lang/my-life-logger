import uuid
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.post import Visibility


class PostImageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    post_id: uuid.UUID
    content_type: str
    size_bytes: int
    sort_order: int
    created_at: datetime


class TagResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    name: str


class PostCreateRequest(BaseModel):
    entry_date: date = Field(default_factory=date.today)
    title: str | None = Field(default=None, max_length=200)
    content: str = Field(min_length=1)
    visibility: Visibility = Visibility.PRIVATE
    tags: list[str] | None = None


class PostUpdateRequest(BaseModel):
    entry_date: date | None = None
    title: str | None = Field(default=None, max_length=200)
    content: str | None = Field(default=None, min_length=1)
    visibility: Visibility | None = None
    tags: list[str] | None = None


class PostResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    entry_date: date
    title: str | None
    content: str
    visibility: Visibility
    created_at: datetime
    updated_at: datetime
    images: list[PostImageResponse] = []
    tags: list[TagResponse] = []


class PostListResponse(BaseModel):
    items: list[PostResponse]
    total: int


class EntryDatesResponse(BaseModel):
    user_id: uuid.UUID
    dates: list[date]

