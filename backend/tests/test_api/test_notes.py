"""笔记 API 测试"""
import pytest
from httpx import AsyncClient

from app.models.note import Note


class TestNotesAPI:
    """笔记 API 测试类"""

    @pytest.mark.asyncio
    async def test_save_note(self, client: AsyncClient, sample_note: dict):
        """测试保存笔记"""
        response = await client.post("/api/v1/notes", json=sample_note)

        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 0
        assert data["message"] == "保存成功"
        assert data["data"]["note_id"] == sample_note["note_id"]

    @pytest.mark.asyncio
    async def test_save_note_missing_id(self, client: AsyncClient):
        """测试保存笔记时缺少 note_id"""
        response = await client.post(
            "/api/v1/notes",
            json={"title": "无ID笔记", "desc": "测试"},
        )

        assert response.status_code == 400
        data = response.json()
        assert data["code"] == 400
        assert "note_id" in data["message"]

    @pytest.mark.asyncio
    async def test_save_duplicate_note(
        self, client: AsyncClient, sample_note: dict
    ):
        """测试保存重复笔记"""
        # 第一次保存
        await client.post("/api/v1/notes", json=sample_note)

        # 第二次保存应该失败
        response = await client.post("/api/v1/notes", json=sample_note)

        assert response.status_code == 409
        data = response.json()
        assert data["code"] == 409
        assert "已存在" in data["message"]

    @pytest.mark.asyncio
    async def test_batch_save_notes(
        self, client: AsyncClient, sample_notes_batch: list[dict]
    ):
        """测试批量保存笔记"""
        response = await client.post(
            "/api/v1/notes/batch",
            json=sample_notes_batch,
        )

        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 0
        assert data["data"]["total"] == 3
        assert data["data"]["saved"] == 3
        assert data["data"]["failed"] == 0

    @pytest.mark.asyncio
    async def test_batch_save_too_many(self, client: AsyncClient):
        """测试批量保存超过限制"""
        notes = [{"note_id": f"note{i:024d}", "title": f"Note {i}"} for i in range(51)]
        response = await client.post("/api/v1/notes/batch", json=notes)

        assert response.status_code == 400
        data = response.json()
        assert "50" in data["message"]

    @pytest.mark.asyncio
    async def test_list_notes(self, client: AsyncClient, sample_note: dict):
        """测试获取笔记列表"""
        # 先保存一个笔记
        await client.post("/api/v1/notes", json=sample_note)

        response = await client.get("/api/v1/notes/list")

        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 0
        assert data["data"]["total"] >= 1
        assert len(data["data"]["items"]) >= 1

    @pytest.mark.asyncio
    async def test_list_notes_with_keyword(
        self, client: AsyncClient, sample_note: dict
    ):
        """测试关键词搜索笔记"""
        await client.post("/api/v1/notes", json=sample_note)

        response = await client.get("/api/v1/notes/list?keyword=测试")

        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 0

    @pytest.mark.asyncio
    async def test_get_note(self, client: AsyncClient, sample_note: dict):
        """测试获取笔记详情"""
        await client.post("/api/v1/notes", json=sample_note)

        response = await client.get(f"/api/v1/notes/{sample_note['note_id']}")

        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 0
        assert data["data"]["note_id"] == sample_note["note_id"]
        assert data["data"]["title"] == sample_note["title"]

    @pytest.mark.asyncio
    async def test_get_note_not_found(self, client: AsyncClient):
        """测试获取不存在的笔记"""
        response = await client.get("/api/v1/notes/nonexistent123456789012")

        assert response.status_code == 404
        data = response.json()
        assert data["code"] == 404
        assert "不存在" in data["message"]

    @pytest.mark.asyncio
    async def test_delete_note(self, client: AsyncClient, sample_note: dict):
        """测试删除笔记"""
        await client.post("/api/v1/notes", json=sample_note)

        response = await client.delete(f"/api/v1/notes/{sample_note['note_id']}")

        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 0
        assert "删除成功" in data["message"]

        # 确认已删除
        get_response = await client.get(f"/api/v1/notes/{sample_note['note_id']}")
        assert get_response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_note_not_found(self, client: AsyncClient):
        """测试删除不存在的笔记"""
        response = await client.delete("/api/v1/notes/nonexistent123456789012")

        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_get_notes_stats(self, client: AsyncClient, sample_note: dict):
        """测试获取笔记统计"""
        await client.post("/api/v1/notes", json=sample_note)

        response = await client.get("/api/v1/notes/stats")

        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 0
        assert "total" in data["data"]
        assert "video_count" in data["data"]
        assert "total_likes" in data["data"]
        assert "total_collects" in data["data"]
