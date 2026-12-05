from fastapi import Request, Depends
from typing import AsyncGenerator, Annotated
from sqlmodel.ext.asyncio.session import AsyncSession

from commands.web_commands import WebCommands
from resources.db_engine import async_session_maker
from managers.configs.config_manager import ConfigManager
from managers.workers.browser_worker_manager import BrowserWorkerManager
from managers.workers.scenario_worker_manager import ScenarioWorkerManager
from managers.database.tasks_manager import TaskDBManager
from managers.database.systems_manager import SystemDBManager
from managers.database.scenarios_manager import ScenarioDBManager


def get_browser_manager(request: Request) -> BrowserWorkerManager:
    return request.app.state.browser_manager
BrowserWorkerManagerDep = Annotated[BrowserWorkerManager, Depends(get_browser_manager)]


def get_config_manager(request: Request) -> ConfigManager:
    return request.app.state.config_manager
ConfigManagerDep = Annotated[ConfigManager, Depends(get_config_manager)]


def get_web_commands(request: Request) -> WebCommands:
    return request.app.state.web_commands
WebCommandsDep = Annotated[WebCommands, Depends(get_web_commands)]


def get_scenario_worker(request: Request) -> ScenarioWorkerManager:
    return request.app.state.scenario_worker
ScenarioWorkerManagerDep = Annotated[ScenarioWorkerManager, Depends(get_scenario_worker)]


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        yield session
SessionDep = Annotated[AsyncSession, Depends(get_session)]


async def get_task_db_manager(session: SessionDep) -> TaskDBManager:
    return TaskDBManager(session)
TaskDBManagerDep = Annotated[TaskDBManager, Depends(get_task_db_manager)]


async def get_system_db_manager(session: SessionDep) -> SystemDBManager:
    return SystemDBManager(session)
SystemDBManagerDep = Annotated[SystemDBManager, Depends(get_system_db_manager)]


async def get_scenario_db_manager(session: SessionDep) -> ScenarioDBManager:
    return ScenarioDBManager(session)
ScenarioDBManagerDep = Annotated[ScenarioDBManager, Depends(get_scenario_db_manager)]
