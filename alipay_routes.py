"""
支付宝支付API路由
"""
import logging
from urllib.parse import parse_qs

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse, PlainTextResponse

from alipay_schemas import (
    AlipayPagePayRequest,
    AlipayWapPayRequest,
    AlipayAppPayRequest,
    AlipayPrecreateRequest,
    AlipayRefundRequest,
    AlipayPagePayResponse,
    AlipayWapPayResponse,
    AlipayAppPayResponse,
    AlipayPrecreateResponse,
    AlipayQueryResponse,
    AlipayRefundResponse,
    AlipayRefundQueryResponse,
    AlipayBaseResponse,
)
from alipay_pay import alipay_client, AlipayError

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/alipay", tags=["支付宝支付"])


# ==================== 支付下单接口 ====================

@router.post(
    "/pay/page",
    response_model=AlipayPagePayResponse,
    summary="电脑网站支付",
    description="用于PC网页支付场景，返回支付页面URL"
)
async def create_page_pay(request: AlipayPagePayRequest):
    """
    电脑网站支付接口

    - **out_trade_no**: 商户订单号
    - **total_amount**: 订单金额（单位：元，如 "0.01"）
    - **subject**: 订单标题
    - **body**: 订单描述（可选）
    - **return_url**: 支付完成后跳转地址（可选）
    """
    pay_url = await alipay_client.create_trade_page_pay(
        out_trade_no=request.out_trade_no,
        total_amount=request.total_amount,
        subject=request.subject,
        body=request.body,
        return_url=request.return_url
    )

    return AlipayPagePayResponse(
        success=True,
        message="下单成功",
        pay_url=pay_url
    )


@router.post(
    "/pay/wap",
    response_model=AlipayWapPayResponse,
    summary="手机网站支付",
    description="用于手机浏览器支付场景"
)
async def create_wap_pay(request: AlipayWapPayRequest):
    """
    手机网站支付接口

    - **out_trade_no**: 商户订单号
    - **total_amount**: 订单金额（单位：元）
    - **subject**: 订单标题
    - **quit_url**: 用户付款中途退出返回的地址（可选）
    - **return_url**: 支付完成后跳转地址（可选）
    """
    pay_url = await alipay_client.create_trade_wap_pay(
        out_trade_no=request.out_trade_no,
        total_amount=request.total_amount,
        subject=request.subject,
        body=request.body,
        quit_url=request.quit_url,
        return_url=request.return_url
    )

    return AlipayWapPayResponse(
        success=True,
        message="下单成功",
        pay_url=pay_url
    )


@router.post(
    "/pay/app",
    response_model=AlipayAppPayResponse,
    summary="APP支付",
    description="用于APP内支付场景，返回orderString供客户端调用"
)
async def create_app_pay(request: AlipayAppPayRequest):
    """
    APP支付接口

    - **out_trade_no**: 商户订单号
    - **total_amount**: 订单金额（单位：元）
    - **subject**: 订单标题
    """
    order_string = await alipay_client.create_trade_app_pay(
        out_trade_no=request.out_trade_no,
        total_amount=request.total_amount,
        subject=request.subject,
        body=request.body
    )

    return AlipayAppPayResponse(
        success=True,
        message="下单成功",
        order_string=order_string
    )


@router.post(
    "/pay/precreate",
    response_model=AlipayPrecreateResponse,
    summary="扫码支付",
    description="当面付-扫码支付，返回二维码内容"
)
async def create_precreate(request: AlipayPrecreateRequest):
    """
    扫码支付接口（当面付）

    - **out_trade_no**: 商户订单号
    - **total_amount**: 订单金额（单位：元）
    - **subject**: 订单标题
    """
    result = await alipay_client.create_trade_precreate(
        out_trade_no=request.out_trade_no,
        total_amount=request.total_amount,
        subject=request.subject,
        body=request.body
    )

    return AlipayPrecreateResponse(
        success=True,
        message="下单成功",
        qr_code=result.get("qr_code"),
        out_trade_no=result.get("out_trade_no")
    )


# ==================== 订单管理接口 ====================

@router.get(
    "/trade/{out_trade_no}",
    response_model=AlipayQueryResponse,
    summary="查询订单",
    description="根据商户订单号查询订单状态"
)
async def query_trade(out_trade_no: str):
    """
    查询订单接口

    - **out_trade_no**: 商户订单号
    """
    result = await alipay_client.query_trade(out_trade_no=out_trade_no)

    return AlipayQueryResponse(
        success=True,
        message="查询成功",
        trade_status=result.get("trade_status"),
        trade_no=result.get("trade_no"),
        out_trade_no=result.get("out_trade_no"),
        buyer_logon_id=result.get("buyer_logon_id"),
        total_amount=result.get("total_amount"),
        receipt_amount=result.get("receipt_amount"),
        buyer_pay_amount=result.get("buyer_pay_amount"),
        send_pay_date=result.get("send_pay_date")
    )


