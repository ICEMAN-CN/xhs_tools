"""数据导出 API"""
from enum import Enum
from fastapi import APIRouter, Query, Response
from fastapi.responses import StreamingResponse
from loguru import logger
from pathlib import Path

from app.schemas.common import success, error
from app.services.export_service import ExportService

router = APIRouter()


class ExportFormat(str, Enum):
    JSON = "json"
    CSV = "csv"
    EXCEL = "excel"


@router.post("/notes")
async def export_notes(
    note_ids: list[str],
    format: ExportFormat = Query(ExportFormat.JSON),
):
    """导出笔记数据"""
    try:
        service = ExportService()
        result = await service.export_notes(note_ids, format.value)
        return success(result)
    except Exception as e:
        logger.error(f"导出笔记失败: {e}")
        return error(message=str(e))


@router.get("/download/{filename}")
async def download_export_file(filename: str):
    """下载导出的文件"""
    try:
        file_path = Path(f"./data/exports/{filename}")
        if not file_path.exists():
            return error(message="文件不存在")

        return StreamingResponse(
            open(file_path, "rb"),
            media_type="application/octet-stream",
            headers={"Content-Disposition": f"attachment; filename={filename}"},
        )
    except Exception as e:
        logger.error(f"下载文件失败: {e}")
        return error(message=str(e))


@router.post("/search-results")
async def export_search_results(
    keyword: str,
    format: ExportFormat = Query(ExportFormat.JSON),
    max_count: int = Query(100, ge=1, le=500),
):
    """导出搜索结果"""
    try:
        service = ExportService()
        result = await service.export_search_results(keyword, format.value, max_count)
        return success(result)
    except Exception as e:
        logger.error(f"导出搜索结果失败: {e}")
        return error(message=str(e))
