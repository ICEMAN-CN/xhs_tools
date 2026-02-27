"""API 路由聚合"""
from fastapi import APIRouter

from app.api.endpoints import crawler, notes, auth, export as export_router, generator, analytics

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["认证"])
api_router.include_router(crawler.router, prefix="/crawler", tags=["爬虫"])
api_router.include_router(notes.router, prefix="/notes", tags=["笔记"])
api_router.include_router(export_router.router, prefix="/export", tags=["导出"])
api_router.include_router(generator.router, prefix="/generator", tags=["AI生成"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["数据分析"])
