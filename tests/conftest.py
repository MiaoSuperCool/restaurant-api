"""pytest 夹具。对照 backend/tests/conftest.py。

两个关键点：
    1. 用内存 SQLite + StaticPool，每个测试独立起表、跑完清库
    2. dependency_overrides 把 get_db 换成测试会话 —— 这就是依赖注入白送的能力
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.session import get_db
from app.main import app

test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=test_engine, autoflush=False, expire_on_commit=False)


@pytest.fixture(autouse=True)
def _fresh_tables():
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def client():
    # 这里的override_get_db和session文件里的get_db方法的职责是一样的
    # 都是建会话，yield，用完close，仔细看它们的结构都是一样的，只不过
    # 这里的是用于测试环境，那一个用于生产，开关就是那行 dependency_overrides[...]
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
