"""笔记管理服务"""
from datetime import datetime
from typing import Optional
from pathlib import Path
import json

from loguru import logger

from app.core.config import get_settings
from app.schemas.note import NoteDetail


class NoteService:
    """笔记管理服务 - 负责本地笔记的 CRUD"""

    def __init__(self):
        self.settings = get_settings()
        self.data_dir = Path(self.settings.data_dir) / "notes"
        self.data_dir.mkdir(parents=True, exist_ok=True)

    def _get_note_file(self, note_id: str) -> Path:
        """获取笔记文件路径"""
        return self.data_dir / f"{note_id}.json"

    async def list_notes(
        self,
        page: int = 1,
        page_size: int = 20,
        keyword: Optional[str] = None,
    ) -> dict:
        """获取笔记列表"""
        notes = []

        for file in self.data_dir.glob("*.json"):
            try:
                data = json.loads(file.read_text())
                # 关键词过滤
                if keyword:
                    if keyword.lower() not in data.get("title", "").lower():
                        if keyword.lower() not in data.get("desc", "").lower():
                            continue
                notes.append(data)
            except Exception as e:
                logger.warning(f"读取笔记文件失败 {file}: {e}")

        # 按时间排序
        notes.sort(key=lambda x: x.get("create_time", ""), reverse=True)

        # 分页
        total = len(notes)
        start = (page - 1) * page_size
        end = start + page_size

        return {
            "items": notes[start:end],
            "total": total,
            "page": page,
            "page_size": page_size,
            "has_more": end < total,
        }

    async def get_note(self, note_id: str) -> Optional[dict]:
        """获取笔记详情"""
        file = self._get_note_file(note_id)
        if not file.exists():
            return None

        try:
            return json.loads(file.read_text())
        except Exception as e:
            logger.error(f"读取笔记失败: {e}")
            return None

    async def save_note(self, note: dict) -> bool:
        """保存笔记"""
        note_id = note.get("note_id")
        if not note_id:
            return False

        file = self._get_note_file(note_id)

        # 添加保存时间
        note["saved_at"] = datetime.now().isoformat()

        try:
            file.write_text(json.dumps(note, ensure_ascii=False, indent=2))
            return True
        except Exception as e:
            logger.error(f"保存笔记失败: {e}")
            return False

    async def delete_note(self, note_id: str) -> bool:
        """删除笔记"""
        file = self._get_note_file(note_id)
        if not file.exists():
            return False

        try:
            file.unlink()
            return True
        except Exception as e:
            logger.error(f"删除笔记失败: {e}")
            return False

    async def batch_save(self, notes: list[dict]) -> int:
        """批量保存笔记"""
        success_count = 0
        for note in notes:
            if await self.save_note(note):
                success_count += 1
        return success_count
