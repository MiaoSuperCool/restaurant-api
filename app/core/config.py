"""配置：一个 Settings 类 + 按环境叠加的 env 文件。

对照你 Flask 里的写法：

    class BaseConfig:        # 通用
    class DevelopmentConfig(BaseConfig):   # 覆盖
    class ProductionConfig(BaseConfig):    # 覆盖

FastAPI 的等价物不是「三个类」，而是「三份环境变量」：

    .env           通用（相当于 BaseConfig）
    .env.dev       开发覆盖（相当于 DevelopmentConfig）
    .env.prod      生产覆盖（相当于 ProductionConfig）
    ENV=prod 决定叠哪一份

读取优先级（从高到低）：
    1. 进程环境变量（Docker / 云平台 / PowerShell 里 export 的）
    2. .env.{ENV}   ← 后加载的赢
    3. .env         ← 先加载的
    4. 类里的默认值
"""
import os
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# parents[2] = restaurant-api/（本文件在 app/core/config.py）
BASE_DIR = Path(__file__).resolve().parents[2]


def env_files() -> tuple[Path, ...]:
    """通用 .env，再叠一层 .env.{ENV}。

    注意：ENV 只能来自真实进程环境变量，不能写在 .env 里。
    写在 .env 里就成了「靠文件内容决定读哪个文件」的鸡生蛋问题——
    程序读 .env 时已经选好文件了，再改 ENV 不会重新选。

    PowerShell:  $env:ENV="prod"; uvicorn app.main:app
    bash:        ENV=prod uvicorn app.main:app
    """
    env = os.getenv("ENV", "dev").strip().lower()
    return (BASE_DIR / ".env", BASE_DIR / f".env.{env}")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file_encoding="utf-8",
        extra="ignore",          # 环境里有多余变量（PATH、VIRTUAL_ENV）不报错
        case_sensitive=False,    # DATABASE_URL 和 database_url 等价
    )

    app_name: str = "FastAPI 学习项目"
    env: str = "dev"
    debug: bool = True
    api_v1_prefix: str = "/api/v1"

    # 默认 SQLite，零依赖即可跑通。换 PostgreSQL 时只改 env 文件。
    database_url: str = f"sqlite:///{(BASE_DIR / 'data' / 'dev.db').as_posix()}"
    # 认证
    secret_key: str = 'dev-only-secret-change-me'
    token_expire_seconds: int = 7*24*3600

    @property
    def is_prod(self) -> bool:
        """环境差异用这个判断，不要用 if env == 'prod' 散落在各处。"""
        return self.env.lower() in {"prod", "production"}


# 全局单例：任何地方 from app.core.config import settings 即可
settings = Settings(_env_file=env_files())
