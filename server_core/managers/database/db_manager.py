from functools import cached_property
from sqlmodel.ext.asyncio.session import AsyncSession

from managers.database.tasks_manager import TaskDBManager
from managers.database.systems_manager import SystemDBManager
from managers.database.scenarios_manager import ScenarioDBManager



class DBManager:
    def __init__(self, session: AsyncSession):
        self.session = session

    @cached_property
    def systems(self) -> SystemDBManager:
        return SystemDBManager(self.session)

    @cached_property
    def tasks(self) -> TaskDBManager:
        return TaskDBManager(self.session)

    @cached_property
    def scenarios(self) -> ScenarioDBManager:
        return ScenarioDBManager(self.session)
