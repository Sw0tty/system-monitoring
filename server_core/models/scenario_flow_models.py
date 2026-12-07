from uuid import UUID, uuid4
from typing import Any
from sqlalchemy import JSON
from pydantic import BaseModel, Field
from datetime import datetime, timezone



class FlowNodePositionModel(BaseModel):
    x: float
    y: float


class FlowNodeModel(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    name: str
    type: str # "start", "linear", "condition", "loop"
    position: FlowNodePositionModel
    data: dict[str, Any] = {}


class FlowEdgeModel(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    source: str
    target: str
    sourceHandle: str = "default"  # Имя выхода: "default", "true", "false", "loop_body", "loop_done"
    targetHandle: str | None = None  # Опционально: имя входа на целевом блоке

class ScenarioFlowModel(BaseModel):
    nodes: list[FlowNodeModel] = []
    edges: list[FlowEdgeModel] = []
