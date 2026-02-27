"""笔记管理 API"""
from fastapi import APIRouter, Query, Body
from loguru import logger
from typing import Any

from app.schemas.common import success, error, PaginatedResponse
from app.schemas.note import NoteDetail
from app.services.note_service import NoteService

router = APIRouter()


@router.post("")
async def save_note(note: dict[str, Any] = Body(...)):
    """保存笔记数据（从浏览器插件直接接收）"""
    try:
        service = NoteService()
        # 检查是否已存在
        note_id = note.get("note_id") or note.get("noteId")
        if not note_id:
            return error(message="缺少 note_id")

        existing = await service.get_note(note_id)
        if existing:
            return error(message="笔记已存在", data={"note_id": note_id})

        success_flag = await service.save_note(note)
        if success_flag:
            return success(data=note, message="保存成功")
        else:
            return error(message="保存失败")
    except Exception as e:
        logger.error(f"保存笔记失败: {e}")
        return error(message=str(e))


@router.post("/batch")
async def batch_save_notes(notes: list[dict[str, Any]] = Body(...)):
    """批量保存笔记"""
    try:
        if len(notes) > 50:
            return error(message="单次最多保存 50 条笔记")

        service = NoteService()
        success_count = await service.batch_save(notes)
        return success(data={
            "total": len(notes),
            "saved": success_count,
            "failed": len(notes) - success_count
        })
    except Exception as e:
        logger.error(f"批量保存笔记失败: {e}")
        return error(message=str(e))


@router.get("/stats")
async def get_notes_stats():
    """获取笔记统计"""
    try:
        service = NoteService()
        # 获取所有笔记
        result = await service.list_notes(page=1, page_size=10000)
        notes = result.get("items", [])

        total = len(notes)
        video_count = sum(1 for n in notes if n.get("video") or n.get("type") == "video")
        total_likes = sum(n.get("interactInfo", {}).get("likedCount", 0) or n.get("liked_count", 0) or 0 for n in notes)
        total_collects = sum(n.get("interactInfo", {}).get("collectedCount", 0) or n.get("collected_count", 0) or 0 for n in notes)

        return success(data={
            "total": total,
            "video_count": video_count,
            "total_likes": total_likes,
            "total_collects": total_collects,
        })
    except Exception as e:
        logger.error(f"获取统计失败: {e}")
        return error(message=str(e))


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
