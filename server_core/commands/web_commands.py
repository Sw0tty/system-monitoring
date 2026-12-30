import asyncio
from pathlib import Path
from playwright.async_api import Page, BrowserContext, Browser

from resources.app_consts import APP_DATA_DIR_PATH
from resources.app_functions import get_now_datetime, is_selector
from commands.abstract_class_commands import AbstractClassCommands, command, require_params



class WebCommands(AbstractClassCommands):
    """
        Class with web commands.
    """
    def __init__(self, log_manager=None):
        super().__init__()
        self.log_manager = log_manager

    @command("make_screenshot", "Сделать скриншот")
    async def make_screenshot(self, page: Page, context: BrowserContext, params: dict) -> bytes:
        screenshot_bytes = await page.screenshot(path=Path(f"{APP_DATA_DIR_PATH}/{params["system_uuid"]}/screenshots/{get_now_datetime('_', '-')}_sreenshot.png"))
        return screenshot_bytes

    @command("click_element", "Кликнуть по элементу")
    @require_params("selector")
    async def click_element(self, page: Page, context: BrowserContext, params: dict):
        try:
            await page.click(params["selector"], delay=int(params.get("delay", 1)) * 1000)
        except Exception:
            raise ValueError(f"Selector '{params["selector"]}' not found on page.")
        
    @command("click_element_with_text", "Кликнуть по элементу с текстом")
    @require_params("text", "exact")
    async def click_element_with_text(self, page: Page, context: BrowserContext, params: dict):
        try:
            await page.get_by_text(params["text"], exact=params["exact"]).locator("visible=true").first.click(delay=int(params.get("delay", 1)) * 1000)
        except Exception:
            raise ValueError(f"Element with text '{params["text"]}' not found on page.")

    @command("click_element_with_title", "Кликнуть по элементу с подписью")
    @require_params("text", "exact")
    async def click_element_with_title(self, page: Page, context: BrowserContext, params: dict):
        try:
            await page.get_by_title(params["text"], exact=params["exact"]).locator("visible=true").first.click(delay=int(params.get("delay", 1)) * 1000)
        except Exception:
            raise ValueError(f"Element with title '{params["text"]}' not found on page.")

    @command("wait", "Пауза (сек)")
    async def wait(self, page: Page, context: BrowserContext, params: dict) -> None:
        seconds = float(int(params.get("delay", 1)))
        await asyncio.sleep(seconds)

    @command("wait_for_element", "Ждать появления элемента (сек)")
    @require_params("selector")
    async def wait_for_element(self, page: Page, context: BrowserContext, params: dict):
        try:
            await page.wait_for_selector(params["selector"], state="visible", timeout=int(params.get("timeout", 5)) * 1000)
        except Exception:
            raise ValueError(f"Selector '{params["selector"]}' not found on page.")

    @command("wait_for_network", "Ждать запросов сети (сек)")
    async def wait_for_network(self, page: Page, context: BrowserContext, params: dict):
        await page.wait_for_load_state("networkidle", timeout=int(params.get("timeout", 30)) * 1000)

    @command("wait_for_url", "Ждать URL (сек)")
    @require_params("url")
    async def wait_for_url(self, page: Page, context: BrowserContext, params: dict):
        await page.wait_for_url(params["url"], timeout=int(params.get("timeout", 30)) * 1000)

    @command("reload_page", "Обновить страницу")
    async def reload_page(self, page: Page, context: BrowserContext, params: dict):
        await page.reload()

    @command("fill_input", "Ввести информацию (input, textarea, contenteditable)")
    @require_params("selector", "value", "press_enter")
    async def fill_input(self, page: Page, context: BrowserContext, params: dict):
        selector = params["selector"]
        value = params["value"]
        target_loc = None

        if is_selector(selector):
            base_loc = page.locator(selector)
            visible_loc = base_loc.locator("visible=true")
            loc = visible_loc.first if await visible_loc.count() > 0 else base_loc.first
            if await loc.count() > 0:
                editable = loc.locator('[contenteditable="true"]')
                target_loc = editable.first if await editable.count() > 0 else loc

        if not target_loc or await target_loc.count() == 0:
            loc = page.get_by_label(selector, exact=True).locator("visible=true")
            if await loc.count() > 0:
                target_loc = loc.first

        if not target_loc or await target_loc.count() == 0:
            label = page.locator("label", has_text=selector).locator("visible=true").first
            if await label.count() > 0:
                target_id = await label.get_attribute("for")
                if target_id:
                    target = page.locator(f'[id="{target_id}"]')
                    editable = target.locator('[contenteditable="true"]')
                    target_loc = editable.first if await editable.count() > 0 else target

        if not target_loc or await target_loc.count() == 0:
            data_label_editable = page.locator(f'[data-label="{selector}"] [contenteditable="true"]').locator("visible=true").first
            if await data_label_editable.count() > 0:
                target_loc = data_label_editable

        if not target_loc or await target_loc.count() == 0:
            raise ValueError(f"Поле для заполнения '{selector}' не найдено на странице")

        await page.wait_for_timeout(100)
        await target_loc.press_sequentially(value, delay=30)
        if params["press_enter"]:
            await page.wait_for_timeout(2000)
            await target_loc.press("Enter")

    @command("fill_input_with_file", "Прикрепить файл")
    @require_params("selector", "path")
    async def fill_input_with_file(self, page: Page, context: BrowserContext, params: dict):
        await page.locator(params["selector"]).set_input_files(params["path"])

    @command("change_combobox_value", "Выбрать в выпадающем списке")
    @require_params("selector", "value")
    async def change_combobox_value(self, page: Page, context: BrowserContext, params: dict):
        selector = params["selector"]
        target_value = str(params["value"])

        if is_selector(selector):
            loc = page.locator(selector).first
        else:
            loc = page.get_by_label(selector, exact=True).first
        await loc.evaluate(
            """(element, val) => {
                let optionToSelect = Array.from(element.options).find(opt => opt.value === val);
                if (!optionToSelect) {
                    optionToSelect = Array.from(element.options).find(
                        opt => opt.text.trim() === val || opt.label.trim() === val
                    );
                }

                const finalValue = optionToSelect ? optionToSelect.value : val;

                const nativeSelectValueSetter = Object.getOwnPropertyDescriptor(
                    window.HTMLSelectElement.prototype,
                    'value'
                ).set;
                nativeSelectValueSetter.call(element, finalValue);

                element.dispatchEvent(new Event('change', { bubbles: true }));
                element.dispatchEvent(new Event('input', { bubbles: true }));
            }""",
            target_value
        )
        
    @command("auth", "Авторизоваться в системе")
    @require_params("is_login_page_selector", "login_selector", "password_selector", "submit_selector", "login", "password")
    async def auth(self, page: Page, context: BrowserContext, params: dict) -> None:
        try:
            await self.wait_for_element(page, context, params={"selector": params["is_login_page_selector"]})
        except Exception:
            return

        login_selector = f'input[{params["login_selector"]}]'
        password_selector = f'input[{params["password_selector"]}]'
        submit_selector = f'button[{params["submit_selector"]}]'

        await self.wait_for_element(page, context, params={"selector": login_selector})
        await self.wait_for_element(page, context, params={"selector": password_selector})
        await self.wait_for_element(page, context, params={"selector": submit_selector})

        await page.fill(login_selector, params["login"])
        await page.fill(password_selector, params["password"])
        await page.click(submit_selector, delay=100)
