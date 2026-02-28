"""笔记管理服务"""
from datetime import datetime
from typing import Optional
from pathlib import Path

from loguru import logger
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.exceptions import NoteNotFoundError, NoteAlreadyExistsError, ValidationError
from app.models.note import Note


class NoteService:
    """笔记管理服务 - 负责本地笔记的 CRUD"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.settings = get_settings()
        # 保留数据目录用于向后兼容
        self.data_dir = Path(self.settings.data_dir) / "notes"
        self.data_dir.mkdir(parents=True, exist_ok=True)

    async def list_notes(
        self,
        page: int = 1,
        page_size: int = 20,
        keyword: Optional[str] = None,
    ) -> dict:
        """获取笔记列表"""
        # 构建查询
        query = select(Note)

        # 关键词过滤
        if keyword:
            search_pattern = f"%{keyword.lower()}%"
            query = query.where(
                or_(
                    func.lower(Note.title).like(search_pattern),
                    func.lower(Note.desc).like(search_pattern),
                )
            )

        # 获取总数
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar() or 0

        # 按时间排序并分页
        query = query.order_by(Note.saved_at.desc())
        query = query.offset((page - 1) * page_size).limit(page_size)

        # 执行查询
        result = await self.db.execute(query)
        notes = result.scalars().all()

        return {
            "items": [note.to_dict() for note in notes],
            "total": total,
            "page": page,
            "page_size": page_size,
            "has_more": (page * page_size) < total,
        }

    async def get_note(self, note_id: str) -> Optional[dict]:
        """获取笔记详情"""
        query = select(Note).where(Note.note_id == note_id)
        result = await self.db.execute(query)
        note = result.scalar_one_or_none()

        if note is None:
            return None

        return note.to_dict()

    async def save_note(self, note: dict) -> bool:
        """保存笔记"""
        # 兼容不同的 note_id 字段名
        note_id = note.get("note_id") or note.get("noteId")
        if not note_id:
            raise ValidationError("缺少 note_id")

        # 检查是否已存在
        existing = await self.get_note(note_id)
        if existing:
            raise NoteAlreadyExistsError(note_id)

        # 解析用户信息
        user_info = note.get("user") or {}

        # 解析互动数据
        interact_info = note.get("interactInfo") or {}

        # 创建笔记记录
        new_note = Note(
            note_id=note_id,
            title=note.get("title", ""),
            desc=note.get("desc"),
            note_type=note.get("type") or note.get("note_type") or "normal",
            user_info=user_info if user_info else None,
            images=note.get("images"),
            video=note.get("video"),
            interact_info=interact_info if interact_info else None,
            tags=note.get("tags"),
            ip_location=note.get("ip_location"),
            at_user_list=note.get("at_user_list"),
            publish_time=self._parse_datetime(note.get("publish_time")),
        )

        self.db.add(new_note)
        await self.db.flush()

        return True

    async def delete_note(self, note_id: str) -> bool:
        """删除笔记"""
        query = select(Note).where(Note.note_id == note_id)
        result = await self.db.execute(query)
        note = result.scalar_one_or_none()

        if note is None:
            raise NoteNotFoundError(note_id)

        await self.db.delete(note)
        return True

    async def batch_save(self, notes: list[dict]) -> int:
        """批量保存笔记"""
        success_count = 0
        for note in notes:
            try:
                await self.save_note(note)
                success_count += 1
            except NoteAlreadyExistsError:
                # 跳过已存在的笔记
                logger.debug(f"笔记已存在，跳过: {note.get('note_id')}")
            except ValidationError as e:
                logger.warning(f"验证失败，跳过: {e.message}")
        return success_count

    async def get_stats(self) -> dict:
        """获取笔记统计"""
        # 总数
        total_query = select(func.count()).select_from(Note)
        total_result = await self.db.execute(total_query)
        total = total_result.scalar() or 0

        # 视频笔记数
        video_query = select(func.count()).select_from(Note).where(
            or_(Note.video.isnot(None), Note.note_type == "video")
        )
        video_result = await self.db.execute(video_query)
        video_count = video_result.scalar() or 0

        # 总点赞数和收藏数
        # 由于 interact_info 是 JSON，需要遍历计算
        notes_query = select(Note.interact_info)
        notes_result = await self.db.execute(notes_query)
        interact_infos = notes_result.scalars().all()

        total_likes = 0
        total_collects = 0
        for info in interact_infos:
            if info:
                total_likes += info.get("likedCount", 0) or 0
                total_collects += info.get("collectedCount", 0) or 0

        return {
            "total": total,
            "video_count": video_count,
            "total_likes": total_likes,
            "total_collects": total_collects,
        }

    def _parse_datetime(self, value: Optional[str]) -> Optional[datetime]:
        """解析日期时间字符串"""
        if not value:
            return None

        # 尝试多种格式
        formats = [
            "%Y-%m-%dT%H:%M:%S",
            "%Y-%m-%dT%H:%M:%S.%f",
            "%Y-%m-%dT%H:%M:%S%z",
            "%Y-%m-%d %H:%M:%S",
        ]

        for fmt in formats:
            try:
                return datetime.strptime(value.replace("Z", "+00:00").split("+")[0], fmt.split("%z")[0].rstrip("+"))
            except (ValueError, AttributeError):
                continue

        return None
