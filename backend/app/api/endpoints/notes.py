"""笔记管理 API"""
from fastapi import APIRouter, Query, Body, Depends
from loguru import logger
from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import NoteNotFoundError, NoteAlreadyExistsError, ValidationError
from app.schemas.common import success, error, PaginatedResponse
from app.schemas.note import NoteDetail
from app.services.note_service import NoteService

router = APIRouter()


def get_note_service(db: AsyncSession = Depends(get_db)) -> NoteService:
    """获取笔记服务实例"""
    return NoteService(db)


@router.post("")
async def save_note(
    note: dict[str, Any] = Body(...),
    service: NoteService = Depends(get_note_service),
):
    """保存笔记数据（从浏览器插件直接接收）"""
    note_id = note.get("note_id") or note.get("noteId")
    if not note_id:
        raise ValidationError("缺少 note_id")

    await service.save_note(note)
    return success(data=note, message="保存成功")


@router.post("/batch")
async def batch_save_notes(
    notes: list[dict[str, Any]] = Body(...),
    service: NoteService = Depends(get_note_service),
):
    """批量保存笔记"""
    if len(notes) > 50:
        raise ValidationError("单次最多保存 50 条笔记")

    success_count = await service.batch_save(notes)
    return success(data={
        "total": len(notes),
        "saved": success_count,
        "failed": len(notes) - success_count
    })


@router.get("/stats")
async def get_notes_stats(
    service: NoteService = Depends(get_note_service),
):
    """获取笔记统计"""
    stats = await service.get_stats()
    return success(data=stats)


@router.get("/list")
async def list_notes(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=50),
    keyword: str = Query(None),
    service: NoteService = Depends(get_note_service),
):
    """获取笔记列表"""
    result = await service.list_notes(
        page=page,
        page_size=page_size,
        keyword=keyword,
    )
    return success(result)


@router.get("/{note_id}")
async def get_note(
    note_id: str,
    service: NoteService = Depends(get_note_service),
):
    """获取笔记详情"""
    note = await service.get_note(note_id)
    if note is None:
        raise NoteNotFoundError(note_id)
    return success(note)


@router.delete("/{note_id}")
async def delete_note(
    note_id: str,
    service: NoteService = Depends(get_note_service),
):
    """删除笔记"""
    await service.delete_note(note_id)
    return success(message="删除成功")
