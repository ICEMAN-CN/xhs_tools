"""AI 服务核心 - 多提供商支持"""
import json
from abc import ABC, abstractmethod
from collections.abc import AsyncGenerator
from typing import Optional

import httpx
from openai import AsyncOpenAI

from app.core.config import Settings, get_settings
from app.services.prompts.xhs_styles import StyleType, get_style_prompt
from app.services.prompts.xhs_styles import (
    get_title_optimization_prompt,
    get_tag_recommendation_prompt,
    get_rewrite_prompt,
)


class BaseAIProvider(ABC):
    """AI 提供商抽象基类"""

    def __init__(self, settings: Settings):
        self.settings = settings

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        system_prompt: str,
        stream: bool = True,
    ) -> AsyncGenerator[str, None] | str:
        """生成内容"""
        pass

    @abstractmethod
    async def is_available(self) -> bool:
        """检查提供商是否可用"""
        pass


class OpenAIProvider(BaseAIProvider):
    """OpenAI / 兼容 API 提供商"""

    def __init__(self, settings: Settings):
        super().__init__(settings)
        self.client = AsyncOpenAI(
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url,
        )
        self.model = settings.openai_model

    async def generate(
        self,
        prompt: str,
        system_prompt: str,
        stream: bool = True,
    ) -> AsyncGenerator[str, None] | str:
        """使用 OpenAI API 生成内容"""
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ]

        if stream:
            return self._stream_generate(messages)
        else:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=self.settings.ai_max_tokens,
                temperature=self.settings.ai_temperature,
            )
            return response.choices[0].message.content or ""

    async def _stream_generate(self, messages: list) -> AsyncGenerator[str, None]:
        """流式生成"""
        stream = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=self.settings.ai_max_tokens,
            temperature=self.settings.ai_temperature,
            stream=True,
        )
        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    async def is_available(self) -> bool:
        """检查 OpenAI API 是否可用"""
        return bool(self.settings.openai_api_key)


class ZhipuAIProvider(BaseAIProvider):
    """智谱 AI 提供商 (使用 OpenAI 兼容接口)"""

    def __init__(self, settings: Settings):
        super().__init__(settings)
        self.client = AsyncOpenAI(
            api_key=settings.zhipuai_api_key,
            base_url="https://open.bigmodel.cn/api/paas/v4/",
        )
        self.model = settings.zhipuai_model

    async def generate(
        self,
        prompt: str,
        system_prompt: str,
        stream: bool = True,
    ) -> AsyncGenerator[str, None] | str:
        """使用智谱 AI 生成内容"""
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ]

        if stream:
            return self._stream_generate(messages)
        else:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=self.settings.ai_max_tokens,
                temperature=self.settings.ai_temperature,
            )
            return response.choices[0].message.content or ""

    async def _stream_generate(self, messages: list) -> AsyncGenerator[str, None]:
        """流式生成"""
        stream = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=self.settings.ai_max_tokens,
            temperature=self.settings.ai_temperature,
            stream=True,
        )
        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    async def is_available(self) -> bool:
        """检查智谱 AI 是否可用"""
        return bool(self.settings.zhipuai_api_key)


class OllamaProvider(BaseAIProvider):
    """Ollama 本地模型提供商"""

    def __init__(self, settings: Settings):
        super().__init__(settings)
        self.base_url = settings.ollama_base_url
        self.model = settings.ollama_model

    async def generate(
        self,
        prompt: str,
        system_prompt: str,
        stream: bool = True,
    ) -> AsyncGenerator[str, None] | str:
        """使用 Ollama API 生成内容"""
        url = f"{self.base_url}/api/chat"

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            "stream": stream,
            "options": {
                "num_predict": self.settings.ai_max_tokens,
                "temperature": self.settings.ai_temperature,
            },
        }

        if stream:
            return self._stream_generate(url, payload)
        else:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(url, json=payload)
                response.raise_for_status()
                data = response.json()
                return data.get("message", {}).get("content", "")

    async def _stream_generate(self, url: str, payload: dict) -> AsyncGenerator[str, None]:
        """流式生成"""
        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream("POST", url, json=payload) as response:
                async for line in response.aiter_lines():
                    if line:
                        try:
                            data = json.loads(line)
                            if "message" in data and "content" in data["message"]:
                                yield data["message"]["content"]
                        except json.JSONDecodeError:
                            continue

    async def is_available(self) -> bool:
        """检查 Ollama 是否可用"""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                return response.status_code == 200
        except Exception:
            return False


