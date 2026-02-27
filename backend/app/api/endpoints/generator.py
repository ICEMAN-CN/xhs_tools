"""AI 内容生成 API 端点"""
import logging
import re
from typing import AsyncGenerator

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse

from app.schemas.generator import (
    GenerateRequest,
    GenerateResponse,
    TitleOptimizeRequest,
    TitleOptimizeResponse,
    TagRecommendRequest,
    TagRecommendResponse,
    RewriteRequest,
    RewriteResponse,
    AIStatusResponse,
)
from app.services.ai_service import AIService
from app.services.prompts.xhs_styles import StyleType

router = APIRouter()
logger = logging.getLogger(__name__)

# Constants
MAX_TITLE_LINE_LENGTH = 50  # 第一行少于50字符视为标题
MAX_TAGS = 10  # 最多返回标签数
MAX_TITLES = 5  # 最多返回标题数


def get_ai_service() -> AIService:
    """获取 AI 服务实例"""
    return AIService()


async def create_sse_stream(
    generator: AsyncGenerator[str, None],
) -> AsyncGenerator[str, None]:
    """创建 SSE 流的通用工具函数"""
    try:
        async for chunk in generator:
            yield f"data: {chunk}\n\n"
        yield "data: [DONE]\n\n"
    except Exception as e:
        logger.exception("Stream error occurred")
        # 不暴露具体错误信息给客户端
        yield "data: [ERROR] 服务暂时不可用，请稍后重试\n\n"


def parse_generated_content(raw_content: str) -> GenerateResponse:
    """解析生成的内容，提取标题、正文和标签"""
    lines = raw_content.strip().split("\n")

    title = ""
    content_lines = []
    tags = []

    in_content = False
    in_tags = False

    for line in lines:
        line = line.strip()
        if not line:
            if in_content:
                content_lines.append("")
            continue

        # 提取标题
        if line.startswith("【") and "】" in line and not title:
            title = line.replace("【", "").replace("】", "").strip()
            in_content = True
            continue

        # 提取标签
        if line.startswith("#") or in_tags:
            tag_matches = re.findall(r"#(\S+)", line)
            if tag_matches:
                tags.extend(tag_matches)
                in_tags = True
                continue

        # 正文内容
        if in_content or not title:
            if not title and len(line) < MAX_TITLE_LINE_LENGTH and not content_lines:
                # 第一行可能是标题（没有【】包裹的情况）
                title = line
                in_content = True
            else:
                content_lines.append(line)
                in_content = True

    # 如果没有解析到标题，使用默认值
    if not title:
        title = "笔记分享"

    # 清理正文
    content = "\n\n".join(content_lines).strip()

    # 去重标签
    tags = list(dict.fromkeys(tags))[:MAX_TAGS]

    return GenerateResponse(title=title, content=content, tags=tags)


def parse_titles(raw_content: str) -> list[str]:
    """解析标题列表"""
    lines = [line.strip() for line in raw_content.strip().split("\n") if line.strip()]
    # 移除可能的编号前缀
    titles = []
    for line in lines:
        # 移除数字编号 (如 "1. ", "1、", "1: ")
        cleaned = re.sub(r"^\d+[\.\、\:\s]+", "", line)
        if cleaned:
            titles.append(cleaned)
    return titles[:MAX_TITLES]


def parse_tags(raw_content: str) -> list[str]:
    """解析标签列表"""
    # 提取所有 #标签 格式的内容
    tags = re.findall(r"#(\S+)", raw_content)
    # 也尝试按空格分割
    if not tags:
        tags = [t.strip() for t in raw_content.split() if t.strip()]
    return list(dict.fromkeys(tags))[:MAX_TAGS]


