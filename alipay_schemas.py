"""
支付宝支付 Pydantic 数据模型定义
"""
from typing import Optional

from pydantic import BaseModel, Field


# ==================== 请求模型 ====================

class AlipayPagePayRequest(BaseModel):
    """电脑网站支付请求"""
    out_trade_no: str = Field(..., description="商户订单号", min_length=1, max_length=64)
    total_amount: str = Field(..., description="订单金额（单位：元）", pattern=r"^\d+(\.\d{1,2})?$")
    subject: str = Field(..., description="订单标题", min_length=1, max_length=256)
    body: str = Field(default="", description="订单描述", max_length=128)
    return_url: Optional[str] = Field(default=None, description="支付完成后跳转地址")


class AlipayWapPayRequest(BaseModel):
    """手机网站支付请求"""
    out_trade_no: str = Field(..., description="商户订单号", min_length=1, max_length=64)
    total_amount: str = Field(..., description="订单金额（单位：元）", pattern=r"^\d+(\.\d{1,2})?$")
    subject: str = Field(..., description="订单标题", min_length=1, max_length=256)
    body: str = Field(default="", description="订单描述", max_length=128)
    quit_url: str = Field(default="", description="用户付款中途退出返回商户网站的地址")
    return_url: Optional[str] = Field(default=None, description="支付完成后跳转地址")


class AlipayAppPayRequest(BaseModel):
    """APP支付请求"""
    out_trade_no: str = Field(..., description="商户订单号", min_length=1, max_length=64)
    total_amount: str = Field(..., description="订单金额（单位：元）", pattern=r"^\d+(\.\d{1,2})?$")
    subject: str = Field(..., description="订单标题", min_length=1, max_length=256)
    body: str = Field(default="", description="订单描述", max_length=128)


class AlipayPrecreateRequest(BaseModel):
    """扫码支付请求"""
    out_trade_no: str = Field(..., description="商户订单号", min_length=1, max_length=64)
    total_amount: str = Field(..., description="订单金额（单位：元）", pattern=r"^\d+(\.\d{1,2})?$")
    subject: str = Field(..., description="订单标题", min_length=1, max_length=256)
    body: str = Field(default="", description="订单描述", max_length=128)


class AlipayRefundRequest(BaseModel):
    """退款请求"""
    out_trade_no: Optional[str] = Field(default=None, description="商户订单号")
    trade_no: Optional[str] = Field(default=None, description="支付宝交易号")
    refund_amount: str = Field(..., description="退款金额（单位：元）", pattern=r"^\d+(\.\d{1,2})?$")
    out_request_no: Optional[str] = Field(default=None, description="退款请求号（部分退款时必填）")
    refund_reason: str = Field(default="", description="退款原因", max_length=256)


# ==================== 响应模型 ====================

class AlipayBaseResponse(BaseModel):
    """基础响应"""
    success: bool = Field(..., description="是否成功")
    message: str = Field(default="", description="消息")


class AlipayPagePayResponse(AlipayBaseResponse):
    """电脑网站支付响应"""
    pay_url: Optional[str] = Field(default=None, description="支付页面URL，前端直接跳转")


class AlipayWapPayResponse(AlipayBaseResponse):
    """手机网站支付响应"""
    pay_url: Optional[str] = Field(default=None, description="支付页面URL")


class AlipayAppPayResponse(AlipayBaseResponse):
    """APP支付响应"""
    order_string: Optional[str] = Field(default=None, description="APP调起支付的orderString")


class AlipayPrecreateResponse(AlipayBaseResponse):
    """扫码支付响应"""
    qr_code: Optional[str] = Field(default=None, description="二维码内容")
    out_trade_no: Optional[str] = Field(default=None, description="商户订单号")


class AlipayQueryResponse(AlipayBaseResponse):
    """订单查询响应"""
    trade_status: Optional[str] = Field(default=None, description="交易状态")
    trade_no: Optional[str] = Field(default=None, description="支付宝交易号")
    out_trade_no: Optional[str] = Field(default=None, description="商户订单号")
    buyer_logon_id: Optional[str] = Field(default=None, description="买家支付宝账号")
    total_amount: Optional[str] = Field(default=None, description="订单金额")
    receipt_amount: Optional[str] = Field(default=None, description="实收金额")
    buyer_pay_amount: Optional[str] = Field(default=None, description="买家付款金额")
    send_pay_date: Optional[str] = Field(default=None, description="打款给卖家的时间")


class AlipayRefundResponse(AlipayBaseResponse):
    """退款响应"""
    trade_no: Optional[str] = Field(default=None, description="支付宝交易号")
    out_trade_no: Optional[str] = Field(default=None, description="商户订单号")
    refund_fee: Optional[str] = Field(default=None, description="退款金额")
    fund_change: Optional[str] = Field(default=None, description="资金变化（Y/N）")


class AlipayRefundQueryResponse(AlipayBaseResponse):
    """退款查询响应"""
    trade_no: Optional[str] = Field(default=None, description="支付宝交易号")
    out_trade_no: Optional[str] = Field(default=None, description="商户订单号")
    out_request_no: Optional[str] = Field(default=None, description="退款请求号")
    refund_status: Optional[str] = Field(default=None, description="退款状态")
    total_amount: Optional[str] = Field(default=None, description="订单金额")
    refund_amount: Optional[str] = Field(default=None, description="退款金额")