@router.post(
    "/trade/{out_trade_no}/close",
    response_model=AlipayBaseResponse,
    summary="关闭订单",
    description="关闭未支付的订单"
)
async def close_trade(out_trade_no: str):
    """
    关闭订单接口

    - **out_trade_no**: 商户订单号
    """
    await alipay_client.close_trade(out_trade_no=out_trade_no)

    return AlipayBaseResponse(
        success=True,
        message="订单已关闭"
    )


# ==================== 退款接口 ====================

@router.post(
    "/refund",
    response_model=AlipayRefundResponse,
    summary="申请退款",
    description="对已支付的订单申请退款"
)
async def create_refund(request: AlipayRefundRequest):
    """
    申请退款接口

    - **out_trade_no**: 商户订单号
    - **trade_no**: 支付宝交易号（与out_trade_no二选一）
    - **refund_amount**: 退款金额（单位：元）
    - **out_request_no**: 退款请求号（部分退款时必填）
    - **refund_reason**: 退款原因
    """
    result = await alipay_client.trade_refund(
        out_trade_no=request.out_trade_no,
        trade_no=request.trade_no,
        refund_amount=request.refund_amount,
        out_request_no=request.out_request_no,
        refund_reason=request.refund_reason
    )

    return AlipayRefundResponse(
        success=True,
        message="退款申请成功",
        trade_no=result.get("trade_no"),
        out_trade_no=result.get("out_trade_no"),
        refund_fee=result.get("refund_fee"),
        fund_change=result.get("fund_change")
    )


@router.get(
    "/refund/{out_trade_no}/{out_request_no}",
    response_model=AlipayRefundQueryResponse,
    summary="查询退款",
    description="查询退款状态"
)
async def query_refund(out_trade_no: str, out_request_no: str):
    """
    查询退款接口

    - **out_trade_no**: 商户订单号
    - **out_request_no**: 退款请求号
    """
    result = await alipay_client.query_refund(
        out_trade_no=out_trade_no,
        out_request_no=out_request_no
    )

    return AlipayRefundQueryResponse(
        success=True,
        message="查询成功",
        trade_no=result.get("trade_no"),
        out_trade_no=result.get("out_trade_no"),
        out_request_no=result.get("out_request_no"),
        refund_status=result.get("refund_status"),
        total_amount=result.get("total_amount"),
        refund_amount=result.get("refund_amount")
    )


# ==================== 回调通知接口 ====================

@router.post(
    "/notify",
    summary="支付结果通知",
    description="支付宝支付结果异步通知接口"
)
async def payment_notify(request: Request):
    """
    支付结果通知接口

    支付宝支付成功后会调用此接口通知支付结果。
    """
    try:
        # 获取表单数据
        form_data = await request.form()
        params = {k: v for k, v in form_data.items()}

        logger.info(f"收到支付宝回调通知: {params}")

        # 验证签名
        if not alipay_client.verify_sign(params.copy()):
            logger.warning("支付宝回调签名验证失败")
            return PlainTextResponse("fail")

        # 提取关键信息
        trade_status = params.get("trade_status")
        out_trade_no = params.get("out_trade_no")
        trade_no = params.get("trade_no")
        total_amount = params.get("total_amount")
        buyer_id = params.get("buyer_id")

        # TODO: 在此处理业务逻辑
        # 1. 验证订单是否存在
        # 2. 验证订单金额是否匹配
        # 3. 更新订单状态

        if trade_status == "TRADE_SUCCESS":
            logger.info(f"订单 {out_trade_no} 支付成功，支付宝交易号: {trade_no}")
            # 处理支付成功逻辑
        elif trade_status == "TRADE_CLOSED":
            logger.info(f"订单 {out_trade_no} 交易关闭")

        # 返回成功
        return PlainTextResponse("success")

    except Exception as e:
        logger.exception(f"处理支付宝回调失败: {str(e)}")
        return PlainTextResponse("fail")


# ==================== 异常处理 ====================

@router.exception_handler(AlipayError)
async def alipay_error_handler(request: Request, exc: AlipayError):
    """支付宝异常处理"""
    logger.error(f"支付宝错误: {exc.code} - {exc.message}")
    return JSONResponse(
        status_code=400,
        content={
            "success": False,
            "message": exc.message,
            "code": exc.code
        }
    )
