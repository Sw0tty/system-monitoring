import os
import asyncio
from uuid import UUID
from pathlib import Path
from datetime import datetime
from typing import Any, TYPE_CHECKING
from collections.abc import Callable, Coroutine
from playwright.async_api import Page, Locator, Browser, ViewportSize, BrowserContext

from resources.app_functions import get_now_datetime
from resources.app_consts import APP_DATA_DIR_PATH, MONTHS_RU
from models.scenario_flow_models import ScenarioFlowModel, FlowNodeModel, FlowEdgeModel


if TYPE_CHECKING:
    from commands.web_commands import WebCommands
    from models.system_models import SystemDBModel
    from models.scenario_models import ScenarioDBModel
    from models.task_models import TaskModel
    from managers.configs.system_scenarios_config_manager import SystemScenariosConfigManager



class ScenarioWorkerManager:
    def __init__(self, browser: Browser, web_commands: WebCommands, log_manager=None):
        self.web_commands = web_commands
        self.browser = browser
        self.log_manager = log_manager
        self._active_scenarios: dict[tuple[str, str], asyncio.Task] = {}

    @staticmethod
    def _get_scenario_key(system_id: UUID, scenario_id: UUID):
        return (str(system_id), str(scenario_id))

    @staticmethod
    def _cookies_path(scenario_id, system_uuid):
        return f"{APP_DATA_DIR_PATH}/{system_uuid}/cookies/{scenario_id}.json"

    @staticmethod
    def _get_error_message(key, message):
        return f"[{get_now_datetime(with_timezone=False)}] [{key}] {message}"

    @staticmethod
    def _resolve_const_values(const_value_code: str) -> Any:
        now = datetime.now()
        const_values = {
            'TODAY_DAY': f"{now.day:02d}",
            'NOW_MONTH_NUMBER': f"{now.month:02d}",
            'NOW_MONTH_WORD': MONTHS_RU[now.month - 1],
            'NOW_YEAR_FULL': str(now.year),
            'NOW_YEAR_SHORT': str(now.year)[-2:],
        }
        return const_values.get(const_value_code)
    
    def check_active_scenario(self, system_id: UUID, scenario_id: UUID):
        key = self._get_scenario_key(system_id, scenario_id)
        if key in self._active_scenarios and not self._active_scenarios[key].done():
            return True
        return False

    def _on_task_done(self, key: tuple[str, str], t: asyncio.Task, done_callback: Callable[[], Coroutine[Any, Any, None]]):
        self._active_scenarios.pop(key, None)
        if t.cancelled():
            print(self._get_error_message(key, "Задача отменена."))
        elif exc := t.exception():
            print(self._get_error_message(key, f"Задача упала с ошибкой: {exc!r}"))
        else:
            print(self._get_error_message(key, "Задача завершилась штатно."))
        asyncio.create_task(done_callback())

    async def start_scenario(self, system: SystemDBModel, scenario: ScenarioDBModel, done_callback: Callable[[], Coroutine[Any, Any, None]]):
        key = self._get_scenario_key(system.id, scenario.id)

        base_args = {
            "system_uuid": system.id,
            "system_url": system.url
        }
        task = asyncio.create_task(self._run_infinite_loop(key, base_args, scenario))
        self._active_scenarios[key] = task
        task.add_done_callback(lambda t: self._on_task_done(key, t, done_callback))

    async def stop_scenario(self, system: SystemDBModel, scenario: ScenarioDBModel):
        key = self._get_scenario_key(system.id, scenario.id)
        task = self._active_scenarios.get(key)
        if task and not task.done():
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
    
    async def _save_cookies(self, context, scenario_id, system_uuid):
        await context.storage_state(path=self._cookies_path(scenario_id, system_uuid))

    async def _run_infinite_loop(self, key: tuple[str, str], base_args: dict[str, str], scenario: ScenarioDBModel):
        max_reloads = 50
        context = None
        page = None
        iteration = 0

        use_auth = True
        viewport: ViewportSize = {"width": 1920, "height": 1080}
        
        if use_auth and os.path.exists(self._cookies_path(scenario.id, base_args["system_uuid"])):
            context = await self.browser.new_context(viewport=viewport, storage_state=self._cookies_path(scenario.id, base_args["system_uuid"]))
        else:
            context = await self.browser.new_context(viewport=viewport)

        flow_model = ScenarioFlowModel.model_validate(scenario.flow)

        try:
            while True:
                try:
                    if page is None or page.is_closed() or iteration >= max_reloads:
                        if page and not page.is_closed():
                            await page.close()
                        page = await context.new_page()
                        await page.goto(base_args["system_url"])
                        iteration = 0
                        
                    if iteration > 0:
                        await page.reload(wait_until="domcontentloaded")

                    await self._execute_flow(page, context, flow_model, base_args)
                    iteration += 1

                    if iteration % 10 == 0:
                        await self._save_cookies(context, scenario.id, base_args["system_uuid"])
                except asyncio.CancelledError:
                    raise
                except Exception as e:
                    print(self._get_error_message(key, f"Ошибка: {e}. Пересоздаем вкладку..."))
                    if page and not page.is_closed():
                        await page.close()
                    page = None
                    iteration = 0
                    await asyncio.sleep(10)
        except asyncio.CancelledError:
            print(self._get_error_message(key, "Сценарий остановлен."))
        finally:
            try:
                await self._save_cookies(context, scenario.id, base_args["system_uuid"])
            except Exception as e:
                print(self._get_error_message(key, f"Не удалось сохранить куки при выходе: {e}"))
            await context.close()
            self._active_scenarios.pop(key, None)

    async def execute_web_command(self, page: Page, context: BrowserContext, command_data: dict[str, Any], base_args: dict[str, str], scope: Page | Locator | None = None):
        function = command_data.get('function', '-not-passed-function-code-')
        cmd = self.web_commands.get_command(function)
        if not cmd:
            raise ValueError(f"Неизвестная команда: {function}")

        args = {**command_data, **base_args, "_scope": scope or page}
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

        nodes_with_consts = [node for node in flow.nodes if node.type == "constants"]
        for node in nodes_with_consts:
            for key, value in node.data.items():
                if (value['type'] == 'literal'):
                    base_args[key] = value['value']
                else:
                    base_args[key] = self._resolve_const_values(value['value'])

        start_node = next((n for n in flow.nodes if n.type == "start"), None)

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

    def _resolve_node_data(self, node_data: dict[str, Any], base_args: dict[str, Any]) -> dict[str, Any]:
        resolved_data: dict[str, Any] = {}
        for key, value in node_data.items():
            if key == 'function':
                resolved_data[key] = value
            elif value['type'] == 'literal':
                resolved_data[key] = value['value']
            elif value['type'] == 'constant':
                resolved_data[key] = base_args[value['key']]
        return resolved_data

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
            await self.execute_web_command(page, context, self._resolve_node_data(node.data, base_args), base_args, scope)
            return edges_map.get(f"out-{node.id}", 'default')

        elif node.type == "condition":
            is_passed = await self._check_node_condition(node.id, self._resolve_node_data(node.data, base_args), page, base_args, scope)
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

    async def _check_node_condition(self, node_id: str, data: dict[str, Any], page: Page, base_args: dict[str, Any], scope: Page | Locator) -> bool:
        """
            Checks condition for condition node type.
        """
        condition_function = data.get("function")
        if not condition_function:
            return False
        
        match condition_function:
            case "exists":
                selector = data.get("selector")
                if not selector:
                    return False
                loc = scope.locator(selector)
                loc_count = await loc.count()
                base_args[node_id] = loc_count
                return loc_count > 0
            case "visible":
                selector = data.get("selector")
                if not selector:
                    return False
                loc = scope.locator(selector)
                return await loc.first.is_visible()
            case "text_contains":
                selector = data.get("selector")
                if not selector:
                    return False
                loc = scope.locator(selector)
                if await loc.count() == 0:
                    return False
                text = await loc.first.inner_text()
                base_args[node_id] = text
                return str(data.get("expected_value", "")) in text
            case "element_with_text_exists":
                text = data.get("text")
                if not text:
                    return False
                loc = page.locator(
                    f':text("{text}")'
                )
                base_args[node_id] = text
                return False if await loc.count() == 0 else True
            case "url_contains":
                return str(data.get("expected_value", "")) in page.url
            case "contains_class":
                selector = data.get("selector")
                if not selector:
                    return False
                loc = scope.locator(selector)
                if await loc.count() == 0:
                    return False
                return await loc.evaluate("(el, cls) => el.classList.contains(cls)", str(data.get("class_name", "")))
            case "element_with_id":
                selector = data.get("selector")
                searched_id = data.get("id_name")
                if not selector or not searched_id:
                    return False
                loc = scope.locator(selector)
                element_id = await loc.get_attribute("id")
                return element_id == searched_id
            case "path_exists":
                path = data.get("path")
                if not path:
                    return False
                base_args[node_id] = path
                return os.path.exists(path)
            case "file_with_today_date_pattern_exists":
                file_path = data.get("path")
                if not file_path:
                    return False
                now = datetime.now()
                formats = (
                    "%d_%m_%Y",
                    "%d.%m.%Y",
                    "%d %m %Y",
                    "%d_%m_%y",
                    "%d.%m.%y",
                    "%d %m %y",
                )
                today_variants = [now.strftime(fmt) for fmt in formats]
                equal_files_paths = [file_path.replace('$TODAY$', pattern) for pattern in today_variants]
                existing_path = next((f_path for f_path in equal_files_paths if Path(f_path).exists()), None)
                base_args[node_id] = existing_path
                return True if existing_path else False
            case _:
                return False
