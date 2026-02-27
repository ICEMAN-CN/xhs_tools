"""AI 生成器相关的 Pydantic 模型"""
from typing import Optional

from pydantic import BaseModel, Field

from app.services.prompts.xhs_styles import StyleType

# ContentType 是 StyleType 的别名，保持 API 命名一致性
ContentType = StyleType


class GenerateRequest(BaseModel):
    """生成笔记请求"""
    topic: str = Field(..., description="主题或关键词", min_length=2, max_length=500)
    style: ContentType = Field(ContentType.DAILY, description="内容风格")
    reference_note_ids: Optional[list[str]] = Field(None, description="参考笔记ID列表")
    stream: bool = Field(True, description="是否流式输出")


class GenerateResponse(BaseModel):
    """生成笔记响应"""
    title: str = Field(..., description="生成的标题")
    content: str = Field(..., description="生成的正文")
    tags: list[str] = Field(default_factory=list, description="推荐的标签")


class TitleOptimizeRequest(BaseModel):
    """标题优化请求"""
    title: str = Field(..., description="原始标题或主题", min_length=2, max_length=200)


class TitleOptimizeResponse(BaseModel):
    """标题优化响应"""
    titles: list[str] = Field(..., description="优化后的标题列表")


class TagRecommendRequest(BaseModel):
    """标签推荐请求"""
    content: str = Field(..., description="笔记内容或主题", min_length=2, max_length=2000)


class TagRecommendResponse(BaseModel):
    """标签推荐响应"""
    tags: list[str] = Field(..., description="推荐的标签列表")


class RewriteRequest(BaseModel):
    """内容改写请求"""
    content: str = Field(..., description="原始内容", min_length=10, max_length=5000)
    stream: bool = Field(True, description="是否流式输出")


class RewriteResponse(BaseModel):
    """内容改写响应"""
    content: str = Field(..., description="改写后的内容")


class AIStatusResponse(BaseModel):
    """AI 服务状态响应"""
    provider: str = Field(..., description="当前 AI 提供商")
    model: str = Field(..., description="当前使用的模型")
    available: bool = Field(..., description="服务是否可用")
    configured: bool = Field(..., description="是否已配置 API Key")
