"""
微信支付配置文件
请将以下配置替换为您的实际微信支付商户信息
"""
import os
from pathlib import Path

from dotenv import load_dotenv

# 加载 .env 文件
load_dotenv()


class WeChatPayConfig:
    """微信支付配置类"""

    # 微信支付基础配置
    APP_ID = os.getenv("WECHAT_APP_ID", "your_app_id")  # 微信公众号/小程序 AppID
    MCH_ID = os.getenv("WECHAT_MCH_ID", "your_mch_id")  # 微信支付商户号

    # API v3 密钥（推荐使用v3版本）
    API_V3_KEY = os.getenv("WECHAT_API_V3_KEY", "your_api_v3_key")  # 32字节密钥

    # 商户证书序列号
    SERIAL_NO = os.getenv("WECHAT_SERIAL_NO", "your_serial_no")

    # 证书路径
    CERT_DIR = Path(__file__).parent / "certs"
    PRIVATE_KEY_PATH = CERT_DIR / "apiclient_key.pem"  # 商户私钥
    CERT_PATH = CERT_DIR / "apiclient_cert.pem"  # 商户证书

    # 支付回调地址（需要公网可访问的HTTPS地址）
    NOTIFY_URL = os.getenv("WECHAT_NOTIFY_URL", "https://your-domain.com/api/wechat/pay/notify")

    # 微信支付API地址
    BASE_URL = "https://api.mch.weixin.qq.com"

    # 各接口路径
    JSAPI_ORDER_URL = "/v3/pay/transactions/jsapi"  # JSAPI下单
    NATIVE_ORDER_URL = "/v3/pay/transactions/native"  # Native下单（扫码支付）
    H5_ORDER_URL = "/v3/pay/transactions/h5"  # H5下单
    APP_ORDER_URL = "/v3/pay/transactions/app"  # APP下单
    QUERY_ORDER_URL = "/v3/pay/transactions/out-trade-no/{out_trade_no}"  # 查询订单
    CLOSE_ORDER_URL = "/v3/pay/transactions/out-trade-no/{out_trade_no}/close"  # 关闭订单
    REFUND_URL = "/v3/refund/domestic/refunds"  # 申请退款
    QUERY_REFUND_URL = "/v3/refund/domestic/refunds/{out_refund_no}"  # 查询退款

    @classmethod
    def get_private_key(cls) -> str:
        """读取商户私钥"""
        if cls.PRIVATE_KEY_PATH.exists():
            return cls.PRIVATE_KEY_PATH.read_text()
        return ""

    @classmethod
    def get_cert(cls) -> str:
        """读取商户证书"""
        if cls.CERT_PATH.exists():
            return cls.CERT_PATH.read_text()
        return ""
