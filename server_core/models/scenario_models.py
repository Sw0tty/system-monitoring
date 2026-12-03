from uuid import UUID
from pydantic import Field
from datetime import datetime, timezone

from models.base_models import BaseListConfigModel
from models.scenario_step_models import ScenarioStepModel



class ScenarioModel(BaseListConfigModel):
    name: str
    description: str | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    is_active: bool = False
    cookie_id: UUID | None = None
    steps: list[ScenarioStepModel] = []
