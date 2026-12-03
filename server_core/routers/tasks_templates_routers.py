from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException

from models.task_models import TaskModel
from commands.web_commands import WebCommands
from dependencies import get_config_manager, get_web_commands
from server_core.managers.configs.config_manager import ConfigManager



router = APIRouter(
    prefix="/tasks_templates",
    tags=["Tasks templates"]
)


@router.get("")
async def get_tasks(cm: ConfigManager = Depends(get_config_manager)):
    return cm.tasks.get_items()



@router.get("/commands")
async def get_commands(wc: WebCommands = Depends(get_web_commands)):
    return wc.commands_list_for_frontend()



@router.get("/{task_id}")
async def get_task(task_id: UUID, cm: ConfigManager = Depends(get_config_manager)):
    item = cm.tasks.find_item_by_id(task_id)
    if not item:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return item



@router.post("/add", status_code=201)
async def add_task(item: TaskModel, cm: ConfigManager = Depends(get_config_manager)):
    await cm.tasks.add_item(TaskModel.model_validate(item))



@router.put("/put", status_code=201)
async def put_task(item: TaskModel, cm: ConfigManager = Depends(get_config_manager)):
    existing_item = cm.tasks.find_item_by_id(item.id)
    if not existing_item:
        raise HTTPException(status_code=404, detail="Элемент не найден")
    await cm.tasks.put_item(item)



@router.delete("/delete", status_code=200)
async def delete_task(id: UUID, cm: ConfigManager = Depends(get_config_manager)):
    item_info = cm.tasks.find_item_by_id(id)
    if not item_info:
        raise HTTPException(status_code=404, detail="Элемент не найден")
    await cm.tasks.delete_item(id)
