"""笔记模型定义"""
from datetime import datetime

from sqlalchemy import DateTime, Integer, String, Text, JSON, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Note(Base):
    """笔记模型"""
    __tablename__ = "notes"

    # 主键：笔记ID（24位字符串）
    note_id: Mapped[str] = mapped_column(
        String(24), primary_key=True, index=True
    )

    # 基本信息
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    desc: Mapped[str | None] = mapped_column(Text, nullable=True)
    note_type: Mapped[str | None] = mapped_column(
        String(20), nullable=True, default="normal"
    )  # normal/video

    # 用户信息（JSON 存储）
    user_info: Mapped[dict | None] = mapped_column(
        JSON, nullable=True
    )  # {userId, nickname, avatar, redId, desc, ipLocation}

    # 媒体资源
    images: Mapped[list | None] = mapped_column(
        JSON, nullable=True
    )  # [{url, width, height, fileId}]
    video: Mapped[dict | None] = mapped_column(
        JSON, nullable=True
    )  # {url, cover, duration}

    # 互动数据（JSON 存储，兼容原始格式）
    interact_info: Mapped[dict | None] = mapped_column(
        JSON, nullable=True
    )  # {likedCount, collectedCount, commentCount, shareCount}

    # 标签
    tags: Mapped[list | None] = mapped_column(JSON, nullable=True)

    # 其他信息
    ip_location: Mapped[str | None] = mapped_column(String(50), nullable=True)
    at_user_list: Mapped[list | None] = mapped_column(JSON, nullable=True)
    publish_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # 时间戳
    saved_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    def to_dict(self) -> dict:
        """转换为字典（兼容原有 JSON 格式）"""
        return {
            "note_id": self.note_id,
            "title": self.title,
            "desc": self.desc,
            "type": self.note_type,
            "user": self.user_info,
            "images": self.images or [],
            "video": self.video,
            "interactInfo": self.interact_info,
            "tags": self.tags or [],
            "ip_location": self.ip_location,
            "at_user_list": self.at_user_list or [],
            "publish_time": self.publish_time.isoformat() if self.publish_time else None,
            "saved_at": self.saved_at.isoformat() if self.saved_at else None,
            "create_time": self.saved_at.isoformat() if self.saved_at else None,
        }
