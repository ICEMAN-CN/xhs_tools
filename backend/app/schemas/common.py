"""通用响应模型"""
from typing import Generic, Optional, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class Response(BaseModel, Generic[T]):
    """通用响应模型"""
    code: int = Field(0, description="状态码，0表示成功")
    message: str = Field("success", description="消息")
    data: Optional[T] = Field(None, description="数据")


class PaginatedResponse(BaseModel, Generic[T]):
    """分页响应模型"""
    items: list[T] = Field(default_factory=list, description="数据列表")
    total: int = Field(0, description="总数")
    page: int = Field(1, description="当前页")
    page_size: int = Field(20, description="每页数量")
    has_more: bool = Field(False, description="是否有更多")


def success(data=None, message: str = "success") -> dict:
    """返回成功响应"""
    return {"code": 0, "message": message, "data": data}


def error(code: int = 1, message: str = "error", data=None) -> dict:
    """返回错误响应"""
    return {"code": code, "message": message, "data": data}
