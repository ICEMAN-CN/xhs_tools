"""应用配置"""
from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置"""

    # 基础配置
    app_name: str = "XHS Tools"
    app_version: str = "0.1.0"
    debug: bool = False

    # API 配置
    api_prefix: str = "/api/v1"
    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "chrome-extension://*",  # 允许 Chrome 插件访问
    ]

    # 数据库配置
    database_url: str = "sqlite+aiosqlite:///./xhs_tools.db"

    # 小红书配置
    xhs_base_url: str = "https://www.xiaohongshu.com"
    xhs_web_cookie: Optional[str] = None

    # Playwright 配置
    playwright_headless: bool = True
    playwright_timeout: int = 30000  # 毫秒

    # AI 配置
    openai_api_key: Optional[str] = None
    openai_base_url: Optional[str] = None
    openai_model: str = "gpt-4o-mini"

    # AI Provider Configuration
    ai_provider: str = "openai"  # openai, zhipuai, ollama

    # ZhipuAI
    zhipuai_api_key: Optional[str] = None
    zhipuai_model: str = "glm-4-flash"

    # Ollama
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:7b"

    # Generation Settings
    ai_max_tokens: int = 2000
    ai_temperature: float = 0.7

    # 代理配置
    proxy_url: Optional[str] = None

    # 数据存储
    data_dir: str = "./data"
    cookie_file: str = "./data/cookies.json"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    """获取配置单例"""
    return Settings()
