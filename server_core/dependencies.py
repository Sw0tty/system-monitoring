from fastapi import Request, Depends
from typing import AsyncGenerator, Annotated
from sqlmodel.ext.asyncio.session import AsyncSession

from commands.web_commands import WebCommands
from managers.database.db_manager import DBManager
from resources.db_engine import async_session_maker
from managers.configs.config_manager import ConfigManager
from managers.workers.browser_worker_manager import BrowserWorkerManager
from managers.workers.scenario_worker_manager import ScenarioWorkerManager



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


async def get_db_manager(session: SessionDep) -> DBManager:
    return DBManager(session)
DBManagerDep = Annotated[DBManager, Depends(get_db_manager)]
