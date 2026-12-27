from uuid import UUID, uuid4
from typing import Any
from sqlalchemy import JSON
from pydantic import BaseModel, Field
from datetime import datetime, timezone



class FlowNodePositionModel(BaseModel):
    x: float
    y: float


class FlowNodeSizeModel(BaseModel):
    width: int
    height: int


class FlowNodeModel(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    parent_id: str | None = None
    name: str
    type: str # "start", "linear", "condition", "container", "constants", "reference"
    position: FlowNodePositionModel
    size: FlowNodeSizeModel | None = None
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
