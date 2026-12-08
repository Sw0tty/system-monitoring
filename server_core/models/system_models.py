from uuid import UUID
from sqlmodel import SQLModel, Field
from datetime import datetime, timezone

from models.base_models import BaseListConfigModel, UUIDMixin, CreatedAtMixin, UpdatedAtMixin
from models.scenario_models import ScenarioResourceModel


class SystemModel(BaseListConfigModel):
    name: str
    description: str | None = None
    url: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    is_active_monitoring: bool = False



class SystemDBModel(SQLModel, UUIDMixin, CreatedAtMixin, UpdatedAtMixin, table=True):
    __tablename__ = "systems"  # type: ignore[assignment]

    name: str
    description: str | None = None
    url: str


class SystemCreateModel(SQLModel):
    name: str
    description: str | None = None
    url: str


class SystemUpdateModel(SQLModel):
    id: UUID
    name: str | None = None
    description: str | None = None
    url: str | None = None


class SystemResourceModel(SystemCreateModel):
    id: UUID
    created_at: datetime
    updated_at: datetime
    scenarios: list[ScenarioResourceModel]
