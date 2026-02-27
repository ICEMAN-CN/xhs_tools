"""笔记管理 API"""
from fastapi import APIRouter, Query
from loguru import logger

from app.schemas.common import success, error, PaginatedResponse
from app.schemas.note import NoteDetail
from app.services.note_service import NoteService

router = APIRouter()


@router.get("/list")
async def list_notes(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=50),
    keyword: str = Query(None),
):
    """获取笔记列表"""
    try:
        service = NoteService()
        result = await service.list_notes(
            page=page,
            page_size=page_size,
            keyword=keyword,
        )
        return success(result)
    except Exception as e:
        logger.error(f"获取笔记列表失败: {e}")
        return error(message=str(e))


@router.get("/{note_id}")
async def get_note(note_id: str):
    """获取笔记详情"""
    try:
        service = NoteService()
        note = await service.get_note(note_id)
        if note is None:
            return error(message="笔记不存在")
        return success(note)
    except Exception as e:
        logger.error(f"获取笔记详情失败: {e}")
        return error(message=str(e))


@router.delete("/{note_id}")
async def delete_note(note_id: str):
    """删除笔记"""
    try:
        service = NoteService()
        await service.delete_note(note_id)
        return success(message="删除成功")
    except Exception as e:
        logger.error(f"删除笔记失败: {e}")
        return error(message=str(e))
