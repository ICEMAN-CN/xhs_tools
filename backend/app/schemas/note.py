"""笔记相关的 Pydantic 模型"""
from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class NoteType(str, Enum):
    """笔记类型"""
    NORMAL = "normal"  # 普通笔记
    VIDEO = "video"    # 视频笔记


class ImageInfo(BaseModel):
    """图片信息"""
    url: str = Field(..., description="图片URL")
    width: Optional[int] = None
    height: Optional[int] = None
    file_id: Optional[str] = None


class VideoInfo(BaseModel):
    """视频信息"""
    url: str = Field(..., description="视频URL")
    cover: Optional[str] = Field(None, description="封面URL")
    duration: Optional[int] = Field(None, description="时长(秒)")


class UserInfo(BaseModel):
    """用户信息"""
    user_id: str = Field(..., description="用户ID")
    nickname: str = Field(..., description="昵称")
    avatar: Optional[str] = Field(None, description="头像URL")
    red_id: Optional[str] = Field(None, description="小红书号")
    desc: Optional[str] = Field(None, description="简介")
    ip_location: Optional[str] = Field(None, description="IP属地")


class NoteDetail(BaseModel):
    """笔记详情"""
    note_id: str = Field(..., description="笔记ID")
    title: str = Field(..., description="标题")
    desc: str = Field(..., description="正文内容")
    note_type: NoteType = Field(..., description="笔记类型")

    # 用户信息
    user: UserInfo = Field(..., description="发布者信息")

    # 媒体资源
    images: list[ImageInfo] = Field(default_factory=list, description="图片列表")
    video: Optional[VideoInfo] = Field(None, description="视频信息")

    # 互动数据
    liked_count: int = Field(0, description="点赞数")
    collected_count: int = Field(0, description="收藏数")
    comment_count: int = Field(0, description="评论数")
    share_count: int = Field(0, description="分享数")

    # 标签
    tags: list[str] = Field(default_factory=list, description="话题标签")

    # 时间
    publish_time: Optional[datetime] = Field(None, description="发布时间")
    create_time: Optional[datetime] = Field(None, description="创建时间")

    # 其他
    ip_location: Optional[str] = Field(None, description="IP属地")
    at_user_list: list[dict] = Field(default_factory=list, description="@用户列表")

    class Config:
        from_attributes = True


class NoteListItem(BaseModel):
    """笔记列表项（搜索结果）"""
    note_id: str
    title: str
    cover: str
    user: UserInfo
    liked_count: int
    note_type: NoteType


class SearchParams(BaseModel):
    """搜索参数"""
    keyword: str = Field(..., description="搜索关键词")
    page: int = Field(1, ge=1, description="页码")
    page_size: int = Field(20, ge=1, le=50, description="每页数量")
    sort_type: str = Field("general", description="排序方式: general/popularity/time")


class CrawlNoteRequest(BaseModel):
    """采集笔记请求"""
    url: str = Field(..., description="笔记URL或笔记ID")


class CrawlUserRequest(BaseModel):
    """采集用户请求"""
    user_id: str = Field(..., description="用户ID或主页URL")
    page: int = Field(1, ge=1)
    page_size: int = Field(20, ge=1, le=50)


class CrawlCommentRequest(BaseModel):
    """采集评论请求"""
    note_id: str = Field(..., description="笔记ID")
    cursor: str = Field("", description="分页游标")


class CommentInfo(BaseModel):
    """评论信息"""
    comment_id: str
    content: str
    user: UserInfo
    liked_count: int
    sub_comment_count: int
    create_time: Optional[datetime] = None
    ip_location: Optional[str] = None
