"""
支付通知日志模型
表名: pay_notify_log
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import String, Integer, DateTime, Text, Index, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from db.models.base import Base, TimestampMixin


class PayNotifyLog(Base, TimestampMixin):
    """支付通知日志表"""

    __tablename__ = "pay_notify_log"

    # 主键
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        comment="日志ID"
    )

    # 通知类型: payment, refund
    notify_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        index=True,
        comment="通知类型"
    )

    # 支付渠道: wechat, alipay
    pay_channel: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        comment="支付渠道"
    )

    # 商户订单号
    out_trade_no: Mapped[Optional[str]] = mapped_column(
        String(64),
        nullable=True,
        index=True,
        comment="商户订单号"
    )

    # 商户退款单号
    out_refund_no: Mapped[Optional[str]] = mapped_column(
        String(64),
        nullable=True,
        index=True,
        comment="商户退款单号"
    )

    # 支付渠道订单号
    transaction_id: Mapped[Optional[str]] = mapped_column(
        String(64),
        nullable=True,
        comment="支付渠道订单号"
    )

    # 通知事件类型 (微信: TRANSACTION.SUCCESS 等)
    event_type: Mapped[Optional[str]] = mapped_column(
        String(64),
        nullable=True,
        comment="通知事件类型"
    )

    # 请求头 (JSON)
    request_headers: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="请求头"
    )

    # 请求体 (原始数据)
    request_body: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="请求体"
    )

    # 解密后数据 (JSON)
    decrypted_data: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="解密后数据"
    )

    # 处理结果: success, failed
    process_status: Mapped[str] = mapped_column(
        String(20),
        default="pending",
        nullable=False,
        index=True,
        comment="处理结果"
    )

    # 处理消息
    process_message: Mapped[Optional[str]] = mapped_column(
        String(512),
        nullable=True,
        comment="处理消息"
    )

    # 处理时间
    process_time: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        nullable=True,
        comment="处理时间"
    )

    # 客户端IP
    client_ip: Mapped[Optional[str]] = mapped_column(
        String(64),
        nullable=True,
        comment="客户端IP"
    )

    __table_args__ = (
        Index("idx_pay_notify_log_type_channel", "notify_type", "pay_channel"),
        Index("idx_pay_notify_log_create_time", "create_time"),
        {"schema": "ry_vue", "comment": "支付通知日志表"},
    )

    def __repr__(self) -> str:
        return f"<PayNotifyLog(id={self.id}, notify_type='{self.notify_type}', process_status='{self.process_status}')>"
