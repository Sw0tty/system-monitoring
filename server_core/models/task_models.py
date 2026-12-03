from typing import Any
from pydantic import Field
from datetime import datetime, timezone

from models.base_models import BaseListConfigModel



class TaskModel(BaseListConfigModel):
    name: str
    description: str | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    action_code: str
    action_args: dict[str, Any] | None = {}
