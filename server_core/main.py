import uvicorn
from fastapi import FastAPI
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware

from routers import scenarios_routers
from commands.web_commands import WebCommands
from managers.configs.config_manager import ConfigManager
from managers.workers.browser_worker_manager import BrowserWorkerManager
from managers.workers.scenario_worker_manager import ScenarioWorkerManager
from routers import web_systems_routers, tasks_templates_routers, app_routers



@asynccontextmanager
async def lifespan(app: FastAPI):
    browser_manager = BrowserWorkerManager(False)
    browser = await browser_manager.init_browser()
    config_manager = ConfigManager()
    web_commands = WebCommands()
    scenario_worker = ScenarioWorkerManager(browser, config_manager.scenarios, web_commands)

    app.state.web_commands = web_commands
    app.state.scenario_worker = scenario_worker
    app.state.browser_manager = browser_manager
    app.state.config_manager = config_manager

    yield

    await browser_manager.stop()


app = FastAPI(
    title="CoreAPI",
    description="",
    version="1.0.0",
    lifespan=lifespan
)

# --- Настройка CORS ---
origins = [
    "http://localhost:4200",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(app_routers.router)
app.include_router(scenarios_routers.router)
app.include_router(web_systems_routers.router)
app.include_router(tasks_templates_routers.router)

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=False)
