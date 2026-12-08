from sqlmodel.ext.asyncio.session import AsyncSession

from managers.database.base_manager import BaseManager
from models.task_models import TaskDBModel, TaskResourceModel



class TaskDBManager(BaseManager[TaskDBModel, TaskResourceModel]):
    def __init__(self, session: AsyncSession):
        super().__init__(TaskDBModel, session)

    async def get_item_resource(self, item: TaskDBModel, dbm) -> TaskResourceModel:
        return TaskResourceModel(
            **item.model_dump()
        )
    