"""浏览器服务 - 管理登录态和 Playwright"""
import json
from pathlib import Path
from typing import Optional

from loguru import logger
from playwright.async_api import async_playwright, Browser, Page, BrowserContext

from app.core.config import get_settings


class BrowserService:
    """浏览器服务，管理 Playwright 和登录态"""

    def __init__(self):
        self.settings = get_settings()
        self._browser: Optional[Browser] = None
        self._context: Optional[BrowserContext] = None
        self._page: Optional[Page] = None

    async def _ensure_browser(self) -> Browser:
        """确保浏览器实例存在"""
        if self._browser is None:
            playwright = await async_playwright().start()
            self._browser = await playwright.chromium.launch(
                headless=self.settings.playwright_headless,
                args=[
                    "--disable-blink-features=AutomationControlled",
                    "--disable-infobars",
                ],
            )
        return self._browser

    async def _ensure_context(self) -> BrowserContext:
        """确保上下文存在，并加载已保存的 Cookie"""
        browser = await self._ensure_browser()

        if self._context is None:
            self._context = await browser.new_context(
                viewport={"width": 1920, "height": 1080},
                user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            )

            # 加载已保存的 Cookie
            cookie_file = Path(self.settings.cookie_file)
            if cookie_file.exists():
                try:
                    cookies = json.loads(cookie_file.read_text())
                    await self._context.add_cookies(cookies)
                    logger.info("已加载保存的 Cookie")
                except Exception as e:
                    logger.warning(f"加载 Cookie 失败: {e}")

        return self._context

    async def get_page(self) -> Page:
        """获取一个新页面"""
        context = await self._ensure_context()
        self._page = await context.new_page()
        return self._page

    async def get_login_qrcode(self) -> dict:
        """获取登录二维码"""
        page = await self.get_page()

        try:
            await page.goto(f"{self.settings.xhs_base_url}/explore")
            await page.wait_for_load_state("networkidle")

            # 检查是否已登录
            is_logged_in = await self._check_login_on_page(page)
            if is_logged_in:
                return {"logged_in": True, "message": "已登录"}

            # 点击登录按钮
            login_btn = page.locator('text="登录"').first
            if await login_btn.is_visible():
                await login_btn.click()
                await page.wait_for_timeout(1000)

            # 获取二维码图片
            qr_selector = "img[class*='qrcode'], img[src*='qrcode']"
            qr_img = page.locator(qr_selector).first

            if await qr_img.is_visible(timeout=5000):
                qr_url = await qr_img.get_attribute("src")
                return {
                    "logged_in": False,
                    "qrcode_url": qr_url,
                    "message": "请扫描二维码登录",
                }

            return {"logged_in": False, "message": "请手动登录"}

        except Exception as e:
            logger.error(f"获取二维码失败: {e}")
            raise

    async def _check_login_on_page(self, page: Page) -> bool:
        """在页面上检查是否已登录"""
        try:
            # 检查是否有登录按钮
            login_btn = page.locator('text="登录"').first
            if not await login_btn.is_visible(timeout=2000):
                return True

            # 检查是否有用户头像
            avatar = page.locator('img[class*="avatar"], img[class*="user"]').first
            if await avatar.is_visible(timeout=2000):
                return True

            return False
        except Exception:
            return False

    async def check_login(self) -> bool:
        """检查登录状态"""
        page = await self.get_page()

        try:
            await page.goto(f"{self.settings.xhs_base_url}/explore")
            await page.wait_for_load_state("networkidle")

            is_logged_in = await self._check_login_on_page(page)

            if is_logged_in:
                # 保存 Cookie
                await self._save_cookies()

            return is_logged_in

        except Exception as e:
            logger.error(f"检查登录状态失败: {e}")
            return False
        finally:
            await page.close()

    async def _save_cookies(self):
        """保存 Cookie 到文件"""
        if self._context:
            cookies = await self._context.cookies()
            cookie_file = Path(self.settings.cookie_file)
            cookie_file.parent.mkdir(parents=True, exist_ok=True)
            cookie_file.write_text(json.dumps(cookies, ensure_ascii=False, indent=2))
            logger.info("Cookie 已保存")

    async def set_cookie(self, cookie_str: str):
        """手动设置 Cookie"""
        context = await self._ensure_context()

        # 解析 Cookie 字符串
        cookies = []
        for item in cookie_str.split(";"):
            item = item.strip()
            if "=" in item:
                name, value = item.split("=", 1)
                cookies.append({
                    "name": name.strip(),
                    "value": value.strip(),
                    "domain": ".xiaohongshu.com",
                    "path": "/",
                })

        await context.add_cookies(cookies)
        await self._save_cookies()

    async def clear_cookie(self):
        """清除 Cookie"""
        if self._context:
            await self._context.clear_cookies()

        cookie_file = Path(self.settings.cookie_file)
        if cookie_file.exists():
            cookie_file.unlink()

    async def close(self):
        """关闭浏览器"""
        if self._page:
            await self._page.close()
        if self._context:
            await self._context.close()
        if self._browser:
            await self._browser.close()

        self._page = None
        self._context = None
        self._browser = None
