"""框架级错误的信封测试：路由不存在、方法不允许、未处理异常。

这三个用例的价值在于：它们验证的是「错误形状」，而不是某个业务功能。
只要信封格式变了（比如有人把手写 dict 换回 FastAPI 默认的 {"detail": ...}），
这里立刻红。
"""


def test_unknown_route_returns_envelope(client):
    r = client.get("/api/v1/definitely-not-here")
    assert r.status_code == 404
    body = r.json()
    assert body["success"] is False
    assert body["code"] == "not_found"
    assert "data" in body


def test_method_not_allowed_returns_envelope(client):
    # /api/v1/stores 只声明了 GET / POST，DELETE 应该 405 而不是 404
    r = client.delete("/api/v1/stores")
    assert r.status_code == 405
    assert r.json()["code"] == "method_not_allowed"


def test_root_not_found_is_json_not_html(client):
    r = client.get("/some/spa/route")
    assert r.status_code == 404
    assert r.headers["content-type"].startswith("application/json")
