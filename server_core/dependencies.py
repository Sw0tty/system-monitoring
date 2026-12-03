from fastapi import Request

from commands.web_commands import WebCommands
from managers.configs.config_manager import ConfigManager
from managers.workers.browser_worker_manager import BrowserWorkerManager
from managers.workers.scenario_worker_manager import ScenarioWorkerManager



def get_browser_manager(request: Request) -> BrowserWorkerManager:
    return request.app.state.browser_manager

def get_config_manager(request: Request) -> ConfigManager:
    return request.app.state.config_manager

def get_web_commands(request: Request) -> WebCommands:
    return request.app.state.web_commands

def get_scenario_worker(request: Request) -> ScenarioWorkerManager:
    return request.app.state.scenario_worker
