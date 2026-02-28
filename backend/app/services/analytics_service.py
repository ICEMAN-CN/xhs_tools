"""数据分析服务"""
from datetime import datetime, date, timedelta
from typing import Optional
from pathlib import Path
from collections import defaultdict
import json

from loguru import logger
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.models.note import Note
from app.schemas.analytics import (
    DashboardStats,
    TagStats,
    ContentTypeStats,
    HourlyDistribution,
    WeeklyDistribution,
    TimeDistributionStats,
    CreatorStats,
    EngagementTrend,
    ContentLengthStats,
)


class AnalyticsService:
    """数据分析服务 - 提供笔记数据的统计分析"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.settings = get_settings()

    async def _get_notes(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> list[dict]:
        """获取笔记数据（支持日期筛选）"""
        query = select(Note)

        # 日期筛选
        if start_date:
            query = query.where(Note.saved_at >= start_date)
        if end_date:
            query = query.where(Note.saved_at <= end_date)

        result = await self.db.execute(query)
        notes = result.scalars().all()
        return [note.to_dict() for note in notes]

    def _calculate_engagement(self, note: dict) -> int:
        """计算笔记总互动量"""
        interact_info = note.get("interactInfo", {})
        return (
            interact_info.get("likedCount", 0)
            + interact_info.get("collectedCount", 0)
            + interact_info.get("commentCount", 0)
            + interact_info.get("shareCount", 0)
        )

    async def get_dashboard_stats(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> DashboardStats:
        """获取仪表盘统计数据"""
        notes = await self._get_notes(start_date, end_date)

        if not notes:
            return DashboardStats(
                total_notes=0,
                total_likes=0,
                total_collects=0,
                total_comments=0,
                total_shares=0,
                avg_likes=0,
                avg_collects=0,
                video_count=0,
                normal_count=0,
            )

        total_likes = 0
        total_collects = 0
        total_comments = 0
        total_shares = 0
        video_count = 0

        for n in notes:
            interact = n.get("interactInfo", {})
            total_likes += interact.get("likedCount", 0)
            total_collects += interact.get("collectedCount", 0)
            total_comments += interact.get("commentCount", 0)
            total_shares += interact.get("shareCount", 0)
            if n.get("video") or n.get("type") == "video":
                video_count += 1

        normal_count = len(notes) - video_count

        return DashboardStats(
            total_notes=len(notes),
            total_likes=total_likes,
            total_collects=total_collects,
            total_comments=total_comments,
            total_shares=total_shares,
            avg_likes=round(total_likes / len(notes), 2),
            avg_collects=round(total_collects / len(notes), 2),
            video_count=video_count,
            normal_count=normal_count,
        )

    async def get_engagement_trends(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> list[EngagementTrend]:
        """获取互动趋势数据"""
        notes = await self._get_notes(start_date, end_date)

        # 按日期分组
        daily_data: dict[str, dict] = defaultdict(
            lambda: {"likes": 0, "collects": 0, "comments": 0, "shares": 0, "count": 0}
        )

        for note in notes:
            time_str = note.get("saved_at")
            if not time_str:
                continue

            try:
                note_date = datetime.fromisoformat(str(time_str).replace("Z", "+00:00")).date()
            except (ValueError, AttributeError):
                continue

            date_key = note_date.isoformat()
            interact = note.get("interactInfo", {})
            daily_data[date_key]["likes"] += interact.get("likedCount", 0)
            daily_data[date_key]["collects"] += interact.get("collectedCount", 0)
            daily_data[date_key]["comments"] += interact.get("commentCount", 0)
            daily_data[date_key]["shares"] += interact.get("shareCount", 0)
            daily_data[date_key]["count"] += 1

        # 转换为列表并排序
        trends = []
        for date_key, data in sorted(daily_data.items()):
            trends.append(
                EngagementTrend(
                    date=date_key,
                    likes=data["likes"],
                    collects=data["collects"],
                    comments=data["comments"],
                    shares=data["shares"],
                    note_count=data["count"],
                )
            )

        return trends[-30:]

    async def get_tag_analysis(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        limit: int = 20,
    ) -> list[TagStats]:
        """获取标签分析数据"""
        notes = await self._get_notes(start_date, end_date)

        # 按标签分组统计
        tag_data: dict[str, dict] = defaultdict(
            lambda: {"count": 0, "likes": 0, "collects": 0, "engagement": 0}
        )

        for note in notes:
            tags = note.get("tags", [])
            if isinstance(tags, str):
                tags = [t.strip() for t in tags.split(",") if t.strip()]
            engagement = self._calculate_engagement(note)
            interact = note.get("interactInfo", {})

            for tag in tags:
                if not tag:
                    continue
                tag_data[tag]["count"] += 1
                tag_data[tag]["likes"] += interact.get("likedCount", 0)
                tag_data[tag]["collects"] += interact.get("collectedCount", 0)
                tag_data[tag]["engagement"] += engagement

        # 转换并排序
        tag_stats = []
        for tag, data in tag_data.items():
            count = data["count"]
            tag_stats.append(
                TagStats(
                    tag=tag,
                    count=count,
                    avg_likes=round(data["likes"] / count, 2) if count > 0 else 0,
                    avg_collects=round(data["collects"] / count, 2) if count > 0 else 0,
                    total_engagement=data["engagement"],
                )
            )

        tag_stats.sort(key=lambda x: x.total_engagement, reverse=True)
        return tag_stats[:limit]

    async def get_content_type_stats(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> list[ContentTypeStats]:
        """获取内容类型分布"""
        notes = await self._get_notes(start_date, end_date)

        if not notes:
            return []

        type_data: dict[str, dict] = defaultdict(
            lambda: {"count": 0, "engagement": 0}
        )

        for note in notes:
            note_type = note.get("type") or note.get("note_type") or "normal"
            engagement = self._calculate_engagement(note)
            type_data[note_type]["count"] += 1
            type_data[note_type]["engagement"] += engagement

        total = len(notes)
        result = []
        type_names = {"normal": "图文", "video": "视频"}

        for note_type, data in type_data.items():
            count = data["count"]
            result.append(
                ContentTypeStats(
                    note_type=type_names.get(note_type, note_type),
                    count=count,
                    percentage=round(count / total * 100, 2),
                    avg_engagement=round(data["engagement"] / count, 2) if count > 0 else 0,
                )
            )

        return result

    async def get_time_distribution(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> TimeDistributionStats:
        """获取时间分布数据"""
        notes = await self._get_notes(start_date, end_date)

        hourly_data: dict[int, dict] = defaultdict(
            lambda: {"count": 0, "engagement": 0}
        )
        weekly_data: dict[int, dict] = defaultdict(
            lambda: {"count": 0, "engagement": 0}
        )

        for note in notes:
            time_str = note.get("saved_at")
            if not time_str:
                continue

            try:
                note_time = datetime.fromisoformat(str(time_str).replace("Z", "+00:00"))
            except (ValueError, AttributeError):
                continue

            engagement = self._calculate_engagement(note)
            hour = note_time.hour
            weekday = note_time.weekday()

            hourly_data[hour]["count"] += 1
            hourly_data[hour]["engagement"] += engagement
            weekly_data[weekday]["count"] += 1
            weekly_data[weekday]["engagement"] += engagement

        hourly = []
        for hour in range(24):
            data = hourly_data.get(hour, {"count": 0, "engagement": 0})
            count = data["count"]
            hourly.append(
                HourlyDistribution(
                    hour=hour,
                    count=count,
                    avg_engagement=round(data["engagement"] / count, 2) if count > 0 else 0,
                )
            )

        weekday_names = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        weekly = []
        for weekday in range(7):
            data = weekly_data.get(weekday, {"count": 0, "engagement": 0})
            count = data["count"]
            weekly.append(
                WeeklyDistribution(
                    weekday=weekday,
                    weekday_name=weekday_names[weekday],
                    count=count,
                    avg_engagement=round(data["engagement"] / count, 2) if count > 0 else 0,
                )
            )

        return TimeDistributionStats(hourly=hourly, weekly=weekly)

    async def get_creator_analysis(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        limit: int = 10,
    ) -> list[CreatorStats]:
        """获取创作者分析数据"""
        notes = await self._get_notes(start_date, end_date)

        user_data: dict[str, dict] = defaultdict(
            lambda: {
                "nickname": "",
                "note_count": 0,
                "likes": 0,
                "collects": 0,
                "engagement": 0,
                "ip_location": None,
            }
        )

        for note in notes:
            user = note.get("user", {})
            user_id = user.get("user_id") or user.get("userId")
            if not user_id:
                continue

            engagement = self._calculate_engagement(note)
            interact = note.get("interactInfo", {})
            user_data[user_id]["nickname"] = user.get("nickname", "")
            user_data[user_id]["note_count"] += 1
            user_data[user_id]["likes"] += interact.get("likedCount", 0)
            user_data[user_id]["collects"] += interact.get("collectedCount", 0)
            user_data[user_id]["engagement"] += engagement
            if note.get("ip_location"):
                user_data[user_id]["ip_location"] = note.get("ip_location")

        creators = []
        for user_id, data in user_data.items():
            count = data["note_count"]
            creators.append(
                CreatorStats(
                    user_id=user_id,
                    nickname=data["nickname"],
                    note_count=count,
                    total_likes=data["likes"],
                    total_collects=data["collects"],
                    avg_engagement=round(data["engagement"] / count, 2) if count > 0 else 0,
                    ip_location=data["ip_location"],
                )
            )

        creators.sort(key=lambda x: x.avg_engagement, reverse=True)
        return creators[:limit]

    async def get_content_length_analysis(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> list[ContentLengthStats]:
        """获取内容长度分析"""
        notes = await self._get_notes(start_date, end_date)

        if not notes:
            return []

        ranges = [
            (0, 50, "0-50字"),
            (50, 100, "50-100字"),
            (100, 200, "100-200字"),
            (200, 500, "200-500字"),
            (500, 1000, "500-1000字"),
            (1000, float("inf"), "1000字以上"),
        ]

        length_data: dict[str, dict] = defaultdict(
            lambda: {"count": 0, "engagement": 0}
        )

        for note in notes:
            desc = note.get("desc", "")
            length = len(desc)
            engagement = self._calculate_engagement(note)

            for min_len, max_len, range_name in ranges:
                if min_len <= length < max_len:
                    length_data[range_name]["count"] += 1
                    length_data[range_name]["engagement"] += engagement
                    break

        total = len(notes)
        result = []

        for _, _, range_name in ranges:
            data = length_data.get(range_name, {"count": 0, "engagement": 0})
            count = data["count"]
            if count > 0:
                result.append(
                    ContentLengthStats(
                        length_range=range_name,
                        count=count,
                        avg_engagement=round(data["engagement"] / count, 2),
                        percentage=round(count / total * 100, 2),
                    )
                )

        return result
