import os
import asyncio
from uuid import UUID, uuid4
from typing import TYPE_CHECKING
from playwright.async_api import Browser, Page, BrowserContext, ViewportSize
from resources.app_consts import SYSTEMS_CONFIGS_DIR_PATH


if TYPE_CHECKING:
    from commands.web_commands import WebCommands
    from models.scenario_models import ScenarioModel
    from models.scenario_step_models import ScenarioStepModel
    from models.task_models import TaskModel
    from managers.configs.system_scenarios_config_manager import SystemScenariosConfigManager


class ScenarioWorkerManager:
    def __init__(self, browser: Browser, scenarios_manager: SystemScenariosConfigManager, web_commands: WebCommands, log_manager=None):
        # self.system_id = system_id
        # self._context = context
        # self._page = page
        self.web_commands = web_commands
        self.browser = browser
        self.scenario_manager = scenarios_manager
        self.log_manager = log_manager
        self._active_tasks: dict[tuple[str, str], asyncio.Task] = {}

    async def start_scenario(self, system_uuid: UUID, system_url: str, scenario: ScenarioModel):
        key = (str(system_uuid), str(scenario.id))
        if key in self._active_tasks and not self._active_tasks[key].done():
            raise RuntimeError("Сценарий уже запущен")

        scenario.is_active = True
        await self.scenario_manager.put_item(system_uuid, scenario)

        base_args = {
            "system_uuid": system_uuid,
            "system_url": system_url
        }
        task = asyncio.create_task(self._run_infinite_loop(key, base_args, scenario))
        self._active_tasks[key] = task

    async def stop_scenario(self, system_uuid: UUID, scenario: ScenarioModel):
        key = (str(system_uuid), str(scenario.id))
        task = self._active_tasks.get(key)
        scenario.is_active = True
        await self.scenario_manager.put_item(system_uuid, scenario)
        if task and not task.done():
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass

    async def _run_infinite_loop(self, key: tuple[str, str], base_args: dict[str, str], scenario: ScenarioModel):
        max_reloads = 50
        context = None
        page = None
        iteration = 0

        use_auth = True
        viewport: ViewportSize = {"width": 1920, "height": 1080}
        system_cookie_path = f"{SYSTEMS_CONFIGS_DIR_PATH}/{base_args["system_uuid"]}/cookies/{scenario.cookie_id}.json"
        # if os.path.exists(system_cookie_path):
        #     # self.context = await self.browser.new_context(storage_state="auth.json")
        #     context = await self.browser.new_context(viewport=viewport, storage_state=system_cookie_path)
        # else:
        #     # self.context = await self.browser.new_context()
        #     context = await self.browser.new_context(viewport=viewport)
        #     scenario.cookie_id = uuid4()
        #     await self.scenario_manager.put_item(UUID(base_args["system_uuid"]), scenario)
        #     await context.storage_state(path=f"{SYSTEMS_CONFIGS_DIR_PATH}/{base_args["system_uuid"]}/cookies/{scenario.cookie_id}.json")
        
        if use_auth and scenario.cookie_id and os.path.exists(system_cookie_path):
            context = await self.browser.new_context(viewport=viewport, storage_state=system_cookie_path)
        else:
            context = await self.browser.new_context(viewport=viewport)

        try:
            while True:
                if page is None or page.is_closed() or iteration >= max_reloads:
                    if page and not page.is_closed():
                        await page.close()
                    page = await context.new_page()
                    await page.goto(base_args["system_url"])
                    iteration = 0
                try:
                    if iteration > 0:
                        await page.reload(wait_until="domcontentloaded")
                    for step in scenario.steps:
                        for task in step.tasks:
                            await self.execute_web_command(page, context, task, base_args)
                    iteration += 1
                    if not scenario.cookie_id:
                        scenario.cookie_id = uuid4()
                        await self.scenario_manager.put_item(UUID(base_args["system_uuid"]), scenario)
                    await context.storage_state(path=f"{SYSTEMS_CONFIGS_DIR_PATH}/{base_args["system_uuid"]}/cookies/{scenario.cookie_id}.json")
                except asyncio.CancelledError:
                    raise
                except Exception as e:
                    print(f"[{key}] Ошибка: {e}. Пересоздаем вкладку...")
                    if page and not page.is_closed():
                        await page.close()
                    page = None
                    iteration = 0
                    await asyncio.sleep(10)

                # await asyncio.sleep(10)

        except asyncio.CancelledError:
            print(f"[{key}] Сценарий остановлен.")
        finally:
            await context.close()
            self._active_tasks.pop(key, None)

    async def execute_web_command(self, page, context, task: TaskModel, base_args: dict[str, str]):
        cmd = self.web_commands.get_command(task.action_code)
        args = base_args
        if task.action_args:
            args = {**task.action_args, **base_args}
        if not cmd:
            raise ValueError(f"Неизвестная команда: {task.action_code}")
        await cmd.func(page, context, args)

    # TODO
    async def execute_sys_command(self, command_id, args):
        pass
