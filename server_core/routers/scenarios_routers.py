from uuid import UUID
from contextlib import asynccontextmanager
from fastapi import APIRouter, HTTPException

from dependencies import get_session, DBManagerDep, DBManager, ScenarioWorkerManagerDep
from models.scenario_models import ScenarioDBModel, ScenarioCreateModel, ScenarioUpdateModel



router = APIRouter(
    prefix="/scenarios",
    tags=["Scenarios"]
)


@router.get("", response_model=list[ScenarioDBModel])
async def get_scenarios(dbm: DBManagerDep):
    return await dbm.scenarios.get_all()



@router.get("/{id}", response_model=ScenarioDBModel)
async def get_scenario(id: UUID, dbm: DBManagerDep):
    item = await dbm.scenarios.get(id)
    if not item:
        raise HTTPException(status_code=404, detail="Сценарий не найдена")
    return item



@router.post("/add", response_model=ScenarioDBModel, status_code=201)
async def add_scenario(item: ScenarioCreateModel, dbm: DBManagerDep):
    system = await dbm.systems.get(item.system_id)
    if not system:
        raise HTTPException(status_code=404, detail=f"Система с id '{item.system_id}' не найдена")
    return await dbm.scenarios.create(item)



@router.patch("/update", status_code=200)
async def patch_scenario(item: ScenarioUpdateModel, dbm: DBManagerDep):
    existing_item = await dbm.scenarios.get(item.id)
    if not existing_item:
        raise HTTPException(status_code=404, detail="Элемент не найден")
    return await dbm.scenarios.update(existing_item, item)



@router.delete("/{id}", status_code=200)
async def delete_scenario(id: UUID, dbm: DBManagerDep):
    item_info = await dbm.scenarios.get(id)
    if not item_info:
        raise HTTPException(status_code=404, detail="Элемент не найден")
    return await dbm.scenarios.delete(id)



@router.post("/{id}/start", status_code=200)
async def start_scenario(id: UUID, swm: ScenarioWorkerManagerDep, dbm: DBManagerDep):
    scenario = await dbm.scenarios.get(id)
    if not scenario:
        raise HTTPException(status_code=404, detail="Сценарий не найден")
    system = await dbm.systems.get(scenario.system_id)
    if not system:
        raise HTTPException(status_code=404, detail="Система не найден")
    if scenario.is_active or swm.check_active_scenario(system.id, scenario.id):
        raise HTTPException(status_code=400, detail="Сценарий уже запущен")
    scenario = await dbm.scenarios.update(scenario, { "is_active": True })
    
    async def deactivate_scenario():
        async with asynccontextmanager(get_session)() as session:
            dbm = DBManager(session)
            fresh_scenario = await dbm.scenarios.get(id)
            if fresh_scenario:
                await dbm.scenarios.update(fresh_scenario, {"is_active": False})

    await swm.start_scenario(system.model_copy(), scenario.model_copy(), deactivate_scenario)



@router.post("/{id}/stop", status_code=200)
async def stop_scenario(id: UUID, swm: ScenarioWorkerManagerDep, dbm: DBManagerDep):
    scenario = await dbm.scenarios.get(id)
    if not scenario:
        raise HTTPException(status_code=404, detail="Сценарий не найден")
    system = await dbm.systems.get(scenario.system_id)
    if not system:
        raise HTTPException(status_code=404, detail="Система не найден")
    if not scenario.is_active or not swm.check_active_scenario(system.id, scenario.id):
        raise HTTPException(status_code=400, detail="Сценарий не запущен")
    scenario = await dbm.scenarios.update(scenario, { "is_active": False })
    await swm.stop_scenario(system, scenario)
