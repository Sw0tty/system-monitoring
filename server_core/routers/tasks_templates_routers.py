from uuid import UUID
from fastapi import APIRouter, HTTPException

from dependencies import TaskDBManagerDep, WebCommandsDep
from models.task_models import TaskDBModel, TaskCreateModel



router = APIRouter(
    prefix="/tasks_templates",
    tags=["Tasks templates"]
)


@router.get("", response_model=list[TaskDBModel])
async def get_tasks(taskDBM: TaskDBManagerDep):
    return await taskDBM.get_all()



@router.get("/raw_data", response_model=list[TaskDBModel])
async def get_raw_tasks(taskDBM: TaskDBManagerDep):
    return await taskDBM.get_all()



@router.get("/commands")
async def get_commands(wc: WebCommandsDep):
    return wc.commands_list_for_frontend()



@router.get("/{id}")
async def get_task(id: UUID, taskDBM: TaskDBManagerDep):
    item = await taskDBM.get(id)
    if not item:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return item



@router.post("/add", response_model=TaskDBModel, status_code=201)
async def add_task(item: TaskCreateModel, taskDBM: TaskDBManagerDep):
    return await taskDBM.create(item)



@router.patch("/update", response_model=TaskDBModel, status_code=201)
async def put_task(item: TaskDBModel, taskDBM: TaskDBManagerDep):
    existing_item = taskDBM.get(item.id)
    if not existing_item:
        raise HTTPException(status_code=404, detail="Элемент не найден")
    await taskDBM.update(item, TaskDBModel)



@router.delete("/{id}", status_code=200)
async def delete_task(id: UUID, taskDBM: TaskDBManagerDep):
    item_info = taskDBM.get(id)
    if not item_info:
        raise HTTPException(status_code=404, detail="Элемент не найден")
    await taskDBM.delete(id)
