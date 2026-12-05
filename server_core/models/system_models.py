from uuid import UUID
from sqlmodel import SQLModel, Field
from datetime import datetime, timezone

from models.base_models import BaseListConfigModel, UUIDMixin



class SystemModel(BaseListConfigModel):
    name: str
    description: str | None = None
    url: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    is_active_monitoring: bool = False



class SystemCreateModel(SQLModel):
    name: str
    description: str | None = None
    url: str


class SystemDBModel(UUIDMixin, SystemCreateModel, table=True):
    __tablename__ = "systems"

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class SystemResourceModel(SystemCreateModel):
    id: UUID
    some: str
    created_at: datetime
    updated_at: datetime
