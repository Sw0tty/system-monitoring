from uuid import UUID
from sqlmodel import SQLModel, Field
from datetime import datetime, timezone

from models.task_models import TaskModel, TaskDBModel
from models.base_models import BaseListConfigModel, UUIDMixin, CreatedAtMixin, UpdatedAtMixin



class ScenarioStepModel(BaseListConfigModel):
    name: str
    description: str | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    tasks: list[TaskModel] = []



# class ScenarioStepDBModel(SQLModel, UUIDMixin, CreatedAtMixin, UpdatedAtMixin, table=True):
#     __tablename__ = "scenario_steps"

#     name: str
#     description: str | None = None
#     scenario_id: UUID = Field(foreign_key="scenarios.id", ondelete="CASCADE")


class ScenarioStepCreateModel(SQLModel):
    name: str
    description: str | None = None
    scenario_id: UUID


class ScenarioStepUpdateModel(SQLModel):
    id: UUID
    name: str
    description: str | None = None
    scenario_id: UUID


class ScenarioStepResourceModel(ScenarioStepCreateModel):
    tasks: list[TaskDBModel] = []
    created_at: datetime
    updated_at: datetime
