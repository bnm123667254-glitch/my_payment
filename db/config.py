"""
数据库配置模块
- Docker容器: refly_db
- 数据库: refly
- Schema: ry_vue (master数据源)
"""

import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass
class DatabaseConfig:
    """数据库配置"""
    host: str = os.getenv("DB_HOST", "localhost")
    port: int = int(os.getenv("DB_PORT", "35432"))
    database: str = os.getenv("DB_NAME", "refly")
    schema: str = os.getenv("DB_SCHEMA", "ry_vue")
    username: str = os.getenv("DB_USER", "ruoyi")
    password: str = os.getenv("DB_PASSWORD", "ruoyi123")

    # 连接池配置
    pool_size: int = int(os.getenv("DB_POOL_SIZE", "5"))
    max_overflow: int = int(os.getenv("DB_MAX_OVERFLOW", "10"))
    pool_timeout: int = int(os.getenv("DB_POOL_TIMEOUT", "30"))
    pool_recycle: int = int(os.getenv("DB_POOL_RECYCLE", "1800"))

    @property
    def async_url(self) -> str:
        """异步数据库连接URL"""
        return f"postgresql+asyncpg://{self.username}:{self.password}@{self.host}:{self.port}/{self.database}"

    @property
    def sync_url(self) -> str:
        """同步数据库连接URL (用于迁移等)"""
        return f"postgresql://{self.username}:{self.password}@{self.host}:{self.port}/{self.database}"


# 全局配置实例
db_config = DatabaseConfig()
