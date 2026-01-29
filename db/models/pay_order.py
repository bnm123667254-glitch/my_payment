"""
支付订单模型
表名: pay_order
"""

from datetime import datetime
from decimal import Decimal
from typing import Optional
from sqlalchemy import String, Integer, Numeric, DateTime, Text, Index
from sqlalchemy.orm import Mapped, mapped_column

from db.models.base import Base, TimestampMixin


class PayOrder(Base, TimestampMixin):
    """支付订单表"""

    __tablename__ = "pay_order"

    # 主键
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        comment="订单ID"
    )

    # 商户订单号 (唯一)
    out_trade_no: Mapped[str] = mapped_column(
        String(64),
        unique=True,
        nullable=False,
        index=True,
        comment="商户订单号"
    )

    # 支付渠道订单号 (微信/支付宝返回)
    transaction_id: Mapped[Optional[str]] = mapped_column(
        String(64),
        nullable=True,
        index=True,
        comment="支付渠道订单号"
    )

    # 支付渠道: wechat, alipay
    pay_channel: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        comment="支付渠道"
    )

    # 支付方式: jsapi, native, h5, app, page, wap, precreate
    pay_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        comment="支付方式"
    )

    # 订单金额 (单位: 分)
    amount: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="订单金额(分)"
    )

    # 实际支付金额 (单位: 分)
    payer_amount: Mapped[Optional[int]] = mapped_column(
        Integer,
        nullable=True,
        comment="实际支付金额(分)"
    )

    # 货币类型
    currency: Mapped[str] = mapped_column(
        String(10),
        default="CNY",
        nullable=False,
        comment="货币类型"
    )

    # 订单描述
    description: Mapped[str] = mapped_column(
        String(256),
        nullable=False,
        comment="订单描述"
    )

    # 附加数据
    attach: Mapped[Optional[str]] = mapped_column(
        String(512),
        nullable=True,
        comment="附加数据"
    )

    # 用户标识 (openid/buyer_id)
    payer_id: Mapped[Optional[str]] = mapped_column(
        String(128),
        nullable=True,
        comment="用户标识"
    )

    # 订单状态: pending, success, closed, refunding, refunded, failed
    status: Mapped[str] = mapped_column(
        String(20),
        default="pending",
        nullable=False,
        index=True,
        comment="订单状态"
    )

    # 支付成功时间
    success_time: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        nullable=True,
        comment="支付成功时间"
    )

    # 订单关闭时间
    close_time: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        nullable=True,
        comment="订单关闭时间"
    )

    # 过期时间
    expire_time: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        nullable=True,
        comment="过期时间"
    )

    # 回调通知URL
    notify_url: Mapped[Optional[str]] = mapped_column(
        String(512),
        nullable=True,
        comment="回调通知URL"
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
        Index("idx_pay_order_channel_status", "pay_channel", "status"),
        Index("idx_pay_order_create_time", "create_time"),
        {"schema": "ry_vue", "comment": "支付订单表"},
    )

    def __repr__(self) -> str:
        return f"<PayOrder(id={self.id}, out_trade_no='{self.out_trade_no}', status='{self.status}')>"
