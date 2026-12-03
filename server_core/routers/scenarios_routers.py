from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException

from dependencies import get_config_manager
from models.scenario_models import ScenarioModel
from managers.configs.config_manager import ConfigManager



router = APIRouter(
    prefix="/scenarios",
    tags=["Scenarios"]
)


@router.get("")
async def get_scenarios(system_id: UUID, cm: ConfigManager = Depends(get_config_manager)):
    return cm.scenarios.get_items(system_id)



@router.get("/{id}")
async def get_scenario(id: UUID, system_id: UUID, cm: ConfigManager = Depends(get_config_manager)):
    item = cm.scenarios.find_item_by_id(system_id, id)
    if not item:
        raise HTTPException(status_code=404, detail="Сценарий не найдена")
    return item



@router.post("/add", status_code=201)
async def add_scenario(item: ScenarioModel, system_id: UUID, cm: ConfigManager = Depends(get_config_manager)):
    await cm.scenarios.add_item(system_id, ScenarioModel.model_validate(item))



@router.put("/put", status_code=201)
async def put_scenario(item: ScenarioModel, system_id: UUID, cm: ConfigManager = Depends(get_config_manager)):
    existing_item = cm.scenarios.find_item_by_id(system_id, item.id)
    if not existing_item:
        raise HTTPException(status_code=404, detail="Элемент не найден")
    await cm.scenarios.put_item(system_id, item)



@router.delete("/delete", status_code=200)
async def delete_scenario(id: UUID, system_id: UUID, cm: ConfigManager = Depends(get_config_manager)):
    item_info = cm.scenarios.find_item_by_id(system_id, id)
    if not item_info:
        raise HTTPException(status_code=404, detail="Элемент не найден")
    await cm.scenarios.delete_item(system_id, id)
