"""
<<<<<<< HEAD
微信支付API接口
使用FastAPI框架提供RESTful API
=======
支付API接口
使用FastAPI框架提供RESTful API
支持微信支付、支付宝支付
>>>>>>> db9053a25d3e058e3600c6180c1769c3913b88eb
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

<<<<<<< HEAD
=======
from alipay_routes import router as alipay_router
from alipay_pay import AlipayError
>>>>>>> db9053a25d3e058e3600c6180c1769c3913b88eb
from schemas import (
    CreateJSAPIOrderRequest,
    CreateNativeOrderRequest,
    CreateH5OrderRequest,
    CreateAppOrderRequest,
    CreateRefundRequest,
    JSAPIOrderResponse,
    NativeOrderResponse,
    H5OrderResponse,
    AppOrderResponse,
    OrderQueryResponse,
    RefundResponse,
    RefundQueryResponse,
    BaseResponse,
)
from wechat_pay import wechat_pay_client, WeChatPayError

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
<<<<<<< HEAD
    logger.info("微信支付API服务启动")
    yield
    logger.info("微信支付API服务关闭")
=======
    logger.info("支付API服务启动（微信支付 + 支付宝）")
    yield
    logger.info("支付API服务关闭")
>>>>>>> db9053a25d3e058e3600c6180c1769c3913b88eb


# 创建FastAPI应用
app = FastAPI(
<<<<<<< HEAD
    title="微信支付API",
    description="独立的微信支付接口服务，支持JSAPI、Native、H5、APP支付",
    version="1.0.0",
=======
    title="支付API",
    description="独立的支付接口服务，支持微信支付（JSAPI、Native、H5、APP）和支付宝支付",
    version="2.0.0",
>>>>>>> db9053a25d3e058e3600c6180c1769c3913b88eb
    lifespan=lifespan,
)

# 配置CORS（跨域资源共享）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境请配置具体的域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== 异常处理 ====================

@app.exception_handler(WeChatPayError)
async def wechat_pay_error_handler(request: Request, exc: WeChatPayError):
    """微信支付异常处理"""
    logger.error(f"微信支付错误: {exc.code} - {exc.message}")
    return JSONResponse(
        status_code=exc.status_code or 400,
        content={
            "success": False,
            "message": exc.message,
            "code": exc.code
        }
    )


<<<<<<< HEAD
=======
@app.exception_handler(AlipayError)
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


>>>>>>> db9053a25d3e058e3600c6180c1769c3913b88eb
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """全局异常处理"""
    logger.exception(f"未知错误: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "服务器内部错误"
        }
    )


# ==================== 健康检查 ====================

@app.get("/health", tags=["健康检查"])
async def health_check():
    """健康检查接口"""
    return {"status": "healthy", "service": "payment-api"}


# 注册支付宝路由
app.include_router(alipay_router)


# ==================== 微信支付下单接口 ====================

@app.post(
    "/api/wechat/pay/jsapi",
    response_model=JSAPIOrderResponse,
    tags=["支付下单"],
    summary="JSAPI下单",
    description="用于微信内H5支付、小程序支付场景"
)
async def create_jsapi_order(request: CreateJSAPIOrderRequest):
    """
    JSAPI下单接口

    - **out_trade_no**: 商户订单号，需保证唯一性
    - **total_amount**: 订单金额，单位为分
    - **description**: 商品描述
    - **openid**: 用户在商户appid下的唯一标识
    - **attach**: 附加数据，在查询API和支付通知中原样返回
    - **time_expire**: 订单失效时间，格式：yyyy-MM-DDTHH:mm:ss+TIMEZONE
    """
    result = await wechat_pay_client.create_jsapi_order(
        out_trade_no=request.out_trade_no,
        total_amount=request.total_amount,
        description=request.description,
        openid=request.openid,
        attach=request.attach,
        time_expire=request.time_expire
    )

    prepay_id = result.get("prepay_id")
    pay_params = wechat_pay_client.generate_jsapi_params(prepay_id) if prepay_id else None

    return JSAPIOrderResponse(
        success=True,
        message="下单成功",
        prepay_id=prepay_id,
        pay_params=pay_params
    )


@app.post(
    "/api/wechat/pay/native",
    response_model=NativeOrderResponse,
    tags=["支付下单"],
    summary="Native下单（扫码支付）",
    description="生成支付二维码，用户使用微信扫码支付"
)
async def create_native_order(request: CreateNativeOrderRequest):
    """
    Native下单接口（扫码支付）

    - **out_trade_no**: 商户订单号
    - **total_amount**: 订单金额，单位为分
    - **description**: 商品描述
    - **attach**: 附加数据
    - **time_expire**: 订单失效时间
    """
    result = await wechat_pay_client.create_native_order(
        out_trade_no=request.out_trade_no,
        total_amount=request.total_amount,
        description=request.description,
        attach=request.attach,
        time_expire=request.time_expire
    )

    return NativeOrderResponse(
        success=True,
        message="下单成功",
        code_url=result.get("code_url")
    )


@app.post(
    "/api/wechat/pay/h5",
    response_model=H5OrderResponse,
    tags=["支付下单"],
    summary="H5下单",
    description="用于手机浏览器支付场景"
)
async def create_h5_order(request: CreateH5OrderRequest):
    """
    H5下单接口

    - **out_trade_no**: 商户订单号
    - **total_amount**: 订单金额，单位为分
    - **description**: 商品描述
    - **payer_client_ip**: 用户的客户端IP
    - **h5_type**: 场景类型，可选值：iOS, Android, Wap
    - **attach**: 附加数据
    - **time_expire**: 订单失效时间
    """
    result = await wechat_pay_client.create_h5_order(
        out_trade_no=request.out_trade_no,
        total_amount=request.total_amount,
        description=request.description,
        payer_client_ip=request.payer_client_ip,
        h5_type=request.h5_type,
        attach=request.attach,
        time_expire=request.time_expire
    )

    return H5OrderResponse(
        success=True,
        message="下单成功",
        h5_url=result.get("h5_url")
    )


@app.post(
    "/api/wechat/pay/app",
    response_model=AppOrderResponse,
    tags=["支付下单"],
    summary="APP下单",
    description="用于APP内支付场景"
)
async def create_app_order(request: CreateAppOrderRequest):
    """
    APP下单接口

    - **out_trade_no**: 商户订单号
    - **total_amount**: 订单金额，单位为分
    - **description**: 商品描述
    - **attach**: 附加数据
    - **time_expire**: 订单失效时间
    """
    result = await wechat_pay_client.create_app_order(
        out_trade_no=request.out_trade_no,
        total_amount=request.total_amount,
        description=request.description,
        attach=request.attach,
        time_expire=request.time_expire
    )

    prepay_id = result.get("prepay_id")
    pay_params = wechat_pay_client.generate_app_params(prepay_id) if prepay_id else None

    return AppOrderResponse(
        success=True,
        message="下单成功",
        prepay_id=prepay_id,
        pay_params=pay_params
    )


# ==================== 订单管理接口 ====================

@app.get(
    "/api/wechat/pay/order/{out_trade_no}",
    response_model=OrderQueryResponse,
    tags=["订单管理"],
    summary="查询订单",
    description="根据商户订单号查询订单状态"
)
async def query_order(out_trade_no: str):
    """
    查询订单接口

    - **out_trade_no**: 商户订单号
    """
    result = await wechat_pay_client.query_order(out_trade_no)

    return OrderQueryResponse(
        success=True,
        message="查询成功",
        trade_state=result.get("trade_state"),
        trade_state_desc=result.get("trade_state_desc"),
        transaction_id=result.get("transaction_id"),
        out_trade_no=result.get("out_trade_no"),
        amount=result.get("amount"),
        payer=result.get("payer"),
        success_time=result.get("success_time")
    )


@app.post(
    "/api/wechat/pay/order/{out_trade_no}/close",
    response_model=BaseResponse,
    tags=["订单管理"],
    summary="关闭订单",
    description="关闭未支付的订单"
)
async def close_order(out_trade_no: str):
    """
    关闭订单接口

    - **out_trade_no**: 商户订单号
    """
    await wechat_pay_client.close_order(out_trade_no)

    return BaseResponse(
        success=True,
        message="订单已关闭"
    )


# ==================== 退款接口 ====================

@app.post(
    "/api/wechat/pay/refund",
    response_model=RefundResponse,
    tags=["退款管理"],
    summary="申请退款",
    description="对已支付的订单申请退款"
)
async def create_refund(request: CreateRefundRequest):
    """
    申请退款接口

    - **out_trade_no**: 原商户订单号
    - **out_refund_no**: 商户退款单号，需保证唯一性
    - **refund_amount**: 退款金额，单位为分
    - **total_amount**: 原订单金额，单位为分
    - **reason**: 退款原因
    """
    result = await wechat_pay_client.create_refund(
        out_trade_no=request.out_trade_no,
        out_refund_no=request.out_refund_no,
        refund_amount=request.refund_amount,
        total_amount=request.total_amount,
        reason=request.reason
    )

    return RefundResponse(
        success=True,
        message="退款申请成功",
        refund_id=result.get("refund_id"),
        out_refund_no=result.get("out_refund_no"),
        status=result.get("status"),
        channel=result.get("channel")
    )


@app.get(
    "/api/wechat/pay/refund/{out_refund_no}",
    response_model=RefundQueryResponse,
    tags=["退款管理"],
    summary="查询退款",
    description="根据商户退款单号查询退款状态"
)
async def query_refund(out_refund_no: str):
    """
    查询退款接口

    - **out_refund_no**: 商户退款单号
    """
    result = await wechat_pay_client.query_refund(out_refund_no)

    return RefundQueryResponse(
        success=True,
        message="查询成功",
        refund_id=result.get("refund_id"),
        out_refund_no=result.get("out_refund_no"),
        status=result.get("status"),
        success_time=result.get("success_time"),
        amount=result.get("amount")
    )


# ==================== 支付回调接口 ====================

@app.post(
    "/api/wechat/pay/notify",
    tags=["支付回调"],
    summary="支付结果通知",
    description="微信支付结果异步通知接口"
)
async def payment_notify(request: Request):
    """
    支付结果通知接口

    微信支付成功后会调用此接口通知支付结果。
    商户需要验证签名、解密数据、处理业务逻辑，并返回正确的响应。
    """
    try:
        # 获取请求体
        body = await request.body()
        body_json = await request.json()

        logger.info(f"收到支付回调通知: {body_json}")

        # 获取通知数据
        resource = body_json.get("resource", {})

        # 解密通知数据
        decrypted_data = wechat_pay_client.decrypt_callback_data(
            nonce=resource.get("nonce"),
            ciphertext=resource.get("ciphertext"),
            associated_data=resource.get("associated_data", "")
        )

        logger.info(f"解密后的支付数据: {decrypted_data}")

        # 提取关键信息
        out_trade_no = decrypted_data.get("out_trade_no")
        transaction_id = decrypted_data.get("transaction_id")
        trade_state = decrypted_data.get("trade_state")
        success_time = decrypted_data.get("success_time")
        amount = decrypted_data.get("amount", {})
        payer = decrypted_data.get("payer", {})
        attach = decrypted_data.get("attach", "")

        # TODO: 在此处理业务逻辑
        # 1. 验证订单是否存在
        # 2. 验证订单金额是否匹配
        # 3. 更新订单状态
        # 4. 发送通知给用户等

        if trade_state == "SUCCESS":
            logger.info(f"订单 {out_trade_no} 支付成功，微信订单号: {transaction_id}")
            # 处理支付成功逻辑
        else:
            logger.warning(f"订单 {out_trade_no} 支付状态: {trade_state}")

        # 返回成功响应给微信
        return {"code": "SUCCESS", "message": "成功"}

    except Exception as e:
        logger.exception(f"处理支付回调失败: {str(e)}")
        # 返回失败响应，微信会重试
        return JSONResponse(
            status_code=500,
            content={"code": "FAIL", "message": str(e)}
        )


@app.post(
    "/api/wechat/pay/refund/notify",
    tags=["支付回调"],
    summary="退款结果通知",
    description="微信退款结果异步通知接口"
)
async def refund_notify(request: Request):
    """
    退款结果通知接口

    退款状态改变后会调用此接口通知退款结果。
    """
    try:
        body_json = await request.json()
        logger.info(f"收到退款回调通知: {body_json}")

        # 获取通知数据
        resource = body_json.get("resource", {})

        # 解密通知数据
        decrypted_data = wechat_pay_client.decrypt_callback_data(
            nonce=resource.get("nonce"),
            ciphertext=resource.get("ciphertext"),
            associated_data=resource.get("associated_data", "")
        )

        logger.info(f"解密后的退款数据: {decrypted_data}")

        # 提取关键信息
        out_trade_no = decrypted_data.get("out_trade_no")
        out_refund_no = decrypted_data.get("out_refund_no")
        refund_id = decrypted_data.get("refund_id")
        refund_status = decrypted_data.get("refund_status")

        # TODO: 在此处理业务逻辑
        # 1. 验证退款单是否存在
        # 2. 更新退款状态
        # 3. 处理退款后续逻辑

        if refund_status == "SUCCESS":
            logger.info(f"退款单 {out_refund_no} 退款成功")
        elif refund_status == "ABNORMAL":
            logger.warning(f"退款单 {out_refund_no} 退款异常")

        return {"code": "SUCCESS", "message": "成功"}

    except Exception as e:
        logger.exception(f"处理退款回调失败: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={"code": "FAIL", "message": str(e)}
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
