"""NoteService 单元测试"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NoteNotFoundError, NoteAlreadyExistsError, ValidationError
from app.services.note_service import NoteService


class TestNoteService:
    """NoteService 测试类"""

    @pytest.mark.asyncio
    async def test_save_note(self, db_session: AsyncSession, sample_note: dict):
        """测试保存笔记"""
        service = NoteService(db_session)
        result = await service.save_note(sample_note)

        assert result is True

        # 验证可以获取
        saved = await service.get_note(sample_note["note_id"])
        assert saved is not None
        assert saved["note_id"] == sample_note["note_id"]
        assert saved["title"] == sample_note["title"]

    @pytest.mark.asyncio
    async def test_save_note_missing_id(self, db_session: AsyncSession):
        """测试保存笔记时缺少 note_id"""
        service = NoteService(db_session)

        with pytest.raises(ValidationError) as exc_info:
            await service.save_note({"title": "无ID笔记"})

        assert "note_id" in exc_info.value.message

    @pytest.mark.asyncio
    async def test_save_duplicate_note(
        self, db_session: AsyncSession, sample_note: dict
    ):
        """测试保存重复笔记"""
        service = NoteService(db_session)

        # 第一次保存
        await service.save_note(sample_note)

        # 第二次保存应该抛出异常
        with pytest.raises(NoteAlreadyExistsError):
            await service.save_note(sample_note)

    @pytest.mark.asyncio
    async def test_get_note(self, db_session: AsyncSession, sample_note: dict):
        """测试获取笔记"""
        service = NoteService(db_session)
        await service.save_note(sample_note)

        result = await service.get_note(sample_note["note_id"])

        assert result is not None
        assert result["note_id"] == sample_note["note_id"]
        assert result["title"] == sample_note["title"]
        assert result["desc"] == sample_note["desc"]

    @pytest.mark.asyncio
    async def test_get_note_not_found(self, db_session: AsyncSession):
        """测试获取不存在的笔记"""
        service = NoteService(db_session)

        result = await service.get_note("nonexistent123456789012")

        assert result is None

    @pytest.mark.asyncio
    async def test_list_notes(self, db_session: AsyncSession, sample_note: dict):
        """测试获取笔记列表"""
        service = NoteService(db_session)
        await service.save_note(sample_note)

        result = await service.list_notes()

        assert result["total"] >= 1
        assert len(result["items"]) >= 1
        assert result["page"] == 1
        assert result["has_more"] is False

    @pytest.mark.asyncio
    async def test_list_notes_pagination(
        self, db_session: AsyncSession, sample_notes_batch: list[dict]
    ):
        """测试分页获取笔记列表"""
        service = NoteService(db_session)
        for note in sample_notes_batch:
            await service.save_note(note)

        result = await service.list_notes(page=1, page_size=2)

        assert result["total"] == 3
        assert len(result["items"]) == 2
        assert result["has_more"] is True

        # 第二页
        result_page2 = await service.list_notes(page=2, page_size=2)
        assert len(result_page2["items"]) == 1
        assert result_page2["has_more"] is False

    @pytest.mark.asyncio
    async def test_list_notes_keyword_search(
        self, db_session: AsyncSession, sample_note: dict
    ):
        """测试关键词搜索"""
        service = NoteService(db_session)
        await service.save_note(sample_note)

        # 搜索标题中的关键词
        result = await service.list_notes(keyword="测试笔记")
        assert result["total"] >= 1

        # 搜索不存在的关键词
        result_empty = await service.list_notes(keyword="不存在的关键词xyz")
        assert result_empty["total"] == 0

    @pytest.mark.asyncio
    async def test_delete_note(self, db_session: AsyncSession, sample_note: dict):
        """测试删除笔记"""
        service = NoteService(db_session)
        await service.save_note(sample_note)

        result = await service.delete_note(sample_note["note_id"])
        assert result is True

        # 确认已删除
        deleted = await service.get_note(sample_note["note_id"])
        assert deleted is None

    @pytest.mark.asyncio
    async def test_delete_note_not_found(self, db_session: AsyncSession):
        """测试删除不存在的笔记"""
        service = NoteService(db_session)

        with pytest.raises(NoteNotFoundError):
            await service.delete_note("nonexistent123456789012")

    @pytest.mark.asyncio
    async def test_batch_save(
        self, db_session: AsyncSession, sample_notes_batch: list[dict]
    ):
        """测试批量保存"""
        service = NoteService(db_session)

        count = await service.batch_save(sample_notes_batch)

        assert count == 3

        # 验证都已保存
        result = await service.list_notes()
        assert result["total"] >= 3

    @pytest.mark.asyncio
    async def test_batch_save_skip_duplicates(
        self, db_session: AsyncSession, sample_note: dict
    ):
        """测试批量保存跳过重复"""
        service = NoteService(db_session)

        # 先保存一个
        await service.save_note(sample_note)

        # 批量保存包含重复的
        notes = [sample_note] + [
            {"note_id": f"new{i:024d}", "title": f"New {i}"} for i in range(2)
        ]
        count = await service.batch_save(notes)

        # 应该只保存了新的 2 个
        assert count == 2

    @pytest.mark.asyncio
    async def test_get_stats(self, db_session: AsyncSession, sample_note: dict):
        """测试获取统计"""
        service = NoteService(db_session)
        await service.save_note(sample_note)

        stats = await service.get_stats()

        assert stats["total"] >= 1
        assert stats["total_likes"] == sample_note["interactInfo"]["likedCount"]
        assert stats["total_collects"] == sample_note["interactInfo"]["collectedCount"]

    @pytest.mark.asyncio
    async def test_to_dict_conversion(
        self, db_session: AsyncSession, sample_note: dict
    ):
        """测试 to_dict 转换"""
        service = NoteService(db_session)
        await service.save_note(sample_note)

        result = await service.get_note(sample_note["note_id"])

        # 验证字段转换正确
        assert result["note_id"] == sample_note["note_id"]
        assert result["title"] == sample_note["title"]
        assert result["desc"] == sample_note["desc"]
        assert result["type"] == sample_note["type"]
        assert result["user"] == sample_note["user"]
        assert result["tags"] == sample_note["tags"]