@router.get("/status", response_model=AIStatusResponse)
async def get_ai_status(
    service: AIService = Depends(get_ai_service),
):
    """获取 AI 服务状态"""
    status = service.get_status()
    available = await service.is_available()

    # 检查是否已配置
    provider = service.settings.ai_provider.lower()
    if provider == "zhipuai":
        configured = bool(service.settings.zhipuai_api_key)
    elif provider == "ollama":
        configured = True  # Ollama 本地服务不需要配置
    else:
        configured = bool(service.settings.openai_api_key)

    return AIStatusResponse(
        provider=status["provider"],
        model=status["model"],
        available=available,
        configured=configured,
    )


@router.post("/generate")
async def generate_content(
    request: GenerateRequest,
    service: AIService = Depends(get_ai_service),
):
    """
    生成小红书笔记

    支持流式和非流式输出：
    - 流式：返回 Server-Sent Events
    - 非流式：返回完整 JSON 响应
    """
    # 检查服务是否可用
    if not await service.is_available():
        raise HTTPException(
            status_code=503,
            detail="AI 服务不可用，请检查配置",
        )

    style = StyleType(request.style.value)

    # TODO: 如果有 reference_note_ids，从数据库获取参考笔记内容
    reference_notes = None

    if request.stream:
        # 流式输出
        async def stream_generator() -> AsyncGenerator[str, None]:
            result = await service.generate_note(
                topic=request.topic,
                style=style,
                reference_notes=reference_notes,
                stream=True,
            )
            async for chunk in create_sse_stream(result):
                yield chunk

        return StreamingResponse(
            stream_generator(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
            },
        )
    else:
        # 非流式输出
        try:
            result = await service.generate_note(
                topic=request.topic,
                style=style,
                reference_notes=reference_notes,
                stream=False,
            )
            raw_content = result if isinstance(result, str) else ""
            return parse_generated_content(raw_content)
        except Exception as e:
            logger.exception("Generation failed")
            raise HTTPException(status_code=500, detail="生成失败，请稍后重试")


@router.post("/rewrite")
async def rewrite_content(
    request: RewriteRequest,
    service: AIService = Depends(get_ai_service),
):
    """改写内容（伪原创）"""
    if not await service.is_available():
        raise HTTPException(
            status_code=503,
            detail="AI 服务不可用，请检查配置",
        )

    if request.stream:
        async def stream_generator() -> AsyncGenerator[str, None]:
            result = await service.rewrite_content(
                content=request.content,
                stream=True,
            )
            async for chunk in create_sse_stream(result):
                yield chunk

        return StreamingResponse(
            stream_generator(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
            },
        )
    else:
        try:
            result = await service.rewrite_content(
                content=request.content,
                stream=False,
            )
            content = result if isinstance(result, str) else ""
            return RewriteResponse(content=content)
        except Exception as e:
            logger.exception("Rewrite failed")
            raise HTTPException(status_code=500, detail="改写失败，请稍后重试")


@router.post("/title", response_model=TitleOptimizeResponse)
async def optimize_title(
    request: TitleOptimizeRequest,
    service: AIService = Depends(get_ai_service),
):
    """优化标题"""
    if not await service.is_available():
        raise HTTPException(
            status_code=503,
            detail="AI 服务不可用，请检查配置",
        )

    try:
        result = await service.optimize_title(title=request.title)
        titles = parse_titles(result)
        return TitleOptimizeResponse(titles=titles)
    except Exception as e:
        logger.exception("Title optimization failed")
        raise HTTPException(status_code=500, detail="标题优化失败，请稍后重试")


@router.post("/tags", response_model=TagRecommendResponse)
async def recommend_tags(
    request: TagRecommendRequest,
    service: AIService = Depends(get_ai_service),
):
    """推荐标签"""
    if not await service.is_available():
        raise HTTPException(
            status_code=503,
            detail="AI 服务不可用，请检查配置",
        )

    try:
        result = await service.recommend_tags(content=request.content)
        tags = parse_tags(result)
        return TagRecommendResponse(tags=tags)
    except Exception as e:
        logger.exception("Tag recommendation failed")
        raise HTTPException(status_code=500, detail="标签推荐失败，请稍后重试")
