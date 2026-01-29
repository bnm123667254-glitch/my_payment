"""
模型基类
"""

from datetime import datetime
from sqlalchemy import DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from db.config import db_config


class Base(DeclarativeBase):
    """声明式基类"""

    __table_args__ = {"schema": db_config.schema}


class TimestampMixin:
    """时间戳混入类"""

    create_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=func.now(),
        nullable=False,
        comment="创建时间"
    )

    update_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=func.now(),
        onupdate=func.now(),
        nullable=False,
        comment="更新时间"
    )
