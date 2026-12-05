from uuid import UUID
from sqlmodel import SQLModel, Field
from datetime import datetime, timezone

from models.task_models import TaskModel, TaskDBModel
from models.base_models import BaseListConfigModel, UUIDMixin



class ScenarioStepModel(BaseListConfigModel):
    name: str
    description: str | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    tasks: list[TaskModel] = []



class ScenarioStepCreateModel(SQLModel):
    name: str
    description: str | None = None
    scenario_id: UUID = Field(foreign_key="scenarios.id", ondelete="CASCADE")


class ScenarioStepDBModel(UUIDMixin, ScenarioStepCreateModel, table=True):
    __tablename__ = "scenario_steps"

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ScenarioStepResourceModel(ScenarioStepCreateModel):
    tasks: list[TaskDBModel] = []
    created_at: datetime
    updated_at: datetime
