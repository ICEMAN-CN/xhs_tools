"""测试配置和 fixtures"""
import asyncio
from typing import AsyncGenerator, Generator

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from app.main import app
from app.core.database import Base, get_db


# 使用内存数据库进行测试
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """创建事件循环"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="function")
async def test_engine():
    """创建测试数据库引擎"""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
        future=True,
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def db_session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    """创建测试数据库会话"""
    async_session = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
    )

    async with async_session() as session:
        yield session


@pytest_asyncio.fixture(scope="function")
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """创建测试客户端"""

    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest.fixture
def sample_note() -> dict:
    """示例笔记数据"""
    return {
        "note_id": "test123456789012345678901",
        "title": "测试笔记标题",
        "desc": "这是一段测试内容，用于验证笔记保存功能。",
        "type": "normal",
        "user": {
            "userId": "user123456",
            "nickname": "测试用户",
            "avatar": "https://example.com/avatar.jpg",
        },
        "images": [
            {
                "url": "https://example.com/image1.jpg",
                "width": 1080,
                "height": 1440,
            }
        ],
        "interactInfo": {
            "likedCount": 100,
            "collectedCount": 50,
            "commentCount": 20,
            "shareCount": 10,
        },
        "tags": ["测试标签", "示例"],
        "ip_location": "上海",
    }


@pytest.fixture
def sample_notes_batch() -> list[dict]:
    """批量示例笔记数据"""
    notes = []
    for i in range(3):
        notes.append({
            "note_id": f"batch{i:024d}",
            "title": f"批量测试笔记 {i + 1}",
            "desc": f"批量测试内容 {i + 1}",
            "type": "normal",
            "user": {
                "userId": f"user{i}",
                "nickname": f"用户{i}",
            },
            "tags": [f"标签{i}"],
        })
    return notes
