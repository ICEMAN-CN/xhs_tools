"""数据导出服务"""
import json
from datetime import datetime
from pathlib import Path
from typing import Optional

import pandas as pd
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.services.note_service import NoteService
from app.services.xhs_crawler import XHSCrawler


class ExportService:
    """数据导出服务"""

    def __init__(self, db: AsyncSession):
        self.settings = get_settings()
        self.export_dir = Path(self.settings.data_dir) / "exports"
        self.export_dir.mkdir(parents=True, exist_ok=True)
        self.note_service = NoteService(db)

    async def export_notes(
        self,
        note_ids: list[str],
        format: str = "json",
    ) -> dict:
        """导出笔记数据"""
        notes = []
        for note_id in note_ids:
            note = await self.note_service.get_note(note_id)
            if note:
                notes.append(note)

        return await self._export_data(notes, "notes", format)

    async def export_search_results(
        self,
        keyword: str,
        format: str = "json",
        max_count: int = 100,
    ) -> dict:
        """导出搜索结果"""
        crawler = XHSCrawler()

        all_notes = []
        page = 1
        page_size = 20

        while len(all_notes) < max_count:
            try:
                result = await crawler.search_notes(
                    keyword=keyword,
                    page=page,
                    page_size=page_size,
                )

                notes = result.get("items", [])
                if not notes:
                    break

                # 获取每个笔记的详情
                for note in notes[: max_count - len(all_notes)]:
                    try:
                        detail = await crawler.get_note_detail(note["note_id"])
                        all_notes.append(detail)
                        # 保存到本地
                        try:
                            await self.note_service.save_note(detail)
                        except Exception:
                            pass  # 可能已存在
                    except Exception as e:
                        logger.warning(f"获取笔记详情失败 {note['note_id']}: {e}")

                if not result.get("has_more"):
                    break
                page += 1
            except Exception as e:
                logger.error(f"搜索笔记失败: {e}")
                break

        return await self._export_data(all_notes, f"search_{keyword}", format)

    async def _export_data(
        self,
        data: list[dict],
        prefix: str,
        format: str,
    ) -> dict:
        """导出数据到文件"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        if format == "json":
            filename = f"{prefix}_{timestamp}.json"
            file_path = self.export_dir / filename
            file_path.write_text(json.dumps(data, ensure_ascii=False, indent=2))

        elif format == "csv":
            filename = f"{prefix}_{timestamp}.csv"
            file_path = self.export_dir / filename
            df = self._flatten_data(data)
            df.to_csv(file_path, index=False, encoding="utf-8-sig")

        elif format == "excel":
            filename = f"{prefix}_{timestamp}.xlsx"
            file_path = self.export_dir / filename
            df = self._flatten_data(data)
            df.to_excel(file_path, index=False)

        else:
            raise ValueError(f"不支持的导出格式: {format}")

        return {
            "filename": filename,
            "file_path": str(file_path),
            "count": len(data),
            "format": format,
            "download_url": f"/api/v1/export/download/{filename}",
        }

    def _flatten_data(self, data: list[dict]) -> pd.DataFrame:
        """将嵌套数据扁平化为 DataFrame"""
        rows = []
        for item in data:
            row = {
                "note_id": item.get("note_id", ""),
                "title": item.get("title", ""),
                "desc": item.get("desc", ""),
                "note_type": item.get("note_type", "") or item.get("type", ""),
                "user_nickname": item.get("user", {}).get("nickname", ""),
                "user_id": item.get("user", {}).get("user_id", ""),
                "liked_count": item.get("liked_count", 0)
                or item.get("interactInfo", {}).get("likedCount", 0),
                "collected_count": item.get("collected_count", 0)
                or item.get("interactInfo", {}).get("collectedCount", 0),
                "comment_count": item.get("comment_count", 0)
                or item.get("interactInfo", {}).get("commentCount", 0),
                "share_count": item.get("share_count", 0)
                or item.get("interactInfo", {}).get("shareCount", 0),
                "tags": ",".join(item.get("tags", [])),
                "ip_location": item.get("ip_location", ""),
                "image_count": len(item.get("images", [])),
                "has_video": item.get("video") is not None,
                "saved_at": item.get("saved_at", ""),
            }
            rows.append(row)

        return pd.DataFrame(rows)
