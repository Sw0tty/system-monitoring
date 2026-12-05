from sqlmodel.ext.asyncio.session import AsyncSession

from managers.database.base_manager import BaseManager
from models.task_models import TaskDBModel, TaskResourceModel



class TaskDBManager(BaseManager[TaskDBModel]):
    def __init__(self, session: AsyncSession):
        super().__init__(TaskDBModel, session)

    # async def get_item_resource(self, system: TaskDBModel) -> TaskResourceModel:
    #     return TaskResourceModel(
    #         **system.model_dump(),
    #         some="Some test data"
    #         # scenarios=(await config_manager.scenarios.get_items(system.id))
    #     )
    
    # async def get_items_resources(self) -> list[TaskResourceModel]: # , **kwargs
    #     result: list[TaskResourceModel] = []
    #     for system in (await self.get_all()):
    #         result.append(await self.get_item_resource(system))
    #     return result
    