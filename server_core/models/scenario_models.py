from uuid import UUID
from typing import Any
from sqlalchemy import JSON
from sqlmodel import SQLModel, Field
from datetime import datetime, timezone

from models.scenario_flow_models import ScenarioFlowModel
from models.scenario_step_models import ScenarioStepModel
from models.base_models import BaseListConfigModel, UUIDMixin, CreatedAtMixin, UpdatedAtMixin



class ScenarioModel(BaseListConfigModel):
    name: str
    description: str | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    is_active: bool = False
    cookie_id: UUID | None = None
    steps: list[ScenarioStepModel] = []



class ScenarioDBModel(SQLModel, UUIDMixin, CreatedAtMixin, UpdatedAtMixin, table=True):
    __tablename__ = "scenarios"  # type: ignore[assignment]

    name: str
    description: str | None = None
    is_active: bool = False
    cookie_id: UUID | None = None
    system_id: UUID = Field(foreign_key="systems.id", ondelete="CASCADE")
    flow: dict[str, Any] = Field(default_factory=dict, sa_type=JSON)


class ScenarioCreateModel(SQLModel):
    name: str
    description: str | None = None
    is_active: bool = False
    cookie_id: UUID | None = None
    system_id: UUID
    flow: ScenarioFlowModel = Field(default_factory=ScenarioFlowModel)


class ScenarioUpdateModel(SQLModel):
    id: UUID
    name: str
    description: str | None = None
    is_active: bool = False
    cookie_id: UUID | None = None
    system_id: UUID
    flow: ScenarioFlowModel = Field(default_factory=ScenarioFlowModel)


class ScenarioResourceModel(ScenarioCreateModel):
    id: UUID
    name: str
    description: str | None = None
    is_active: bool = False
    cookie_id: UUID | None = None
    system_id: UUID
    created_at: datetime
    updated_at: datetime
