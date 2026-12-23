import uvicorn
from uuid import UUID
from fastapi import FastAPI
from sqlmodel import SQLModel
from contextlib import asynccontextmanager
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from routers import scenarios_routers
from resources.db_engine import db_engine
from commands.web_commands import WebCommands
from managers.database.db_manager import DBManager
from resources.db_engine import async_session_maker
from managers.configs.config_manager import ConfigManager
from resources.app_consts import IS_PROD, PROD_FRONTEND_DIR
from managers.workers.browser_worker_manager import BrowserWorkerManager
from managers.workers.scenario_worker_manager import ScenarioWorkerManager
from routers import web_systems_routers, tasks_templates_routers, app_routers



@asynccontextmanager
async def lifespan(app: FastAPI):
    async with db_engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

    browser_manager = BrowserWorkerManager(False)
    browser = await browser_manager.init_browser()
    config_manager = ConfigManager()
    web_commands = WebCommands()
    scenario_worker = ScenarioWorkerManager(browser, web_commands)
    await start_active_scenarios(scenario_worker)

    app.state.web_commands = web_commands
    app.state.scenario_worker = scenario_worker
    app.state.browser_manager = browser_manager
    app.state.config_manager = config_manager

    yield

    await browser_manager.stop()
    await db_engine.dispose()


def make_deactivate_callback(scenario_id: UUID):
    async def deactivate_scenario() -> None:
        async with async_session_maker() as session:
            dbm = DBManager(session)
            fresh_scenario = await dbm.scenarios.get(scenario_id)
            if fresh_scenario:
                await dbm.scenarios.update(fresh_scenario, {"is_active": False})
    return deactivate_scenario


async def start_active_scenarios(scenario_worker: ScenarioWorkerManager):
    async with async_session_maker() as session:
        dbm = DBManager(session)
        active_scenarios = await dbm.scenarios.get_all_where_equal('is_active', True)
        for scenario in active_scenarios:
            system = await dbm.systems.get(scenario.system_id)
            if system:
                callback = make_deactivate_callback(scenario.id)
                await scenario_worker.start_scenario(system, scenario, callback)


# --- FastAPI engine ---
app = FastAPI(
    title="CoreAPI",
    description="",
    version="1.0.0",
    lifespan=lifespan
)

# --- Настройка CORS ---
origins = [
    "http://localhost:4200",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(app_routers.router, prefix="/api")
app.include_router(scenarios_routers.router, prefix="/api")
app.include_router(web_systems_routers.router, prefix="/api")
app.include_router(tasks_templates_routers.router, prefix="/api")


if IS_PROD and PROD_FRONTEND_DIR and PROD_FRONTEND_DIR.exists():
    app.mount("/assets", StaticFiles(directory=PROD_FRONTEND_DIR / "assets"), name="assets")

    @app.get("/{full_path:path}")
    async def serve_angular(full_path: str):
        file_path = PROD_FRONTEND_DIR / full_path
        if file_path.is_file():
            return FileResponse(file_path)
        return FileResponse(PROD_FRONTEND_DIR / "index.html")
    
if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=False)
