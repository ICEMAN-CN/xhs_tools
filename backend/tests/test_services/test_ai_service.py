"""AIService 单元测试"""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from app.services.ai_service import AIService
from app.core.config import get_settings


class TestAIService:
    """AIService 测试类"""

    def test_get_status(self):
        """测试获取服务状态"""
        service = AIService()
        status = service.get_status()

        assert "provider" in status
        assert "model" in status

    @pytest.mark.asyncio
    async def test_is_available_with_openai(self):
        """测试 OpenAI 可用性检查"""
        with patch.object(AIService, '__init__', lambda x: None):
            service = AIService()
            service.settings = get_settings()
            service.settings.ai_provider = "openai"
            service.settings.openai_api_key = "test-key"

            # Mock OpenAI client
            service._client = MagicMock()
            service._client.models = MagicMock()
            service._client.models.list = AsyncMock(return_value=MagicMock())

            result = await service.is_available()
            assert result is True

    @pytest.mark.asyncio
    async def test_is_available_without_api_key(self):
        """测试无 API Key 时不可用"""
        with patch.object(AIService, '__init__', lambda x: None):
            service = AIService()
            service.settings = get_settings()
            service.settings.ai_provider = "openai"
            service.settings.openai_api_key = None

            result = await service.is_available()
            assert result is False

    @pytest.mark.asyncio
    async def test_generate_note_mock(self):
        """测试生成笔记（Mock）"""
        with patch.object(AIService, '__init__', lambda x: None):
            service = AIService()
            service.settings = get_settings()
            service.settings.ai_provider = "openai"
            service.settings.openai_api_key = "test-key"
            service.settings.ai_max_tokens = 2000
            service.settings.ai_temperature = 0.7
            service.settings.openai_model = "gpt-4o-mini"

            # Mock OpenAI client
            mock_response = MagicMock()
            mock_response.choices = [MagicMock()]
            mock_response.choices[0].message.content = "【测试标题】\n\n测试内容\n\n#标签"

            service._client = MagicMock()
            service._client.chat = MagicMock()
            service._client.chat.completions = MagicMock()
            service._client.chat.completions.create = AsyncMock(return_value=mock_response)

            from app.services.prompts.xhs_styles import StyleType
            result = await service.generate_note(
                topic="测试主题",
                style=StyleType.DAILY,
                stream=False,
            )

            assert result is not None
            assert "测试标题" in result

    def test_provider_selection(self):
        """测试 Provider 选择"""
        settings = get_settings()

        # 默认应该是 openai
        assert settings.ai_provider in ["openai", "zhipuai", "ollama"]

    @pytest.mark.asyncio
    async def test_zhipuai_provider(self):
        """测试智谱 AI Provider"""
        with patch.object(AIService, '__init__', lambda x: None):
            service = AIService()
            service.settings = get_settings()
            service.settings.ai_provider = "zhipuai"
            service.settings.zhipuai_api_key = "test-key"
            service.settings.zhipuai_model = "glm-4-flash"

            # Mock zhipuai client
            service._zhipuai_client = MagicMock()

            result = service.get_status()
            assert result["provider"] == "zhipuai"

    @pytest.mark.asyncio
    async def test_ollama_provider(self):
        """测试 Ollama Provider"""
        with patch.object(AIService, '__init__', lambda x: None):
            service = AIService()
            service.settings = get_settings()
            service.settings.ai_provider = "ollama"
            service.settings.ollama_base_url = "http://localhost:11434"
            service.settings.ollama_model = "qwen2.5:7b"

            result = service.get_status()
            assert result["provider"] == "ollama"

    @pytest.mark.asyncio
    async def test_optimize_title_mock(self):
        """测试标题优化（Mock）"""
        with patch.object(AIService, '__init__', lambda x: None):
            service = AIService()
            service.settings = get_settings()
            service.settings.ai_provider = "openai"
            service.settings.openai_api_key = "test-key"
            service.settings.ai_max_tokens = 500
            service.settings.openai_model = "gpt-4o-mini"

            # Mock OpenAI client
            mock_response = MagicMock()
            mock_response.choices = [MagicMock()]
            mock_response.choices[0].message.content = "1. 标题一\n2. 标题二\n3. 标题三"

            service._client = MagicMock()
            service._client.chat = MagicMock()
            service._client.chat.completions = MagicMock()
            service._client.chat.completions.create = AsyncMock(return_value=mock_response)

            result = await service.optimize_title(title="原始标题")

            assert result is not None
            assert "标题" in result

    @pytest.mark.asyncio
    async def test_recommend_tags_mock(self):
        """测试标签推荐（Mock）"""
        with patch.object(AIService, '__init__', lambda x: None):
            service = AIService()
            service.settings = get_settings()
            service.settings.ai_provider = "openai"
            service.settings.openai_api_key = "test-key"
            service.settings.ai_max_tokens = 500
            service.settings.openai_model = "gpt-4o-mini"

            # Mock OpenAI client
            mock_response = MagicMock()
            mock_response.choices = [MagicMock()]
            mock_response.choices[0].message.content = "#标签1 #标签2 #标签3"

            service._client = MagicMock()
            service._client.chat = MagicMock()
            service._client.chat.completions = MagicMock()
            service._client.chat.completions.create = AsyncMock(return_value=mock_response)

            result = await service.recommend_tags(content="测试内容")

            assert result is not None
            assert "标签" in result
