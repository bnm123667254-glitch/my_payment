"""
退款记录模型
表名: pay_refund
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import String, Integer, DateTime, Text, Index, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from db.models.base import Base, TimestampMixin


class PayRefund(Base, TimestampMixin):
    """退款记录表"""

    __tablename__ = "pay_refund"

    # 主键
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        comment="退款ID"
    )

    # 关联订单ID
    order_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        index=True,
        comment="关联订单ID"
    )

    # 商户订单号
    out_trade_no: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        index=True,
        comment="商户订单号"
    )

    # 商户退款单号 (唯一)
    out_refund_no: Mapped[str] = mapped_column(
        String(64),
        unique=True,
        nullable=False,
        index=True,
        comment="商户退款单号"
    )

    # 支付渠道退款单号
    refund_id: Mapped[Optional[str]] = mapped_column(
        String(64),
        nullable=True,
        index=True,
        comment="支付渠道退款单号"
    )

    # 支付渠道: wechat, alipay
    pay_channel: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        comment="支付渠道"
    )

    # 原订单金额 (单位: 分)
    total_amount: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="原订单金额(分)"
    )

    # 退款金额 (单位: 分)
    refund_amount: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="退款金额(分)"
    )

    # 退款原因
    reason: Mapped[Optional[str]] = mapped_column(
        String(256),
        nullable=True,
        comment="退款原因"
    )

    # 退款状态: pending, success, closed, processing, abnormal
    status: Mapped[str] = mapped_column(
        String(20),
        default="pending",
        nullable=False,
        index=True,
        comment="退款状态"
    )

    # 退款成功时间
    success_time: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        nullable=True,
        comment="退款成功时间"
    )

    # 退款入账账户
    user_received_account: Mapped[Optional[str]] = mapped_column(
        String(128),
        nullable=True,
        comment="退款入账账户"
    )

    # 原始响应数据 (JSON)
    raw_response: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="原始响应数据"
    )

    # 备注
    remark: Mapped[Optional[str]] = mapped_column(
        String(512),
        nullable=True,
        comment="备注"
    )

    __table_args__ = (
        Index("idx_pay_refund_channel_status", "pay_channel", "status"),
        Index("idx_pay_refund_create_time", "create_time"),
        {"schema": "ry_vue", "comment": "退款记录表"},
    )

    def __repr__(self) -> str:
        return f"<PayRefund(id={self.id}, out_refund_no='{self.out_refund_no}', status='{self.status}')>"
