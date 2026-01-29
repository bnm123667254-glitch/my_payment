"""
微信支付核心工具类
实现微信支付V3版本API的签名、加密、解密等核心功能
"""
import base64
import hashlib
import json
import time
import uuid
from typing import Any, Optional

import httpx
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from config import WeChatPayConfig


class WeChatPayClient:
    """微信支付客户端"""

    def __init__(self):
        self.config = WeChatPayConfig
        self._private_key = None

    @property
    def private_key(self):
        """懒加载私钥"""
        if self._private_key is None:
            key_content = self.config.get_private_key()
            if key_content:
                self._private_key = serialization.load_pem_private_key(
                    key_content.encode(), password=None
                )
        return self._private_key

    def generate_nonce_str(self) -> str:
        """生成随机字符串"""
        return uuid.uuid4().hex

    def generate_timestamp(self) -> str:
        """生成时间戳"""
        return str(int(time.time()))

    def sign(self, message: str) -> str:
        """
        使用商户私钥对消息进行SHA256 with RSA签名
        """
        if not self.private_key:
            raise ValueError("商户私钥未配置")

        signature = self.private_key.sign(
            message.encode("utf-8"),
            padding.PKCS1v15(),
            hashes.SHA256()
        )
        return base64.b64encode(signature).decode("utf-8")

    def build_authorization_header(
        self,
        method: str,
        url_path: str,
        body: str = ""
    ) -> str:
        """
        构建Authorization请求头
        """
        timestamp = self.generate_timestamp()
        nonce_str = self.generate_nonce_str()

        # 构建签名串
        sign_message = f"{method}\n{url_path}\n{timestamp}\n{nonce_str}\n{body}\n"
        signature = self.sign(sign_message)

        # 构建Authorization值
        auth_value = (
            f'WECHATPAY2-SHA256-RSA2048 '
            f'mchid="{self.config.MCH_ID}",'
            f'nonce_str="{nonce_str}",'
            f'timestamp="{timestamp}",'
            f'serial_no="{self.config.SERIAL_NO}",'
            f'signature="{signature}"'
        )
        return auth_value

    def decrypt_callback_data(
        self,
        nonce: str,
        ciphertext: str,
        associated_data: str
    ) -> dict:
        """
        解密回调通知数据
        使用AEAD_AES_256_GCM算法解密
        """
        key = self.config.API_V3_KEY.encode("utf-8")
        nonce_bytes = nonce.encode("utf-8")
        associated_data_bytes = associated_data.encode("utf-8") if associated_data else b""
        ciphertext_bytes = base64.b64decode(ciphertext)

        aesgcm = AESGCM(key)
        plaintext = aesgcm.decrypt(nonce_bytes, ciphertext_bytes, associated_data_bytes)

        return json.loads(plaintext.decode("utf-8"))

    async def request(
        self,
        method: str,
        url_path: str,
        body: Optional[dict] = None
    ) -> dict:
        """
        发送请求到微信支付API
        """
        url = f"{self.config.BASE_URL}{url_path}"
        body_str = json.dumps(body) if body else ""

        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Authorization": self.build_authorization_header(method, url_path, body_str),
        }

        async with httpx.AsyncClient() as client:
            response = await client.request(
                method=method,
                url=url,
                headers=headers,
                content=body_str if body_str else None,
                timeout=30.0
            )

            if response.status_code in (200, 204):
                if response.content:
                    return response.json()
                return {"code": "SUCCESS"}

            # 处理错误响应
            error_data = response.json() if response.content else {}
            raise WeChatPayError(
                code=error_data.get("code", "UNKNOWN_ERROR"),
                message=error_data.get("message", "未知错误"),
                status_code=response.status_code
            )

    # ==================== 支付接口 ====================

    async def create_jsapi_order(
        self,
        out_trade_no: str,
        total_amount: int,
        description: str,
        openid: str,
        attach: str = "",
        time_expire: Optional[str] = None
    ) -> dict:
        """
        JSAPI下单（微信内H5支付、小程序支付）

        Args:
            out_trade_no: 商户订单号
            total_amount: 订单金额（单位：分）
            description: 商品描述
            openid: 用户openid
            attach: 附加数据，会在回调时原样返回
            time_expire: 订单失效时间，格式：yyyy-MM-DDTHH:mm:ss+TIMEZONE

        Returns:
            包含prepay_id的字典
        """
        body = {
            "appid": self.config.APP_ID,
            "mchid": self.config.MCH_ID,
            "description": description,
            "out_trade_no": out_trade_no,
            "notify_url": self.config.NOTIFY_URL,
            "amount": {
                "total": total_amount,
                "currency": "CNY"
            },
            "payer": {
                "openid": openid
            }
        }

        if attach:
            body["attach"] = attach
        if time_expire:
            body["time_expire"] = time_expire

        return await self.request("POST", self.config.JSAPI_ORDER_URL, body)

    async def create_native_order(
        self,
        out_trade_no: str,
        total_amount: int,
        description: str,
        attach: str = "",
        time_expire: Optional[str] = None
    ) -> dict:
        """
        Native下单（扫码支付）

        Returns:
            包含code_url（二维码链接）的字典
        """
        body = {
            "appid": self.config.APP_ID,
            "mchid": self.config.MCH_ID,
            "description": description,
            "out_trade_no": out_trade_no,
            "notify_url": self.config.NOTIFY_URL,
            "amount": {
                "total": total_amount,
                "currency": "CNY"
            }
        }

        if attach:
            body["attach"] = attach
        if time_expire:
            body["time_expire"] = time_expire

        return await self.request("POST", self.config.NATIVE_ORDER_URL, body)

    async def create_h5_order(
        self,
        out_trade_no: str,
        total_amount: int,
        description: str,
        payer_client_ip: str,
        h5_type: str = "Wap",
        attach: str = "",
        time_expire: Optional[str] = None
    ) -> dict:
        """
        H5下单（手机浏览器支付）

        Args:
            payer_client_ip: 用户的客户端IP
            h5_type: 场景类型：iOS, Android, Wap

        Returns:
            包含h5_url（支付跳转链接）的字典
        """
        body = {
            "appid": self.config.APP_ID,
            "mchid": self.config.MCH_ID,
            "description": description,
            "out_trade_no": out_trade_no,
            "notify_url": self.config.NOTIFY_URL,
            "amount": {
                "total": total_amount,
                "currency": "CNY"
            },
            "scene_info": {
                "payer_client_ip": payer_client_ip,
                "h5_info": {
                    "type": h5_type
                }
            }
        }

        if attach:
            body["attach"] = attach
        if time_expire:
            body["time_expire"] = time_expire

        return await self.request("POST", self.config.H5_ORDER_URL, body)

    async def create_app_order(
        self,
        out_trade_no: str,
        total_amount: int,
        description: str,
        attach: str = "",
        time_expire: Optional[str] = None
    ) -> dict:
        """
        APP下单

        Returns:
            包含prepay_id的字典
        """
        body = {
            "appid": self.config.APP_ID,
            "mchid": self.config.MCH_ID,
            "description": description,
            "out_trade_no": out_trade_no,
            "notify_url": self.config.NOTIFY_URL,
            "amount": {
                "total": total_amount,
                "currency": "CNY"
            }
        }

        if attach:
            body["attach"] = attach
        if time_expire:
            body["time_expire"] = time_expire

        return await self.request("POST", self.config.APP_ORDER_URL, body)

    def generate_jsapi_params(self, prepay_id: str) -> dict:
        """
        生成JSAPI调起支付所需参数

        Args:
            prepay_id: 预支付交易会话标识

        Returns:
            前端调起支付所需的参数
        """
        timestamp = self.generate_timestamp()
        nonce_str = self.generate_nonce_str()
        package = f"prepay_id={prepay_id}"

        # 构建签名串
        sign_message = f"{self.config.APP_ID}\n{timestamp}\n{nonce_str}\n{package}\n"
        pay_sign = self.sign(sign_message)

        return {
            "appId": self.config.APP_ID,
            "timeStamp": timestamp,
            "nonceStr": nonce_str,
            "package": package,
            "signType": "RSA",
            "paySign": pay_sign
        }

    def generate_app_params(self, prepay_id: str) -> dict:
        """
        生成APP调起支付所需参数

        Args:
            prepay_id: 预支付交易会话标识

        Returns:
            APP调起支付所需的参数
        """
        timestamp = self.generate_timestamp()
        nonce_str = self.generate_nonce_str()

        # APP签名串格式与JSAPI不同
        sign_message = f"{self.config.APP_ID}\n{timestamp}\n{nonce_str}\n{prepay_id}\n"
        sign = self.sign(sign_message)

        return {
            "appid": self.config.APP_ID,
            "partnerid": self.config.MCH_ID,
            "prepayid": prepay_id,
            "package": "Sign=WXPay",
            "noncestr": nonce_str,
            "timestamp": timestamp,
            "sign": sign
        }

    # ==================== 订单管理接口 ====================

    async def query_order(self, out_trade_no: str) -> dict:
        """
        查询订单

        Args:
            out_trade_no: 商户订单号

        Returns:
            订单详情
        """
        url_path = self.config.QUERY_ORDER_URL.format(out_trade_no=out_trade_no)
        url_path = f"{url_path}?mchid={self.config.MCH_ID}"
        return await self.request("GET", url_path)

    async def close_order(self, out_trade_no: str) -> dict:
        """
        关闭订单

        Args:
            out_trade_no: 商户订单号
        """
        url_path = self.config.CLOSE_ORDER_URL.format(out_trade_no=out_trade_no)
        body = {"mchid": self.config.MCH_ID}
        return await self.request("POST", url_path, body)

    # ==================== 退款接口 ====================

    async def create_refund(
        self,
        out_trade_no: str,
        out_refund_no: str,
        refund_amount: int,
        total_amount: int,
        reason: str = "",
        notify_url: Optional[str] = None
    ) -> dict:
        """
        申请退款

        Args:
            out_trade_no: 原商户订单号
            out_refund_no: 商户退款单号
            refund_amount: 退款金额（单位：分）
            total_amount: 原订单金额（单位：分）
            reason: 退款原因
            notify_url: 退款回调地址（可选）

        Returns:
            退款申请结果
        """
        body = {
            "out_trade_no": out_trade_no,
            "out_refund_no": out_refund_no,
            "amount": {
                "refund": refund_amount,
                "total": total_amount,
                "currency": "CNY"
            }
        }

        if reason:
            body["reason"] = reason
        if notify_url:
            body["notify_url"] = notify_url

        return await self.request("POST", self.config.REFUND_URL, body)

    async def query_refund(self, out_refund_no: str) -> dict:
        """
        查询退款

        Args:
            out_refund_no: 商户退款单号

        Returns:
            退款详情
        """
        url_path = self.config.QUERY_REFUND_URL.format(out_refund_no=out_refund_no)
        return await self.request("GET", url_path)


class WeChatPayError(Exception):
    """微信支付异常"""

    def __init__(self, code: str, message: str, status_code: int = 0):
        self.code = code
        self.message = message
        self.status_code = status_code
        super().__init__(f"[{code}] {message}")


# 创建全局客户端实例
wechat_pay_client = WeChatPayClient()
