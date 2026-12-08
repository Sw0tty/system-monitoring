import uuid
from fastapi import APIRouter, HTTPException

from dependencies import DBManagerDep
from models.system_models import SystemUpdateModel, SystemCreateModel, SystemDBModel, SystemResourceModel



router = APIRouter(
    prefix="/systems",
    tags=["Systems"]
)


@router.get("", response_model=list[SystemResourceModel])
async def get_systems(dbm: DBManagerDep):
    """
        Return resources data.
    """
    return await dbm.systems.get_resources(dbm)



@router.get("/raw_data", response_model=list[SystemDBModel])
async def get_raw_systems(dbm: DBManagerDep):
    """
        Return raw data from database.
    """
    return await dbm.systems.get_all()



@router.get("/{id}", response_model=SystemResourceModel)
async def get_system(id: uuid.UUID, dbm: DBManagerDep):
    system = await dbm.systems.get(id)
    if not system:
        raise HTTPException(status_code=404, detail="Система не найдена")
    return await dbm.systems.get_item_resource(system, dbm)



@router.post("/add", response_model=SystemDBModel, status_code=201)
async def add_system(item: SystemCreateModel, dbm: DBManagerDep):
    return await dbm.systems.create(item)



@router.patch("/update", response_model=SystemDBModel, status_code=201)
async def update_system(item: SystemUpdateModel, dbm: DBManagerDep):
    existing_item = await dbm.systems.get(item.id)
    if not existing_item:
        raise HTTPException(status_code=404, detail="Элемент не найден")
    return await dbm.systems.update(existing_item, item)



@router.delete("/{id}", status_code=200)
async def delete_system(id: uuid.UUID, dbm: DBManagerDep):
    web_system_info = await dbm.systems.get(id)
    if not web_system_info:
        raise HTTPException(status_code=404, detail="Элемент не найден")
    return await dbm.systems.delete(id)



@router.get("/{system_id}/screenshot")
async def get_screenshot(system_id: uuid.UUID):
    # TODO
    pass