class AIService:
    """AI 服务统一入口"""

    def __init__(self, settings: Optional[Settings] = None):
        self.settings = settings or get_settings()
        self._provider: Optional[BaseAIProvider] = None

    @property
    def provider(self) -> BaseAIProvider:
        """获取当前配置的 AI 提供商"""
        if self._provider is None:
            self._provider = self._create_provider()
        return self._provider

    def _create_provider(self) -> BaseAIProvider:
        """根据配置创建提供商实例"""
        provider_type = self.settings.ai_provider.lower()

        if provider_type == "zhipuai":
            return ZhipuAIProvider(self.settings)
        elif provider_type == "ollama":
            return OllamaProvider(self.settings)
        else:
            return OpenAIProvider(self.settings)

    async def is_available(self) -> bool:
        """检查 AI 服务是否可用"""
        return await self.provider.is_available()

    def get_status(self) -> dict:
        """获取 AI 服务状态"""
        return {
            "provider": self.settings.ai_provider,
            "model": self._get_model_name(),
            "available": None,  # 需要异步检查
        }

    def _get_model_name(self) -> str:
        """获取当前使用的模型名称"""
        provider_type = self.settings.ai_provider.lower()
        if provider_type == "zhipuai":
            return self.settings.zhipuai_model
        elif provider_type == "ollama":
            return self.settings.ollama_model
        else:
            return self.settings.openai_model

    async def generate_note(
        self,
        topic: str,
        style: StyleType = StyleType.DAILY,
        reference_notes: Optional[list[str]] = None,
        stream: bool = True,
    ) -> AsyncGenerator[str, None] | str:
        """
        生成小红书笔记

        Args:
            topic: 主题或关键词
            style: 内容风格
            reference_notes: 参考笔记内容列表
            stream: 是否流式输出
        """
        system_prompt = get_style_prompt(style)

        user_prompt = f"""请根据以下主题生成一篇小红书笔记：

主题：{topic}

要求：
1. 包含标题、正文、标签三部分
2. 标题单独一行，用【标题】标记
3. 正文内容分段清晰
4. 标签用 # 标记，放在最后

请直接输出内容，不要有其他说明。"""

        if reference_notes:
            refs = "\n\n---\n\n".join(reference_notes[:3])
            user_prompt += f"\n\n参考以下热门笔记的风格：\n\n{refs}"

        return await self.provider.generate(user_prompt, system_prompt, stream)

    async def optimize_title(
        self,
        title: str,
        stream: bool = False,
    ) -> str:
        """
        优化标题

        Args:
            title: 原始标题或主题
            stream: 是否流式输出（标题优化通常不需要流式）
        """
        system_prompt = get_title_optimization_prompt()
        user_prompt = f"请为以下内容生成 5 个优化标题建议：\n\n{title}"

        result = await self.provider.generate(user_prompt, system_prompt, stream=False)
        return result if isinstance(result, str) else ""

    async def recommend_tags(
        self,
        content: str,
        stream: bool = False,
    ) -> str:
        """
        推荐标签

        Args:
            content: 笔记内容或主题
            stream: 是否流式输出
        """
        system_prompt = get_tag_recommendation_prompt()
        user_prompt = f"请根据以下内容推荐热门标签：\n\n{content}"

        result = await self.provider.generate(user_prompt, system_prompt, stream=False)
        return result if isinstance(result, str) else ""

    async def rewrite_content(
        self,
        content: str,
        stream: bool = True,
    ) -> AsyncGenerator[str, None] | str:
        """
        改写内容（伪原创）

        Args:
            content: 原始内容
            stream: 是否流式输出
        """
        system_prompt = get_rewrite_prompt()
        user_prompt = f"请改写以下内容，保持原意但用不同的表达方式：\n\n{content}"

        return await self.provider.generate(user_prompt, system_prompt, stream)
