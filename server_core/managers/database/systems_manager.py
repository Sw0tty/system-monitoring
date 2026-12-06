import os
import shutil
from uuid import UUID
from sqlmodel.ext.asyncio.session import AsyncSession

from resources.app_consts import APP_DATA_DIR_PATH
from managers.database.base_manager import BaseManager
from models.system_models import SystemDBModel, SystemResourceModel



class SystemDBManager(BaseManager[SystemDBModel]):
    def __init__(self, session: AsyncSession):
        super().__init__(SystemDBModel, session)

    async def create(self, schema_in):
        new_system = await super().create(schema_in)
        system_dir = APP_DATA_DIR_PATH / str(new_system.id)
        if not system_dir.exists():
            os.mkdir(system_dir)
            os.mkdir(system_dir / "screenshots")
            os.mkdir(system_dir / "cookies")
        return new_system

    async def delete(self, item_id: UUID) -> bool:
        response = await super().delete(item_id)
        system_dir = APP_DATA_DIR_PATH / str(item_id)
        if system_dir.exists() and system_dir.is_dir():
            shutil.rmtree(system_dir)
        return response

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
    