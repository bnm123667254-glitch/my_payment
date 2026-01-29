"""
支付订单 Repository
"""

from datetime import datetime
from typing import Optional, List
from sqlalchemy import select, update, and_
from sqlalchemy.ext.asyncio import AsyncSession

from db.models.pay_order import PayOrder


class PaymentRepository:
    """支付订单数据访问层"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, order: PayOrder) -> PayOrder:
        """创建订单"""
        self.session.add(order)
        await self.session.flush()
        await self.session.refresh(order)
        return order

    async def get_by_id(self, order_id: int) -> Optional[PayOrder]:
        """根据ID查询订单"""
        result = await self.session.execute(
            select(PayOrder).where(PayOrder.id == order_id)
        )
        return result.scalar_one_or_none()

    async def get_by_out_trade_no(self, out_trade_no: str) -> Optional[PayOrder]:
        """根据商户订单号查询订单"""
        result = await self.session.execute(
            select(PayOrder).where(PayOrder.out_trade_no == out_trade_no)
        )
        return result.scalar_one_or_none()

    async def get_by_transaction_id(self, transaction_id: str) -> Optional[PayOrder]:
        """根据支付渠道订单号查询订单"""
        result = await self.session.execute(
            select(PayOrder).where(PayOrder.transaction_id == transaction_id)
        )
        return result.scalar_one_or_none()

    async def update_status(
        self,
        out_trade_no: str,
        status: str,
        transaction_id: Optional[str] = None,
        payer_amount: Optional[int] = None,
        payer_id: Optional[str] = None,
        success_time: Optional[datetime] = None,
        raw_response: Optional[str] = None,
    ) -> bool:
        """更新订单状态"""
        update_data = {
            "status": status,
            "update_time": datetime.now(),
        }

        if transaction_id:
            update_data["transaction_id"] = transaction_id
        if payer_amount is not None:
            update_data["payer_amount"] = payer_amount
        if payer_id:
            update_data["payer_id"] = payer_id
        if success_time:
            update_data["success_time"] = success_time
        if raw_response:
            update_data["raw_response"] = raw_response

        result = await self.session.execute(
            update(PayOrder)
            .where(PayOrder.out_trade_no == out_trade_no)
            .values(**update_data)
        )
        return result.rowcount > 0

    async def close_order(self, out_trade_no: str) -> bool:
        """关闭订单"""
        result = await self.session.execute(
            update(PayOrder)
            .where(
                and_(
                    PayOrder.out_trade_no == out_trade_no,
                    PayOrder.status == "pending"
                )
            )
            .values(
                status="closed",
                close_time=datetime.now(),
                update_time=datetime.now()
            )
        )
        return result.rowcount > 0

    async def list_by_status(
        self,
        status: str,
        pay_channel: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[PayOrder]:
        """根据状态查询订单列表"""
        query = select(PayOrder).where(PayOrder.status == status)

        if pay_channel:
            query = query.where(PayOrder.pay_channel == pay_channel)

        query = query.order_by(PayOrder.create_time.desc()).limit(limit).offset(offset)

        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def list_pending_expired(self, before_time: datetime) -> List[PayOrder]:
        """查询已过期的待支付订单"""
        result = await self.session.execute(
            select(PayOrder)
            .where(
                and_(
                    PayOrder.status == "pending",
                    PayOrder.expire_time < before_time
                )
            )
            .order_by(PayOrder.create_time.asc())
        )
        return list(result.scalars().all())

    async def count_by_status(self, status: str, pay_channel: Optional[str] = None) -> int:
        """统计订单数量"""
        from sqlalchemy import func

        query = select(func.count(PayOrder.id)).where(PayOrder.status == status)

        if pay_channel:
            query = query.where(PayOrder.pay_channel == pay_channel)

        result = await self.session.execute(query)
        return result.scalar() or 0
