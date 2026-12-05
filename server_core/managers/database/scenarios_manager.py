from sqlmodel.ext.asyncio.session import AsyncSession

from managers.database.base_manager import BaseManager
from models.scenario_models import ScenarioDBModel, ScenarioResourceModel



class ScenarioDBManager(BaseManager[ScenarioDBModel]):
    def __init__(self, session: AsyncSession):
        super().__init__(ScenarioDBModel, session)

    # async def get_item_resource(self, system: ScenarioDBModel) -> ScenarioResourceModel:
    #     return ScenarioResourceModel(
    #         **system.model_dump(),
    #         some="Some test data"
    #         # scenarios=(await config_manager.scenarios.get_items(system.id))
    #     )
    
    # async def get_items_resources(self) -> list[ScenarioResourceModel]: # , **kwargs
    #     result: list[ScenarioResourceModel] = []
    #     for system in (await self.get_all()):
    #         result.append(await self.get_item_resource(system))
    #     return result
    