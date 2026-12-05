from uuid import UUID
from fastapi import APIRouter, HTTPException

from dependencies import ScenarioDBManagerDep
from models.scenario_models import ScenarioDBModel, ScenarioCreateModel



router = APIRouter(
    prefix="/scenarios",
    tags=["Scenarios"]
)


@router.get("", response_model=list[ScenarioDBModel])
async def get_scenarios(scenarioDBM: ScenarioDBManagerDep):
    return await scenarioDBM.get_all()



@router.get("/{id}", response_model=ScenarioDBModel)
async def get_scenario(id: UUID, scenarioDBM: ScenarioDBManagerDep):
    item = await scenarioDBM.get(id, id)
    if not item:
        raise HTTPException(status_code=404, detail="Сценарий не найдена")
    return item



@router.post("/add", response_model=ScenarioDBModel, status_code=201)
async def add_scenario(item: ScenarioCreateModel, scenarioDBM: ScenarioDBManagerDep):
    return await scenarioDBM.create(item)



# @router.patch("/update", status_code=201)
# async def put_scenario(item: ScenarioModel, system_id: UUID, cm: ConfigManager = Depends(get_config_manager)):
#     existing_item = cm.scenarios.find_item_by_id(system_id, item.id)
#     if not existing_item:
#         raise HTTPException(status_code=404, detail="Элемент не найден")
#     await cm.scenarios.put_item(system_id, item)



@router.delete("/{id}", status_code=200)
async def delete_scenario(id: UUID, scenarioDBM: ScenarioDBManagerDep):
    item_info = await scenarioDBM.get(id)
    if not item_info:
        raise HTTPException(status_code=404, detail="Элемент не найден")
    await scenarioDBM.delete(id)
