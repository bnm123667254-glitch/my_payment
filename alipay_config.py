"""
支付宝支付配置文件
"""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


class AlipayConfig:
    """支付宝支付配置类"""

    # 支付宝应用配置
    APP_ID = os.getenv("ALIPAY_APP_ID", "your_app_id")  # 应用ID

    # 证书路径
    CERT_DIR = Path(__file__).parent / "certs"
    APP_PRIVATE_KEY_PATH = CERT_DIR / "alipay_app_private_key.pem"  # 应用私钥
    ALIPAY_PUBLIC_KEY_PATH = CERT_DIR / "alipay_public_key.pem"  # 支付宝公钥

    # 证书模式（推荐）
    APP_PUBLIC_KEY_CERT_PATH = CERT_DIR / "appCertPublicKey.crt"  # 应用公钥证书
    ALIPAY_PUBLIC_KEY_CERT_PATH = CERT_DIR / "alipayCertPublicKey_RSA2.crt"  # 支付宝公钥证书
    ALIPAY_ROOT_CERT_PATH = CERT_DIR / "alipayRootCert.crt"  # 支付宝根证书

    # 回调地址
    NOTIFY_URL = os.getenv("ALIPAY_NOTIFY_URL", "https://your-domain.com/api/alipay/notify")
    RETURN_URL = os.getenv("ALIPAY_RETURN_URL", "https://your-domain.com/pay/result")

    # 支付宝网关
    GATEWAY = os.getenv("ALIPAY_GATEWAY", "https://openapi.alipay.com/gateway.do")
    # 沙箱环境网关
    SANDBOX_GATEWAY = "https://openapi-sandbox.dl.alipaydev.com/gateway.do"

    # 是否使用沙箱环境
    USE_SANDBOX = os.getenv("ALIPAY_USE_SANDBOX", "false").lower() == "true"

    # 签名类型
    SIGN_TYPE = "RSA2"

    # 字符编码
    CHARSET = "utf-8"

    @classmethod
    def get_gateway(cls) -> str:
        """获取网关地址"""
        return cls.SANDBOX_GATEWAY if cls.USE_SANDBOX else cls.GATEWAY

    @classmethod
    def get_private_key(cls) -> str:
        """读取应用私钥"""
        if cls.APP_PRIVATE_KEY_PATH.exists():
            content = cls.APP_PRIVATE_KEY_PATH.read_text().strip()
            # 处理带头尾的格式
            if "-----BEGIN" in content:
                return content
            # 纯密钥内容，添加头尾
            return f"-----BEGIN RSA PRIVATE KEY-----\n{content}\n-----END RSA PRIVATE KEY-----"
        return ""

    @classmethod
    def get_alipay_public_key(cls) -> str:
        """读取支付宝公钥"""
        if cls.ALIPAY_PUBLIC_KEY_PATH.exists():
            content = cls.ALIPAY_PUBLIC_KEY_PATH.read_text().strip()
            if "-----BEGIN" in content:
                return content
            return f"-----BEGIN PUBLIC KEY-----\n{content}\n-----END PUBLIC KEY-----"
        return ""
