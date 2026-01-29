"""
Pydantic 数据模型定义
"""
from typing import Optional

from pydantic import BaseModel, Field


# ==================== 请求模型 ====================

class CreateJSAPIOrderRequest(BaseModel):
    """JSAPI下单请求"""
    out_trade_no: str = Field(..., description="商户订单号", min_length=1, max_length=32)
    total_amount: int = Field(..., description="订单金额（单位：分）", gt=0)
    description: str = Field(..., description="商品描述", min_length=1, max_length=127)
    openid: str = Field(..., description="用户openid")
    attach: str = Field(default="", description="附加数据", max_length=128)
    time_expire: Optional[str] = Field(default=None, description="订单失效时间")


class CreateNativeOrderRequest(BaseModel):
    """Native下单请求（扫码支付）"""
    out_trade_no: str = Field(..., description="商户订单号", min_length=1, max_length=32)
    total_amount: int = Field(..., description="订单金额（单位：分）", gt=0)
    description: str = Field(..., description="商品描述", min_length=1, max_length=127)
    attach: str = Field(default="", description="附加数据", max_length=128)
    time_expire: Optional[str] = Field(default=None, description="订单失效时间")


class CreateH5OrderRequest(BaseModel):
    """H5下单请求"""
    out_trade_no: str = Field(..., description="商户订单号", min_length=1, max_length=32)
    total_amount: int = Field(..., description="订单金额（单位：分）", gt=0)
    description: str = Field(..., description="商品描述", min_length=1, max_length=127)
    payer_client_ip: str = Field(..., description="用户客户端IP")
    h5_type: str = Field(default="Wap", description="场景类型：iOS, Android, Wap")
    attach: str = Field(default="", description="附加数据", max_length=128)
    time_expire: Optional[str] = Field(default=None, description="订单失效时间")


class CreateAppOrderRequest(BaseModel):
    """APP下单请求"""
    out_trade_no: str = Field(..., description="商户订单号", min_length=1, max_length=32)
    total_amount: int = Field(..., description="订单金额（单位：分）", gt=0)
    description: str = Field(..., description="商品描述", min_length=1, max_length=127)
    attach: str = Field(default="", description="附加数据", max_length=128)
    time_expire: Optional[str] = Field(default=None, description="订单失效时间")


class CreateRefundRequest(BaseModel):
    """退款请求"""
    out_trade_no: str = Field(..., description="原商户订单号", min_length=1, max_length=32)
    out_refund_no: str = Field(..., description="商户退款单号", min_length=1, max_length=64)
    refund_amount: int = Field(..., description="退款金额（单位：分）", gt=0)
    total_amount: int = Field(..., description="原订单金额（单位：分）", gt=0)
    reason: str = Field(default="", description="退款原因", max_length=80)


# ==================== 响应模型 ====================

class BaseResponse(BaseModel):
    """基础响应"""
    success: bool = Field(..., description="是否成功")
    message: str = Field(default="", description="消息")


class JSAPIOrderResponse(BaseResponse):
    """JSAPI下单响应"""
    prepay_id: Optional[str] = Field(default=None, description="预支付交易会话标识")
    pay_params: Optional[dict] = Field(default=None, description="前端调起支付所需参数")


class NativeOrderResponse(BaseResponse):
    """Native下单响应"""
    code_url: Optional[str] = Field(default=None, description="二维码链接")


class H5OrderResponse(BaseResponse):
    """H5下单响应"""
    h5_url: Optional[str] = Field(default=None, description="支付跳转链接")


class AppOrderResponse(BaseResponse):
    """APP下单响应"""
    prepay_id: Optional[str] = Field(default=None, description="预支付交易会话标识")
    pay_params: Optional[dict] = Field(default=None, description="APP调起支付所需参数")


class OrderQueryResponse(BaseResponse):
    """订单查询响应"""
    trade_state: Optional[str] = Field(default=None, description="交易状态")
    trade_state_desc: Optional[str] = Field(default=None, description="交易状态描述")
    transaction_id: Optional[str] = Field(default=None, description="微信支付订单号")
    out_trade_no: Optional[str] = Field(default=None, description="商户订单号")
    amount: Optional[dict] = Field(default=None, description="订单金额信息")
    payer: Optional[dict] = Field(default=None, description="支付者信息")
    success_time: Optional[str] = Field(default=None, description="支付完成时间")


class RefundResponse(BaseResponse):
    """退款响应"""
    refund_id: Optional[str] = Field(default=None, description="微信支付退款单号")
    out_refund_no: Optional[str] = Field(default=None, description="商户退款单号")
    status: Optional[str] = Field(default=None, description="退款状态")
    channel: Optional[str] = Field(default=None, description="退款资金来源")


class RefundQueryResponse(BaseResponse):
    """退款查询响应"""
    refund_id: Optional[str] = Field(default=None, description="微信支付退款单号")
    out_refund_no: Optional[str] = Field(default=None, description="商户退款单号")
    status: Optional[str] = Field(default=None, description="退款状态")
    success_time: Optional[str] = Field(default=None, description="退款成功时间")
    amount: Optional[dict] = Field(default=None, description="金额信息")
