import os
import asyncio
from uuid import UUID
from typing import Any, TYPE_CHECKING
from collections.abc import Callable, Coroutine
from playwright.async_api import Page, Locator, Browser, ViewportSize, BrowserContext

from resources.app_consts import APP_DATA_DIR_PATH
from models.scenario_flow_models import ScenarioFlowModel, FlowNodeModel, FlowEdgeModel


if TYPE_CHECKING:
    from commands.web_commands import WebCommands
    from models.system_models import SystemDBModel
    from models.scenario_models import ScenarioDBModel
    from models.task_models import TaskModel
    from managers.configs.system_scenarios_config_manager import SystemScenariosConfigManager



class ScenarioWorkerManager:
    def __init__(self, browser: Browser, scenarios_manager: SystemScenariosConfigManager, web_commands: WebCommands, log_manager=None):
        self.web_commands = web_commands
        self.browser = browser
        self.scenario_manager = scenarios_manager
        self.log_manager = log_manager
        self._active_tasks: dict[tuple[str, str], asyncio.Task] = {}

    @staticmethod
    def _get_scenario_key(system_id: UUID, scenario_id: UUID):
        return (str(system_id), str(scenario_id))
    
    def check_active_scenario(self, system_id: UUID, scenario_id: UUID):
        key = self._get_scenario_key(system_id, scenario_id)
        if key in self._active_tasks and not self._active_tasks[key].done():
            return True
        return False

    def _on_task_done(self, key: tuple[str, str], t: asyncio.Task, done_callback: Callable[[], Coroutine[Any, Any, None]]):
        self._active_tasks.pop(key, None)
        if t.cancelled():
            print(f"[{key}] Задача отменена.")
        elif exc := t.exception():
            print(f"[{key}] Задача упала с ошибкой: {exc!r}")
        else:
            print(f"[{key}] Задача завершилась штатно.")
        asyncio.create_task(done_callback())

    async def start_scenario(self, system: SystemDBModel, scenario: ScenarioDBModel, done_callback: Callable[[], Coroutine[Any, Any, None]]):
        key = self._get_scenario_key(system.id, scenario.id)

        base_args = {
            "system_uuid": system.id,
            "system_url": system.url
        }
        task = asyncio.create_task(self._run_infinite_loop(key, base_args, scenario))
        self._active_tasks[key] = task
        task.add_done_callback(lambda t: self._on_task_done(key, t, done_callback))

    async def stop_scenario(self, system: SystemDBModel, scenario: ScenarioDBModel):
        key = self._get_scenario_key(system.id, scenario.id)
        task = self._active_tasks.get(key)
        if task and not task.done():
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass

    async def _run_infinite_loop(self, key: tuple[str, str], base_args: dict[str, str], scenario: ScenarioDBModel):
        max_reloads = 50
        context = None
        page = None
        iteration = 0

        use_auth = True
        viewport: ViewportSize = {"width": 1920, "height": 1080}
        system_cookie_path = f"{APP_DATA_DIR_PATH}/{base_args["system_uuid"]}/cookies/{scenario.cookie_id}.json"
        # if os.path.exists(system_cookie_path):
        #     # self.context = await self.browser.new_context(storage_state="auth.json")
        #     context = await self.browser.new_context(viewport=viewport, storage_state=system_cookie_path)
        # else:
        #     # self.context = await self.browser.new_context()
        #     context = await self.browser.new_context(viewport=viewport)
        #     scenario.cookie_id = uuid4()
        #     await self.scenario_manager.put_item(UUID(base_args["system_uuid"]), scenario)
        #     await context.storage_state(path=f"{APP_DATA_DIR_PATH}/{base_args["system_uuid"]}/cookies/{scenario.cookie_id}.json")
        
        if use_auth and scenario.cookie_id and os.path.exists(system_cookie_path):
            context = await self.browser.new_context(viewport=viewport, storage_state=system_cookie_path)
        else:
            context = await self.browser.new_context(viewport=viewport)

        flow_model = ScenarioFlowModel.model_validate(scenario.flow)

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

                    await self._execute_flow(page, context, flow_model, base_args)

                    # for step in scenario.steps:
                    #     for task in step.tasks:
                    #         await self.execute_web_command(page, context, task, base_args)
                    iteration += 1
                    # if not scenario.cookie_id:
                    #     scenario.cookie_id = uuid4()
                    #     await self.scenario_manager.put_item(UUID(base_args["system_uuid"]), scenario)
                    # await context.storage_state(path=f"{APP_DATA_DIR_PATH}/{base_args["system_uuid"]}/cookies/{scenario.cookie_id}.json")
                except asyncio.CancelledError:
                    raise
                except Exception as e:
                    print(f"[{key}] Ошибка: {e}. Пересоздаем вкладку...")
                    if page and not page.is_closed():
                        await page.close()
                    page = None
                    iteration = 0
                    await asyncio.sleep(10)
                # await asyncio.sleep(10) # Пауза между шагами

        except asyncio.CancelledError:
            print(f"[{key}] Сценарий остановлен.")
        finally:
            await context.close()
            self._active_tasks.pop(key, None)

    async def execute_web_command(self, page: Page, context: BrowserContext, task: dict[str, str], base_args: dict[str, str], scope: Page | Locator | None = None):
        function = task.get('function', '-not-passed-function-code-')
        cmd = self.web_commands.get_command(function)
        if not cmd:
            raise ValueError(f"Неизвестная команда: {function}")

        # Собираем аргументы, добавляя _scope (если команда умеет искать внутри элемента цикла)
        args = {**task, **base_args, "_scope": scope or page}
        await cmd.func(page, context, args)

    # TODO
    async def execute_sys_command(self, command_id, args):
        pass

    # -----------------------

    async def _execute_flow(
        self,
        page: Page,
        context: BrowserContext,
        flow: ScenarioFlowModel,
        base_args: dict[str, str],
        max_steps: int = 500,
    ):
        """Индексирует граф и запускает цепочку от стартовой ноды."""
        if not flow.nodes:
            return

        nodes_map = {node.id: node for node in flow.nodes}
        edges_map = {
            edge.source: edge.target for edge in flow.edges
        }

        start_node = next((n for n in flow.nodes if n.type == "start"), None)
        # if not start_node:
        #     targets = {edge.target for edge in flow.edges}
        #     start_node = next((n for n in flow.nodes if n.id not in targets), None)

        if not start_node:
            return

        await self._execute_chain(
            start_node_id=start_node.id,
            page=page,
            context=context,
            scope=page,
            nodes_map=nodes_map,
            edges_map=edges_map,
            base_args=base_args,
            steps_counter=[0],
            max_steps=max_steps,
        )

    async def _execute_chain(
        self,
        start_node_id: str | None,
        page: Page,
        context: BrowserContext,
        scope: Page | Locator,
        nodes_map: dict[str, FlowNodeModel],
        edges_map: dict[str, str],
        base_args: dict[str, str],
        steps_counter: list[int],
        max_steps: int,
    ):
        """Идет по стрелкам от узла к узлу до конца текущей ветки."""
        current_id = start_node_id

        while current_id:
            steps_counter[0] += 1
            if steps_counter[0] > max_steps:
                raise RuntimeError("Превышен лимит шагов (возможно, граф зациклен)")

            node = nodes_map.get(current_id)
            if not node:
                break

            current_id = await self._execute_node(
                node, page, context, scope, nodes_map, edges_map, base_args, steps_counter, max_steps
            )

    async def _execute_node(
        self,
        node: FlowNodeModel,
        page: Page,
        context: BrowserContext,
        scope: Page | Locator,
        nodes_map: dict[str, FlowNodeModel],
        edges_map: dict[str, str],
        base_args: dict[str, str],
        steps_counter: list[int],
        max_steps: int,
    ) -> str:
        """Выполняет конкретную ноду и возвращает имя выходного порта (sourceHandle)."""

        if node.type == "start":
            return edges_map.get('out-start-node', 'default')

        elif node.type == "linear":
            await self.execute_web_command(page, context, node.data, base_args, scope)
            return edges_map.get(f"out-{node.id}", 'default')

        elif node.type == "condition":
            is_passed = await self._check_node_condition(node.data, page, scope)
            return edges_map.get(f"out-true-{node.id}", 'default') if is_passed else edges_map.get(f"out-false-{node.id}", 'default')

        # elif node.type == "loop":
        #     items_selector = node.data.get("items_selector")
        #     body_start_id = edges_map.get((node.id, "loop_body"))

        #     if items_selector and body_start_id:
        #         items = scope.locator(items_selector)
        #         max_iter = node.data.get("max_iterations", 50)
        #         count = min(await items.count(), max_iter)

        #         for i in range(count):
        #             current_item = items.nth(i)
        #             # Прогоняем всю ветку "loop_body" строго внутри текущего элемента!
        #             await self._execute_chain(
        #                 start_node_id=body_start_id,
        #                 page=page,
        #                 context=context,
        #                 scope=current_item,
        #                 nodes_map=nodes_map,
        #                 edges_map=edges_map,
        #                 base_args=base_args,
        #                 steps_counter=steps_counter,
        #                 max_steps=max_steps,
        #             )

        #     return "loop_done"

        return "default"

    async def _check_node_condition(self, data: dict[str, Any], page: Page, scope: Page | Locator) -> bool:
        """
            Checks condition for condition node type.
        """
        condition_function = data.get("function")
        if not condition_function:
            return False

        if condition_function == "exists":
            selector = data.get("selector")
            if not selector:
                return False
            loc = scope.locator(selector)
            return await loc.count() > 0
        elif condition_function == "visible":
            selector = data.get("selector")
            if not selector:
                return False
            loc = scope.locator(selector)
            return await loc.first.is_visible()
        elif condition_function == "text_contains":
            selector = data.get("selector")
            if not selector:
                return False
            loc = scope.locator(selector)
            if await loc.count() == 0:
                return False
            text = await loc.first.inner_text()
            return str(data.get("expected_value", "")) in text
        elif condition_function == "url_contains":
            return str(data.get("expected_value", "")) in page.url
        return False
