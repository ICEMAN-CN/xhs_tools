"""数据分析相关的 Pydantic 模型"""
from datetime import date
from typing import Optional

from pydantic import BaseModel, Field


class DashboardStats(BaseModel):
    """仪表盘统计数据"""
    total_notes: int = Field(..., description="总笔记数")
    total_likes: int = Field(..., description="总点赞数")
    total_collects: int = Field(..., description="总收藏数")
    total_comments: int = Field(..., description="总评论数")
    total_shares: int = Field(..., description="总分享数")
    avg_likes: float = Field(..., description="平均点赞数")
    avg_collects: float = Field(..., description="平均收藏数")
    video_count: int = Field(..., description="视频笔记数")
    normal_count: int = Field(..., description="图文笔记数")


class TagStats(BaseModel):
    """标签统计数据"""
    tag: str = Field(..., description="标签名")
    count: int = Field(..., description="笔记数量")
    avg_likes: float = Field(..., description="平均点赞数")
    avg_collects: float = Field(..., description="平均收藏数")
    total_engagement: int = Field(..., description="总互动量")


class ContentTypeStats(BaseModel):
    """内容类型统计"""
    note_type: str = Field(..., description="笔记类型")
    count: int = Field(..., description="数量")
    percentage: float = Field(..., description="占比")
    avg_engagement: float = Field(..., description="平均互动量")


class HourlyDistribution(BaseModel):
    """小时分布数据"""
    hour: int = Field(..., description="小时 (0-23)")
    count: int = Field(..., description="笔记数量")
    avg_engagement: float = Field(..., description="平均互动量")


class WeeklyDistribution(BaseModel):
    """星期分布数据"""
    weekday: int = Field(..., description="星期 (0=周一, 6=周日)")
    weekday_name: str = Field(..., description="星期名称")
    count: int = Field(..., description="笔记数量")
    avg_engagement: float = Field(..., description="平均互动量")


class TimeDistributionStats(BaseModel):
    """时间分布统计"""
    hourly: list[HourlyDistribution] = Field(default_factory=list, description="小时分布")
    weekly: list[WeeklyDistribution] = Field(default_factory=list, description="星期分布")


class CreatorStats(BaseModel):
    """创作者统计"""
    user_id: str = Field(..., description="用户ID")
    nickname: str = Field(..., description="昵称")
    note_count: int = Field(..., description="笔记数量")
    total_likes: int = Field(..., description="总点赞数")
    total_collects: int = Field(..., description="总收藏数")
    avg_engagement: float = Field(..., description="平均互动量")
    ip_location: Optional[str] = Field(None, description="IP属地")


class EngagementTrend(BaseModel):
    """互动趋势数据点"""
    date: str = Field(..., description="日期")
    likes: int = Field(..., description="点赞数")
    collects: int = Field(..., description="收藏数")
    comments: int = Field(..., description="评论数")
    shares: int = Field(..., description="分享数")
    note_count: int = Field(..., description="笔记数量")


class ContentLengthStats(BaseModel):
    """内容长度统计"""
    length_range: str = Field(..., description="长度区间")
    count: int = Field(..., description="笔记数量")
    avg_engagement: float = Field(..., description="平均互动量")
    percentage: float = Field(..., description="占比")


class DateRangeParams(BaseModel):
    """日期范围参数"""
    start_date: Optional[date] = Field(None, description="开始日期")
    end_date: Optional[date] = Field(None, description="结束日期")
