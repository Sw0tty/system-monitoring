from uuid import UUID
from pydantic import Field
from datetime import datetime, timezone

from models.task_models import TaskModel
from models.base_models import BaseListConfigModel



class ScenarioStepModel(BaseListConfigModel):
    name: str
    description: str | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    tasks: list[TaskModel] = []
