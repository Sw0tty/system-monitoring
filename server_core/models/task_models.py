from uuid import UUID
from typing import Any
from sqlalchemy import JSON
from sqlmodel import SQLModel, Field
from datetime import datetime, timezone

from models.base_models import BaseListConfigModel, UUIDMixin, CreatedAtMixin, UpdatedAtMixin



class TaskModel(BaseListConfigModel):
    name: str
    description: str | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    action_code: str
    action_args: dict[str, Any] | None = {}



class TaskDBModel(SQLModel, UUIDMixin, CreatedAtMixin, UpdatedAtMixin, table=True):
    __tablename__ = "tasks"  # type: ignore[assignment]

    name: str
    description: str | None = None
    action_code: str
    action_args: dict[str, Any] = Field(default_factory=dict, sa_type=JSON)


class TaskCreateModel(SQLModel):
    name: str
    description: str | None = None
    action_code: str
    action_args: dict[str, Any] = {}


class TaskUpdateModel(SQLModel):
    id: UUID
    name: str
    description: str | None = None
    action_code: str
    action_args: dict[str, Any] = {}


class TaskResourceModel(TaskCreateModel):
    pass
