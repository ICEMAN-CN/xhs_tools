"""认证相关 API"""
from fastapi import APIRouter, HTTPException
from loguru import logger

from app.schemas.common import success, error
from app.services.browser import BrowserService

router = APIRouter()


@router.get("/qrcode")
async def get_qrcode():
    """获取登录二维码"""
    try:
        browser = BrowserService()
        result = await browser.get_login_qrcode()
        return success(result)
    except Exception as e:
        logger.error(f"获取二维码失败: {e}")
        return error(message=str(e))


@router.get("/status")
async def check_login_status():
    """检查登录状态"""
    try:
        browser = BrowserService()
        is_logged_in = await browser.check_login()
        return success({"logged_in": is_logged_in})
    except Exception as e:
        logger.error(f"检查登录状态失败: {e}")
        return error(message=str(e))


@router.post("/cookie")
async def set_cookie(cookie: str):
    """手动设置 Cookie"""
    try:
        browser = BrowserService()
        await browser.set_cookie(cookie)
        return success(message="Cookie 设置成功")
    except Exception as e:
        logger.error(f"设置 Cookie 失败: {e}")
        return error(message=str(e))


@router.delete("/cookie")
async def clear_cookie():
    """清除 Cookie"""
    try:
        browser = BrowserService()
        await browser.clear_cookie()
        return success(message="Cookie 已清除")
    except Exception as e:
        logger.error(f"清除 Cookie 失败: {e}")
        return error(message=str(e))
