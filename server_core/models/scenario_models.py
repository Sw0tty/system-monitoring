from uuid import UUID
from sqlmodel import SQLModel, Field
from datetime import datetime, timezone

from models.base_models import BaseListConfigModel, UUIDMixin
from models.scenario_step_models import ScenarioStepModel



class ScenarioModel(BaseListConfigModel):
    name: str
    description: str | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    is_active: bool = False
    cookie_id: UUID | None = None
    steps: list[ScenarioStepModel] = []



class ScenarioCreateModel(SQLModel):
    name: str
    description: str | None = None
    is_active: bool = False
    cookie_id: UUID | None = None
    system_id: UUID = Field(foreign_key="systems.id", ondelete="CASCADE")


class ScenarioDBModel(UUIDMixin, ScenarioCreateModel, table=True):
    __tablename__ = "scenarios"

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ScenarioResourceModel(ScenarioCreateModel):
    created_at: datetime
    updated_at: datetime
