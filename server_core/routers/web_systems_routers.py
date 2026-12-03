import os
import uuid
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from dependencies import get_config_manager, get_scenario_worker
from server_core.managers.configs.config_manager import ConfigManager
from managers.workers.scenario_worker_manager import ScenarioWorkerManager
from models.system_models import SystemModel
from models.scenario_models import ScenarioModel


router = APIRouter(
    prefix="/systems",
    tags=["Systems"]
)

@router.get("")
async def get_systems(cm: ConfigManager = Depends(get_config_manager)):
    """
        Return resources data.
    """
    return await cm.systems.get_items_resources(config_manager=cm)



@router.get("/raw_data")
async def get_systems_ids(cm: ConfigManager = Depends(get_config_manager)):
    """
        Return raw data from config file.
    """
    return cm.systems.get_items()



@router.get("/{id}")
async def get_system(id: uuid.UUID, cm: ConfigManager = Depends(get_config_manager)):
    system = cm.systems.find_item_by_id(id)
    if not system:
        raise HTTPException(status_code=404, detail="Система не найдена")
    return await cm.systems.get_item_resource(system, config_manager=cm)



@router.get("/{system_id}/screenshot")
async def get_screenshot(system_id: uuid.UUID):
    # TODO
    pass
    # web_system_manager = find_system(aws, system_id)
    # if web_system_manager is None:
    #     raise HTTPException(status_code=404, detail=f"Активная система с id: {system_id} не найдена")
    # return await web_system_manager.make_screenshot()



@router.post("/add", status_code=201)
async def add_system(item: SystemModel, cm: ConfigManager = Depends(get_config_manager)):
    await cm.systems.add_item(SystemModel.model_validate(item))



@router.post("/{system_id}/add_scenario", status_code=201)
async def add_scenario(system_id: uuid.UUID, item: ScenarioModel, cm: ConfigManager = Depends(get_config_manager)):
    await cm.scenarios.add_item(system_id, ScenarioModel.model_validate(item))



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


class IdData(BaseModel):
    id: uuid.UUID


# @router.post("/start", status_code=201)
# async def start_system_monitoring(
#     data: IdData,
#     aws: list[WebSystemManager] = Depends(get_active_web_systems_list),
#     cm: ConfigManager = Depends(get_config_manager),
#     bm: BrowserWorkerManager = Depends(get_browser_manager)
# ):
#     active_web_system = find_system(aws, data.id)
#     if active_web_system is not None:
#         raise HTTPException(status_code=500, detail="Система активна")
#     system_info = cm.systems.find_item_by_id(data.id)
#     if system_info is None:
#         raise HTTPException(status_code=404, detail="Элемент не найден")
#     web_system = WebSystemManager(system_info.id, bm.get_browser)
#     web_system_started = await web_system.init_in_browser(system_info.url)
#     aws.append(web_system)
#     system_info.is_active_monitoring = True
#     await cm.systems.put_item(system_info)
#     if web_system_started.ok:
#         return
#     print(f"""
#         ⚠️ Не удалось получить ответ от системы: '{system_info.name}' по указанному адресу: {system_info.url}\n
#         Ошибка: {web_system_started.error_message}
#     """)
#     return web_system_started



# @router.post("/stop", status_code=201)
# async def stop_system_monitoring(
#     data: IdData,
#     aws: list[WebSystemManager] = Depends(get_active_web_systems_list),
#     cm: ConfigManager = Depends(get_config_manager)
# ):
#     web_system_manager = find_system(aws, data.id)
#     if web_system_manager is None:
#         raise HTTPException(status_code=500, detail="Система не активна")
#     web_system_info = cm.systems.find_item_by_id(data.id)
#     if not web_system_info:
#         raise HTTPException(status_code=404, detail="Элемент не найден")
#     await web_system_manager.stop()
#     aws.remove(web_system_manager)
#     web_system_info.is_active_monitoring = False
#     await cm.systems.put_item(web_system_info)



# @router.patch("/patch", status_code=201)
# async def patch_system(item: SystemModel, cm: ConfigManager = Depends(get_config_manager)):
#     existing_item = await cm.get_system_info_by_id(item.id)
#     if not existing_item:
#         raise HTTPException(status_code=404, detail="Элемент не найден")
#     await cm.patch_system(item)



@router.put("/put", status_code=201)
async def put_system(item: SystemModel, cm: ConfigManager = Depends(get_config_manager)):
    existing_item = cm.systems.find_item_by_id(item.id)
    if not existing_item:
        raise HTTPException(status_code=404, detail="Элемент не найден")
    await cm.systems.put_item(item)



@router.delete("/delete", status_code=200)
async def delete_system(id: uuid.UUID, cm: ConfigManager = Depends(get_config_manager)):
    web_system_info = cm.systems.find_item_by_id(id)
    if not web_system_info:
        raise HTTPException(status_code=404, detail="Элемент не найден")
    await cm.systems.delete_item(id)



@router.post("/test", status_code=201)
async def test_url_system(data: dict):
    print('------')
    print("Получено:", data)
    # return {"id": data.id}

