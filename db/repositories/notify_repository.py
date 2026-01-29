"""
支付通知日志 Repository
"""

from datetime import datetime
from typing import Optional, List
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from db.models.pay_notify_log import PayNotifyLog


class NotifyRepository:
    """支付通知日志数据访问层"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, notify_log: PayNotifyLog) -> PayNotifyLog:
        """创建通知日志"""
        self.session.add(notify_log)
        await self.session.flush()
        await self.session.refresh(notify_log)
        return notify_log

    async def get_by_id(self, log_id: int) -> Optional[PayNotifyLog]:
        """根据ID查询日志"""
        result = await self.session.execute(
            select(PayNotifyLog).where(PayNotifyLog.id == log_id)
        )
        return result.scalar_one_or_none()

    async def update_process_result(
        self,
        log_id: int,
        process_status: str,
        process_message: Optional[str] = None,
    ) -> bool:
        """更新处理结果"""
        result = await self.session.execute(
            update(PayNotifyLog)
            .where(PayNotifyLog.id == log_id)
            .values(
                process_status=process_status,
                process_message=process_message,
                process_time=datetime.now(),
                update_time=datetime.now()
            )
        )
        return result.rowcount > 0

    async def list_by_trade_no(
        self,
        out_trade_no: str,
        notify_type: Optional[str] = None,
        limit: int = 50
    ) -> List[PayNotifyLog]:
        """根据商户订单号查询通知日志"""
        query = select(PayNotifyLog).where(PayNotifyLog.out_trade_no == out_trade_no)

        if notify_type:
            query = query.where(PayNotifyLog.notify_type == notify_type)

        query = query.order_by(PayNotifyLog.create_time.desc()).limit(limit)

        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def list_by_refund_no(
        self,
        out_refund_no: str,
        limit: int = 50
    ) -> List[PayNotifyLog]:
        """根据商户退款单号查询通知日志"""
        result = await self.session.execute(
            select(PayNotifyLog)
            .where(PayNotifyLog.out_refund_no == out_refund_no)
            .order_by(PayNotifyLog.create_time.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def list_failed(
        self,
        pay_channel: Optional[str] = None,
        limit: int = 100
    ) -> List[PayNotifyLog]:
        """查询处理失败的通知"""
        query = select(PayNotifyLog).where(PayNotifyLog.process_status == "failed")

        if pay_channel:
            query = query.where(PayNotifyLog.pay_channel == pay_channel)

        query = query.order_by(PayNotifyLog.create_time.desc()).limit(limit)

        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def count_by_status(
        self,
        process_status: str,
        notify_type: Optional[str] = None
    ) -> int:
        """统计通知日志数量"""
        from sqlalchemy import func

        query = select(func.count(PayNotifyLog.id)).where(
            PayNotifyLog.process_status == process_status
        )

        if notify_type:
            query = query.where(PayNotifyLog.notify_type == notify_type)

        result = await self.session.execute(query)
        return result.scalar() or 0
