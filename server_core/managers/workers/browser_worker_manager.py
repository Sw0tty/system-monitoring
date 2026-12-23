from playwright.async_api import async_playwright, Browser, Playwright



class BrowserWorkerManager:
    def __init__(self, headless: bool = True):
        self.headless = headless
        self._playwright: Playwright | None = None
        self._browser: Browser | None = None

    @property
    def get_browser(self) -> Browser:
        if not self._browser:
            raise RuntimeError("BrowserWorkerManager не содержит запущенннго экземпляра браузера. Сначала вызовите await init_browser().")
        return self._browser
    
    async def init_browser(self) -> Browser:
        """
            Запускает процесс браузера.
        """
        self._playwright = await async_playwright().start()
        self._browser = await self._playwright.chromium.launch(
            headless=self.headless,
            channel="msedge",
            args=["--disable-dev-shm-usage", "--no-sandbox"]
        )
        return self.get_browser

    async def stop(self):
        """
            Закрывает браузер и драйвер.
        """
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()
