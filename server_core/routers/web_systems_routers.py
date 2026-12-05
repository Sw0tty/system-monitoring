import uuid
from fastapi import APIRouter, Depends, HTTPException

from models.scenario_models import ScenarioModel
from managers.configs.config_manager import ConfigManager
from managers.workers.scenario_worker_manager import ScenarioWorkerManager
from dependencies import get_config_manager, get_scenario_worker, SystemDBManagerDep
from models.system_models import SystemCreateModel, SystemDBModel, SystemResourceModel



router = APIRouter(
    prefix="/systems",
    tags=["Systems"]
)


@router.get("", response_model=list[SystemResourceModel])
async def get_systems(systemDBM: SystemDBManagerDep):
    """
        Return resources data.
    """
    return await systemDBM.get_items_resources()



@router.get("/raw_data", response_model=list[SystemDBModel])
async def get_raw_systems(systemDBM: SystemDBManagerDep):
    """
        Return raw data from database.
    """
    return await systemDBM.get_all()



@router.get("/{id}", response_model=SystemResourceModel)
async def get_system(id: uuid.UUID, systemDBM: SystemDBManagerDep):
    system = await systemDBM.get(id)
    if not system:
        raise HTTPException(status_code=404, detail="Система не найдена")
    return await systemDBM.get_item_resource(system)



@router.post("/add", response_model=SystemDBModel, status_code=201)
async def add_system(item: SystemCreateModel, systemDBM: SystemDBManagerDep):
    return await systemDBM.create(item)


# TODO
# @router.patch("/update", status_code=201)
# async def update_system(item: SystemDBModel, systemDBM: SystemDBManagerDep):
#     existing_item = await systemDBM.get(item.id)
#     if not existing_item:
#         raise HTTPException(status_code=404, detail="Элемент не найден")
#     await systemDBM.update(existing_item, SystemDBModel)



@router.delete("/{id}", status_code=200)
async def delete_system(id: uuid.UUID, systemDBM: SystemDBManagerDep):
    web_system_info = await systemDBM.get(id)
    if not web_system_info:
        raise HTTPException(status_code=404, detail="Элемент не найден")
    await systemDBM.delete(id)



# @router.post("/{system_id}/add_scenario", status_code=201)
# async def add_scenario(system_id: uuid.UUID, item: ScenarioModel, cm: ConfigManager = Depends(get_config_manager)):
#     await cm.scenarios.add_item(system_id, ScenarioModel.model_validate(item))



@router.post("{system_id}/start_scenario/{scenario_id}", status_code=201)
async def start_scenario(system_id: uuid.UUID, scenario_id: uuid.UUID, cm: ConfigManager = Depends(get_config_manager), swm: ScenarioWorkerManager = Depends(get_scenario_worker)):
    scenario = await cm.scenarios.find_item_by_id(system_id, scenario_id)
    if not scenario:
        raise HTTPException(status_code=404, detail="Элемент не найден")
    system = cm.systems.find_item_by_id(system_id)
    if not system:
        raise HTTPException(status_code=404, detail="Элемент не найден")
    await swm.start_scenario(system.id, system.url, scenario)



@router.post("{system_id}/stop_scenario/{scenario_id}", status_code=201)
async def stop_scenario(system_id: uuid.UUID, scenario_id: uuid.UUID, cm: ConfigManager = Depends(get_config_manager), swm: ScenarioWorkerManager = Depends(get_scenario_worker)):
    scenario = await cm.scenarios.find_item_by_id(system_id, scenario_id)
    if not scenario:
        raise HTTPException(status_code=404, detail="Элемент не найден")
    await swm.stop_scenario(system_id, scenario)



# @router.patch("/patch", status_code=201)
# async def patch_system(item: SystemModel, cm: ConfigManager = Depends(get_config_manager)):
#     existing_item = await cm.get_system_info_by_id(item.id)
#     if not existing_item:
#         raise HTTPException(status_code=404, detail="Элемент не найден")
#     await cm.patch_system(item)



@router.get("/{system_id}/screenshot")
async def get_screenshot(system_id: uuid.UUID):
    # TODO
    pass
