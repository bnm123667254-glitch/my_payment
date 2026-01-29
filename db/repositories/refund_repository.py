"""
退款记录 Repository
"""

from datetime import datetime
from typing import Optional, List
from sqlalchemy import select, update, and_
from sqlalchemy.ext.asyncio import AsyncSession

from db.models.pay_refund import PayRefund


class RefundRepository:
    """退款记录数据访问层"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, refund: PayRefund) -> PayRefund:
        """创建退款记录"""
        self.session.add(refund)
        await self.session.flush()
        await self.session.refresh(refund)
        return refund

    async def get_by_id(self, refund_id: int) -> Optional[PayRefund]:
        """根据ID查询退款记录"""
        result = await self.session.execute(
            select(PayRefund).where(PayRefund.id == refund_id)
        )
        return result.scalar_one_or_none()

    async def get_by_out_refund_no(self, out_refund_no: str) -> Optional[PayRefund]:
        """根据商户退款单号查询"""
        result = await self.session.execute(
            select(PayRefund).where(PayRefund.out_refund_no == out_refund_no)
        )
        return result.scalar_one_or_none()

    async def get_by_refund_id(self, refund_id: str) -> Optional[PayRefund]:
        """根据支付渠道退款单号查询"""
        result = await self.session.execute(
            select(PayRefund).where(PayRefund.refund_id == refund_id)
        )
        return result.scalar_one_or_none()

    async def list_by_order(self, out_trade_no: str) -> List[PayRefund]:
        """根据商户订单号查询退款列表"""
        result = await self.session.execute(
            select(PayRefund)
            .where(PayRefund.out_trade_no == out_trade_no)
            .order_by(PayRefund.create_time.desc())
        )
        return list(result.scalars().all())

    async def update_status(
        self,
        out_refund_no: str,
        status: str,
        refund_id: Optional[str] = None,
        success_time: Optional[datetime] = None,
        user_received_account: Optional[str] = None,
        raw_response: Optional[str] = None,
    ) -> bool:
        """更新退款状态"""
        update_data = {
            "status": status,
            "update_time": datetime.now(),
        }

        if refund_id:
            update_data["refund_id"] = refund_id
        if success_time:
            update_data["success_time"] = success_time
        if user_received_account:
            update_data["user_received_account"] = user_received_account
        if raw_response:
            update_data["raw_response"] = raw_response

        result = await self.session.execute(
            update(PayRefund)
            .where(PayRefund.out_refund_no == out_refund_no)
            .values(**update_data)
        )
        return result.rowcount > 0

    async def list_by_status(
        self,
        status: str,
        pay_channel: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[PayRefund]:
        """根据状态查询退款列表"""
        query = select(PayRefund).where(PayRefund.status == status)

        if pay_channel:
            query = query.where(PayRefund.pay_channel == pay_channel)

        query = query.order_by(PayRefund.create_time.desc()).limit(limit).offset(offset)

        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def sum_refund_amount_by_order(self, out_trade_no: str) -> int:
        """计算订单已退款总金额"""
        from sqlalchemy import func

        result = await self.session.execute(
            select(func.coalesce(func.sum(PayRefund.refund_amount), 0))
            .where(
                and_(
                    PayRefund.out_trade_no == out_trade_no,
                    PayRefund.status.in_(["success", "processing", "pending"])
                )
            )
        )
        return result.scalar() or 0

    async def count_by_status(self, status: str, pay_channel: Optional[str] = None) -> int:
        """统计退款数量"""
        from sqlalchemy import func

        query = select(func.count(PayRefund.id)).where(PayRefund.status == status)

        if pay_channel:
            query = query.where(PayRefund.pay_channel == pay_channel)

        result = await self.session.execute(query)
        return result.scalar() or 0
