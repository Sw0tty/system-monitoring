from typing import Any
from sqlalchemy import JSON
from sqlmodel import SQLModel, Field
from datetime import datetime, timezone

from models.base_models import BaseListConfigModel, UUIDMixin



class TaskModel(BaseListConfigModel):
    name: str
    description: str | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    action_code: str
    action_args: dict[str, Any] | None = {}



class TaskCreateModel(SQLModel):
    name: str
    description: str | None = None
    action_code: str
    action_args: dict[str, Any] = {}


class TaskDBModel(UUIDMixin, TaskCreateModel, table=True):
    __tablename__ = "tasks"

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    action_args: dict[str, Any] = Field(default_factory=dict, sa_type=JSON)


class TaskResourceModel(TaskCreateModel):
    pass
