from sqlmodel.ext.asyncio.session import AsyncSession

from managers.database.base_manager import BaseManager
from models.system_models import SystemDBModel, SystemResourceModel



class SystemDBManager(BaseManager[SystemDBModel]):
    def __init__(self, session: AsyncSession):
        super().__init__(SystemDBModel, session)

    async def get_item_resource(self, system: SystemDBModel) -> SystemResourceModel:
        return SystemResourceModel(
            **system.model_dump(),
            some="Some test data"
            # scenarios=(await config_manager.scenarios.get_items(system.id))
        )
    
    async def get_items_resources(self) -> list[SystemResourceModel]: # , **kwargs
        result: list[SystemResourceModel] = []
        for system in (await self.get_all()):
            result.append(await self.get_item_resource(system))
        return result
    