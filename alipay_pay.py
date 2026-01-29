"""
支付宝支付核心工具类
实现支付宝开放平台API的签名、验签等核心功能
"""
import base64
import json
import urllib.parse
from datetime import datetime
from typing import Any, Optional

import httpx
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

from alipay_config import AlipayConfig


class AlipayClient:
    """支付宝支付客户端"""

    def __init__(self):
        self.config = AlipayConfig
        self._private_key = None
        self._public_key = None

    @property
    def private_key(self):
        """懒加载应用私钥"""
        if self._private_key is None:
            key_content = self.config.get_private_key()
            if key_content:
                self._private_key = serialization.load_pem_private_key(
                    key_content.encode(), password=None
                )
        return self._private_key

    @property
    def alipay_public_key(self):
        """懒加载支付宝公钥"""
        if self._public_key is None:
            key_content = self.config.get_alipay_public_key()
            if key_content:
                self._public_key = serialization.load_pem_public_key(
                    key_content.encode()
                )
        return self._public_key

    def _get_common_params(self, method: str) -> dict:
        """获取公共请求参数"""
        return {
            "app_id": self.config.APP_ID,
            "method": method,
            "format": "JSON",
            "charset": self.config.CHARSET,
            "sign_type": self.config.SIGN_TYPE,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "version": "1.0",
        }

    def _sign(self, params: dict) -> str:
        """
        对参数进行RSA2签名
        """
        if not self.private_key:
            raise ValueError("应用私钥未配置")

        # 按字典序排序并拼接
        sorted_params = sorted(params.items())
        sign_content = "&".join(f"{k}={v}" for k, v in sorted_params if v)

        # RSA2签名
        signature = self.private_key.sign(
            sign_content.encode("utf-8"),
            padding.PKCS1v15(),
            hashes.SHA256()
        )
        return base64.b64encode(signature).decode("utf-8")

    def verify_sign(self, params: dict) -> bool:
        """
        验证支付宝返回的签名
        """
        if not self.alipay_public_key:
            raise ValueError("支付宝公钥未配置")

        sign = params.pop("sign", None)
        sign_type = params.pop("sign_type", None)

        if not sign:
            return False

        # 按字典序排序并拼接
        sorted_params = sorted(params.items())
        sign_content = "&".join(f"{k}={v}" for k, v in sorted_params if v)

        try:
            self.alipay_public_key.verify(
                base64.b64decode(sign),
                sign_content.encode("utf-8"),
                padding.PKCS1v15(),
                hashes.SHA256()
            )
            return True
        except Exception:
            return False

    async def _request(self, method: str, biz_content: dict, notify_url: str = None) -> dict:
        """
        发送请求到支付宝网关
        """
        params = self._get_common_params(method)
        params["biz_content"] = json.dumps(biz_content, ensure_ascii=False)

        if notify_url:
            params["notify_url"] = notify_url

        # 签名
        params["sign"] = self._sign(params)

        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.config.get_gateway(),
                data=params,
                timeout=30.0
            )

            result = response.json()

            # 解析响应（响应key格式：method.replace(".", "_") + "_response"）
            response_key = method.replace(".", "_") + "_response"
            if response_key in result:
                resp_data = result[response_key]
                if resp_data.get("code") == "10000":
                    return resp_data
                raise AlipayError(
                    code=resp_data.get("code", "UNKNOWN"),
                    message=resp_data.get("msg", "") + " " + resp_data.get("sub_msg", "")
                )

            raise AlipayError(code="RESPONSE_ERROR", message="响应格式错误")

    # ==================== 支付接口 ====================

    async def create_trade_page_pay(
        self,
        out_trade_no: str,
        total_amount: str,
        subject: str,
        body: str = "",
        return_url: str = None,
        notify_url: str = None
    ) -> str:
        """
        电脑网站支付（PC网页支付）

        Args:
            out_trade_no: 商户订单号
            total_amount: 订单金额（单位：元，如 "0.01"）
            subject: 订单标题
            body: 订单描述
            return_url: 支付完成后跳转地址
            notify_url: 异步通知地址

        Returns:
            支付页面的完整URL（前端直接跳转）
        """
        biz_content = {
            "out_trade_no": out_trade_no,
            "total_amount": total_amount,
            "subject": subject,
            "product_code": "FAST_INSTANT_TRADE_PAY"
        }
        if body:
            biz_content["body"] = body

        params = self._get_common_params("alipay.trade.page.pay")
        params["biz_content"] = json.dumps(biz_content, ensure_ascii=False)
        params["notify_url"] = notify_url or self.config.NOTIFY_URL
        params["return_url"] = return_url or self.config.RETURN_URL

        # 签名
        params["sign"] = self._sign(params)

        # 构建完整URL
        query_string = urllib.parse.urlencode(params)
        return f"{self.config.get_gateway()}?{query_string}"

    async def create_trade_wap_pay(
        self,
        out_trade_no: str,
        total_amount: str,
        subject: str,
        body: str = "",
        quit_url: str = "",
        return_url: str = None,
        notify_url: str = None
    ) -> str:
        """
        手机网站支付（H5支付）

        Args:
            out_trade_no: 商户订单号
            total_amount: 订单金额（单位：元）
            subject: 订单标题
            body: 订单描述
            quit_url: 用户付款中途退出返回商户网站的地址
            return_url: 支付完成后跳转地址
            notify_url: 异步通知地址

        Returns:
            支付页面的完整URL
        """
        biz_content = {
            "out_trade_no": out_trade_no,
            "total_amount": total_amount,
            "subject": subject,
            "product_code": "QUICK_WAP_WAY"
        }
        if body:
            biz_content["body"] = body
        if quit_url:
            biz_content["quit_url"] = quit_url

        params = self._get_common_params("alipay.trade.wap.pay")
        params["biz_content"] = json.dumps(biz_content, ensure_ascii=False)
        params["notify_url"] = notify_url or self.config.NOTIFY_URL
        params["return_url"] = return_url or self.config.RETURN_URL

        params["sign"] = self._sign(params)

        query_string = urllib.parse.urlencode(params)
        return f"{self.config.get_gateway()}?{query_string}"

    async def create_trade_app_pay(
        self,
        out_trade_no: str,
        total_amount: str,
        subject: str,
        body: str = "",
        notify_url: str = None
    ) -> str:
        """
        APP支付

        Args:
            out_trade_no: 商户订单号
            total_amount: 订单金额（单位：元）
            subject: 订单标题
            body: 订单描述
            notify_url: 异步通知地址

        Returns:
            APP调起支付所需的orderString
        """
        biz_content = {
            "out_trade_no": out_trade_no,
            "total_amount": total_amount,
            "subject": subject,
            "product_code": "QUICK_MSECURITY_PAY"
        }
        if body:
            biz_content["body"] = body

        params = self._get_common_params("alipay.trade.app.pay")
        params["biz_content"] = json.dumps(biz_content, ensure_ascii=False)
        params["notify_url"] = notify_url or self.config.NOTIFY_URL

        params["sign"] = self._sign(params)

        # 返回orderString供APP调用
        return urllib.parse.urlencode(params)

    async def create_trade_precreate(
        self,
        out_trade_no: str,
        total_amount: str,
        subject: str,
        body: str = "",
        notify_url: str = None
    ) -> dict:
        """
        当面付-扫码支付（预创建订单）

        Args:
            out_trade_no: 商户订单号
            total_amount: 订单金额（单位：元）
            subject: 订单标题
            body: 订单描述
            notify_url: 异步通知地址

        Returns:
            包含qr_code（二维码内容）的字典
        """
        biz_content = {
            "out_trade_no": out_trade_no,
            "total_amount": total_amount,
            "subject": subject
        }
        if body:
            biz_content["body"] = body

        return await self._request(
            "alipay.trade.precreate",
            biz_content,
            notify_url or self.config.NOTIFY_URL
        )

    # ==================== 订单管理接口 ====================

    async def query_trade(self, out_trade_no: str = None, trade_no: str = None) -> dict:
        """
        查询订单

        Args:
            out_trade_no: 商户订单号（与trade_no二选一）
            trade_no: 支付宝交易号

        Returns:
            订单详情
        """
        biz_content = {}
        if out_trade_no:
            biz_content["out_trade_no"] = out_trade_no
        if trade_no:
            biz_content["trade_no"] = trade_no

        return await self._request("alipay.trade.query", biz_content)

    async def close_trade(self, out_trade_no: str = None, trade_no: str = None) -> dict:
        """
        关闭订单

        Args:
            out_trade_no: 商户订单号（与trade_no二选一）
            trade_no: 支付宝交易号

        Returns:
            关闭结果
        """
        biz_content = {}
        if out_trade_no:
            biz_content["out_trade_no"] = out_trade_no
        if trade_no:
            biz_content["trade_no"] = trade_no

        return await self._request("alipay.trade.close", biz_content)

    # ==================== 退款接口 ====================

    async def trade_refund(
        self,
        refund_amount: str,
        out_trade_no: str = None,
        trade_no: str = None,
        out_request_no: str = None,
        refund_reason: str = ""
    ) -> dict:
        """
        申请退款

        Args:
            refund_amount: 退款金额（单位：元）
            out_trade_no: 商户订单号
            trade_no: 支付宝交易号
            out_request_no: 退款请求号（部分退款时必填，用于区分多次退款）
            refund_reason: 退款原因

        Returns:
            退款结果
        """
        biz_content = {
            "refund_amount": refund_amount
        }
        if out_trade_no:
            biz_content["out_trade_no"] = out_trade_no
        if trade_no:
            biz_content["trade_no"] = trade_no
        if out_request_no:
            biz_content["out_request_no"] = out_request_no
        if refund_reason:
            biz_content["refund_reason"] = refund_reason

        return await self._request("alipay.trade.refund", biz_content)

    async def query_refund(
        self,
        out_request_no: str,
        out_trade_no: str = None,
        trade_no: str = None
    ) -> dict:
        """
        查询退款

        Args:
            out_request_no: 退款请求号
            out_trade_no: 商户订单号
            trade_no: 支付宝交易号

        Returns:
            退款详情
        """
        biz_content = {
            "out_request_no": out_request_no
        }
        if out_trade_no:
            biz_content["out_trade_no"] = out_trade_no
        if trade_no:
            biz_content["trade_no"] = trade_no

        return await self._request("alipay.trade.fastpay.refund.query", biz_content)


class AlipayError(Exception):
    """支付宝异常"""

    def __init__(self, code: str, message: str):
        self.code = code
        self.message = message
        super().__init__(f"[{code}] {message}")


# 创建全局客户端实例
alipay_client = AlipayClient()
