"""应用入口。对照 backend/app/__init__.py 的 create_app()。

FastAPI 里没有「应用工厂」的硬性要求，但保留工厂函数是对的：
测试要用不同配置建实例，直接模块级 app = FastAPI() 会把自己写死。
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app import models  # noqa: F401  导入模型，让 Base.metadata 认识所有表
from app.api.v1.router import api_router
from app.core.config import settings
from app.core.errors import AppError, HTTP_STATUS_TO_CODE
from app.core.response import fail
from app.db.base import Base
from app.db.session import engine

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 开发期用 create_all 快速起步；阶段 1 的练习是换成 alembic 迁移。
    Base.metadata.create_all(bind=engine)
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        lifespan=lifespan,
        # 生产环境关掉文档：不给外部留下接口清单
        docs_url=None if settings.is_prod else "/docs",
        redoc_url=None if settings.is_prod else "/redoc",
    )

    # ---------- 全局异常处理：领域异常 → HTTP ----------
    # 这一步是「service 不认识 fastapi」的前提。
    @app.exception_handler(AppError)
    async def handle_app_error(request: Request, exc: AppError):
        return JSONResponse(
            status_code=exc.status_code,
            content=fail(exc.message, code=exc.code).model_dump(),
        )

    # 路由不存在（404）、方法不允许（405）这类框架级错误，也收进统一信封
    @app.exception_handler(StarletteHTTPException)
    async def handle_http_exception(request: Request, exc: StarletteHTTPException):
        # 坑：Starlette 的 HTTPException 只有 .detail，没有 .message。
        # 写成 exc.message，这个 handler 自己会抛 AttributeError，最终变成 500。
        detail = exc.detail if isinstance(exc.detail, str) else "请求无法处理"
        return JSONResponse(
            status_code=exc.status_code,
            content=fail(
                detail,
                code=HTTP_STATUS_TO_CODE.get(exc.status_code, "http_error"),
            ).model_dump(),
            headers=exc.headers,
        )

    # 参数校验失败（Pydantic）也统一成同一套信封，前端不用写两套解析
    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(request: Request, exc: RequestValidationError):
        first = exc.errors()[0] if exc.errors() else {}
        msg = f"参数不合法：{'.'.join(str(x) for x in first.get('loc', []))} {first.get('msg', '')}"
        return JSONResponse(
            status_code=422,
            content=fail(msg.strip(), code="validation_error").model_dump(),
        )

    # 兜底：任何没预料到的异常都记日志，对外只给一句话，不泄露堆栈
    @app.exception_handler(Exception)
    async def handle_unexpected(request: Request, exc: Exception):
        logger.exception("未处理异常: %s %s", request.method, request.url.path)
        return JSONResponse(
            status_code=500,
            content=fail("服务器内部错误", code="internal_error").model_dump(),
        )

    app.include_router(api_router, prefix=settings.api_v1_prefix)
    return app


app = create_app()
