"""全局异常处理器"""
from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from loguru import logger

from app.core.exceptions import XHSError
from app.schemas.common import error


async def xhs_error_handler(request: Request, exc: XHSError) -> JSONResponse:
    """处理 XHS 自定义异常"""
    logger.warning(f"XHSError: {exc.message} (code: {exc.code})")

    status_code = exc.code if exc.code >= 400 else 400
    return JSONResponse(
        status_code=status_code,
        content=error(code=exc.code, message=exc.message),
    )


async def validation_error_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """处理请求验证错误"""
    errors = exc.errors()
    messages = []
    for err in errors:
        loc = " -> ".join(str(x) for x in err.get("loc", []))
        msg = err.get("msg", "验证失败")
        messages.append(f"{loc}: {msg}")

    message = "; ".join(messages) if messages else "请求参数验证失败"
    logger.warning(f"ValidationError: {message}")

    return JSONResponse(
        status_code=422,
        content=error(code=422, message=message),
    )


async def generic_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """处理未捕获的异常"""
    logger.exception(f"Unhandled exception: {exc}")

    return JSONResponse(
        status_code=500,
        content=error(code=500, message="服务器内部错误"),
    )
