from pydantic import Field
from datetime import datetime, timezone
from models.base_models import BaseListConfigModel



class SystemModel(BaseListConfigModel):
    name: str
    description: str | None = None
    url: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    is_active_monitoring: bool = False
    