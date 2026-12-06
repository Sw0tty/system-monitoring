from typing import Any
from uuid import UUID, uuid4
from pydantic import field_validator
from sqlmodel import SQLModel, Field
from datetime import datetime, timezone



class BaseListConfigModel(SQLModel):
    id: UUID = Field(default_factory=uuid4)

    @field_validator("id", mode="before")
    @classmethod
    def set_id_if_none(cls, v: Any) -> Any:
        return uuid4() if v is None else v

class UUIDMixin:
    id: UUID = Field(default_factory=uuid4, primary_key=True)

class CreatedAtMixin:
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        nullable=False
    )

class UpdatedAtMixin:
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        nullable=False,
        sa_column_kwargs={"onupdate": lambda: datetime.now(timezone.utc)}
    )
    