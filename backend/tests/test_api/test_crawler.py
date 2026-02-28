"""爬虫 API 测试"""
import pytest
from httpx import AsyncClient
from unittest.mock import AsyncMock, patch


class TestCrawlerAPI:
    """爬虫 API 测试类"""

    @pytest.mark.asyncio
    async def test_crawl_note(self, client: AsyncClient):
        """测试采集笔记 API"""
        mock_note = {
            "note_id": "test123456",
            "title": "测试笔记",
            "desc": "测试内容",
        }

        with patch("app.services.xhs_crawler.XHSCrawler") as MockCrawler:
            instance = MockCrawler.return_value
            instance.get_note_detail = AsyncMock(return_value=mock_note)

            response = await client.post(
                "/api/v1/crawler/note",
                json={"url": "https://www.xiaohongshu.com/explore/test123456"},
            )

            assert response.status_code == 200
            data = response.json()
            assert data["code"] == 0
            assert data["data"]["note_id"] == "test123456"

    @pytest.mark.asyncio
    async def test_search_notes(self, client: AsyncClient):
        """测试搜索笔记 API"""
        mock_result = {
            "items": [
                {"note_id": "search1", "title": "搜索结果1"},
                {"note_id": "search2", "title": "搜索结果2"},
            ],
            "total": 2,
        }

        with patch("app.services.xhs_crawler.XHSCrawler") as MockCrawler:
            instance = MockCrawler.return_value
            instance.search_notes = AsyncMock(return_value=mock_result)

            response = await client.post(
                "/api/v1/crawler/search",
                json={
                    "keyword": "测试关键词",
                    "page": 1,
                    "page_size": 20,
                },
            )

            assert response.status_code == 200
            data = response.json()
            assert data["code"] == 0
            assert data["data"]["total"] == 2

    @pytest.mark.asyncio
    async def test_crawl_user_notes(self, client: AsyncClient):
        """测试采集用户笔记 API"""
        mock_result = {
            "items": [{"note_id": "user_note1"}],
            "total": 1,
        }

        with patch("app.services.xhs_crawler.XHSCrawler") as MockCrawler:
            instance = MockCrawler.return_value
            instance.get_user_notes = AsyncMock(return_value=mock_result)

            response = await client.post(
                "/api/v1/crawler/user",
                json={"user_id": "test_user", "page": 1, "page_size": 20},
            )

            assert response.status_code == 200
            data = response.json()
            assert data["code"] == 0

    @pytest.mark.asyncio
    async def test_crawl_comments(self, client: AsyncClient):
        """测试采集评论 API"""
        mock_result = {
            "comments": [{"comment_id": "c1", "content": "评论内容"}],
            "has_more": False,
        }

        with patch("app.services.xhs_crawler.XHSCrawler") as MockCrawler:
            instance = MockCrawler.return_value
            instance.get_note_comments = AsyncMock(return_value=mock_result)

            response = await client.post(
                "/api/v1/crawler/comments",
                json={"note_id": "test_note", "cursor": ""},
            )

            assert response.status_code == 200
            data = response.json()
            assert data["code"] == 0

    @pytest.mark.asyncio
    async def test_download_resources(self, client: AsyncClient):
        """测试下载资源 API"""
        mock_result = {
            "images": ["image1.jpg", "image2.jpg"],
            "video": None,
        }

        with patch("app.services.xhs_crawler.XHSCrawler") as MockCrawler:
            instance = MockCrawler.return_value
            instance.download_resources = AsyncMock(return_value=mock_result)

            response = await client.get(
                "/api/v1/crawler/download/test123456?download_images=true"
            )

            assert response.status_code == 200
            data = response.json()
            assert data["code"] == 0

    @pytest.mark.asyncio
    async def test_crawler_error_handling(self, client: AsyncClient):
        """测试爬虫错误处理"""
        with patch("app.services.xhs_crawler.XHSCrawler") as MockCrawler:
            instance = MockCrawler.return_value
            instance.get_note_detail = AsyncMock(
                side_effect=Exception("网络错误")
            )

            response = await client.post(
                "/api/v1/crawler/note",
                json={"url": "https://www.xiaohongshu.com/explore/invalid"},
            )

            assert response.status_code == 500
            data = response.json()
            assert data["code"] == 500
