"""数据分析 API"""
from datetime import date
from typing import Optional

from fastapi import APIRouter, Query
from loguru import logger

from app.schemas.common import success, error
from app.services.analytics_service import AnalyticsService

router = APIRouter()


@router.get("/dashboard")
async def get_dashboard(
    start_date: Optional[date] = Query(None, description="开始日期 (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="结束日期 (YYYY-MM-DD)"),
):
    """获取仪表盘统计数据"""
    try:
        service = AnalyticsService()
        stats = await service.get_dashboard_stats(start_date, end_date)
        return success(stats.model_dump())
    except Exception as e:
        logger.error(f"获取仪表盘数据失败: {e}")
        return error(message=str(e))


@router.get("/engagement")
async def get_engagement_trends(
    start_date: Optional[date] = Query(None, description="开始日期 (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="结束日期 (YYYY-MM-DD)"),
):
    """获取互动趋势数据"""
    try:
        service = AnalyticsService()
        trends = await service.get_engagement_trends(start_date, end_date)
        return success([t.model_dump() for t in trends])
    except Exception as e:
        logger.error(f"获取互动趋势失败: {e}")
        return error(message=str(e))


@router.get("/tags")
async def get_tag_analysis(
    start_date: Optional[date] = Query(None, description="开始日期 (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="结束日期 (YYYY-MM-DD)"),
    limit: int = Query(20, ge=1, le=100, description="返回数量限制"),
):
    """获取标签分析数据"""
    try:
        service = AnalyticsService()
        tags = await service.get_tag_analysis(start_date, end_date, limit)
        return success([t.model_dump() for t in tags])
    except Exception as e:
        logger.error(f"获取标签分析失败: {e}")
        return error(message=str(e))


@router.get("/content-types")
async def get_content_type_stats(
    start_date: Optional[date] = Query(None, description="开始日期 (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="结束日期 (YYYY-MM-DD)"),
):
    """获取内容类型分布"""
    try:
        service = AnalyticsService()
        stats = await service.get_content_type_stats(start_date, end_date)
        return success([s.model_dump() for s in stats])
    except Exception as e:
        logger.error(f"获取内容类型分布失败: {e}")
        return error(message=str(e))


@router.get("/time-distribution")
async def get_time_distribution(
    start_date: Optional[date] = Query(None, description="开始日期 (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="结束日期 (YYYY-MM-DD)"),
):
    """获取时间分布数据"""
    try:
        service = AnalyticsService()
        stats = await service.get_time_distribution(start_date, end_date)
        return success(stats.model_dump())
    except Exception as e:
        logger.error(f"获取时间分布失败: {e}")
        return error(message=str(e))


@router.get("/creators")
async def get_creator_analysis(
    start_date: Optional[date] = Query(None, description="开始日期 (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="结束日期 (YYYY-MM-DD)"),
    limit: int = Query(10, ge=1, le=50, description="返回数量限制"),
):
    """获取创作者排行"""
    try:
        service = AnalyticsService()
        creators = await service.get_creator_analysis(start_date, end_date, limit)
        return success([c.model_dump() for c in creators])
    except Exception as e:
        logger.error(f"获取创作者排行失败: {e}")
        return error(message=str(e))


@router.get("/content-length")
async def get_content_length_analysis(
    start_date: Optional[date] = Query(None, description="开始日期 (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="结束日期 (YYYY-MM-DD)"),
):
    """获取内容长度分析"""
    try:
        service = AnalyticsService()
        stats = await service.get_content_length_analysis(start_date, end_date)
        return success([s.model_dump() for s in stats])
    except Exception as e:
        logger.error(f"获取内容长度分析失败: {e}")
        return error(message=str(e))
