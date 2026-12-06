from uuid import UUID
from fastapi import APIRouter, HTTPException

from dependencies import DBManagerDep, WebCommandsDep
from models.task_models import TaskDBModel, TaskCreateModel, TaskUpdateModel



router = APIRouter(
    prefix="/tasks_templates",
    tags=["Tasks templates"]
)


@router.get("", response_model=list[TaskDBModel])
async def get_tasks(dbm: DBManagerDep):
    return await dbm.tasks.get_all()



@router.get("/raw_data", response_model=list[TaskDBModel])
async def get_raw_tasks(dbm: DBManagerDep):
    return await dbm.tasks.get_all()



@router.get("/commands")
async def get_commands(wc: WebCommandsDep):
    return wc.commands_list_for_frontend()



@router.get("/{id}")
async def get_task(id: UUID, dbm: DBManagerDep):
    item = await dbm.tasks.get(id)
    if not item:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return item



@router.post("/add", response_model=TaskDBModel, status_code=201)
async def add_task(item: TaskCreateModel, dbm: DBManagerDep):
    return await dbm.tasks.create(item)



@router.patch("/update", response_model=TaskDBModel, status_code=201)
async def patch_task(item: TaskUpdateModel, dbm: DBManagerDep):
    existing_item = dbm.tasks.get(item.id)
    if not existing_item:
        raise HTTPException(status_code=404, detail="Элемент не найден")
    return await dbm.tasks.update(existing_item, item)



@router.delete("/{id}", status_code=200)
async def delete_task(id: UUID, dbm: DBManagerDep):
    item_info = dbm.tasks.get(id)
    if not item_info:
        raise HTTPException(status_code=404, detail="Элемент не найден")
    return await dbm.tasks.delete(id)
