from sqlmodel.ext.asyncio.session import AsyncSession

from managers.database.base_manager import BaseManager
from models.scenario_models import ScenarioDBModel, ScenarioResourceModel



class ScenarioDBManager(BaseManager[ScenarioDBModel, ScenarioResourceModel]):
    def __init__(self, session: AsyncSession):
        super().__init__(ScenarioDBModel, session)

    async def get_item_resource(self, item: ScenarioDBModel, dbm) -> ScenarioResourceModel:
        return ScenarioResourceModel(
            **item.model_dump()
        )
    