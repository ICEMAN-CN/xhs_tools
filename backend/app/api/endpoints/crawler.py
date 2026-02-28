"""爬虫相关 API"""
from fastapi import APIRouter
from loguru import logger

from app.core.exceptions import CrawlerError
from app.schemas.common import success
from app.schemas.note import (
    CrawlNoteRequest,
    CrawlUserRequest,
    CrawlCommentRequest,
    SearchParams,
    NoteListItem,
)
from app.services.xhs_crawler import XHSCrawler

router = APIRouter()


@router.post("/note")
async def crawl_note(request: CrawlNoteRequest):
    """采集笔记详情"""
    try:
        crawler = XHSCrawler()
        note = await crawler.get_note_detail(request.url)
        return success(note)
    except Exception as e:
        logger.error(f"采集笔记失败: {e}")
        raise CrawlerError(f"采集笔记失败: {str(e)}")


@router.post("/search")
async def search_notes(params: SearchParams):
    """搜索笔记"""
    try:
        crawler = XHSCrawler()
        result = await crawler.search_notes(
            keyword=params.keyword,
            page=params.page,
            page_size=params.page_size,
            sort_type=params.sort_type,
        )
        return success(result)
    except Exception as e:
        logger.error(f"搜索笔记失败: {e}")
        raise CrawlerError(f"搜索笔记失败: {str(e)}")


@router.post("/user")
async def crawl_user_notes(request: CrawlUserRequest):
    """采集用户笔记"""
    try:
        crawler = XHSCrawler()
        result = await crawler.get_user_notes(
            user_id=request.user_id,
            page=request.page,
            page_size=request.page_size,
        )
        return success(result)
    except Exception as e:
        logger.error(f"采集用户笔记失败: {e}")
        raise CrawlerError(f"采集用户笔记失败: {str(e)}")


@router.post("/comments")
async def crawl_comments(request: CrawlCommentRequest):
    """采集评论"""
    try:
        crawler = XHSCrawler()
        result = await crawler.get_note_comments(
            note_id=request.note_id,
            cursor=request.cursor,
        )
        return success(result)
    except Exception as e:
        logger.error(f"采集评论失败: {e}")
        raise CrawlerError(f"采集评论失败: {str(e)}")


@router.get("/download/{note_id}")
async def download_resources(note_id: str, download_images: bool = True, download_video: bool = True):
    """下载无水印资源"""
    try:
        crawler = XHSCrawler()
        result = await crawler.download_resources(
            note_id=note_id,
            download_images=download_images,
            download_video=download_video,
        )
        return success(result)
    except Exception as e:
        logger.error(f"下载资源失败: {e}")
        raise CrawlerError(f"下载资源失败: {str(e)}")
