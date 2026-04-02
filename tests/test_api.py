"""FastAPI 路由测试：在导入 app 前注入假 chat_service，避免加载 LangChain / Neo4j。"""
import importlib
import sys
import types
from unittest.mock import MagicMock

import pytest
from starlette.testclient import TestClient


@pytest.fixture
def client():
    mock_svc = MagicMock()

    def fake_chat(user_query, session_id):
        yield "流式"
        yield "回复"

    mock_svc.chat = fake_chat

    fake_mod = types.ModuleType("chat_service")
    fake_mod.ChatService = MagicMock(return_value=mock_svc)
    sys.modules["chat_service"] = fake_mod

    for key in list(sys.modules):
        if key == "app" or key.startswith("app."):
            del sys.modules[key]

    app_module = importlib.import_module("app")
    importlib.reload(app_module)
    try:
        yield TestClient(app_module.app)
    finally:
        sys.modules.pop("chat_service", None)
        for key in list(sys.modules):
            if key == "app" or key.startswith("app."):
                del sys.modules[key]


def test_root_redirects_to_static(client):
    r = client.get("/", follow_redirects=False)
    assert r.status_code == 307
    assert "/static/index.html" in r.headers.get("location", "")


def test_chat_post_streams_and_session(client):
    r = client.post("/chat", json={"message": "你好"})
    assert r.status_code == 200
    assert r.headers.get("content-type", "").startswith("text/plain")
    body = r.text
    assert "流式" in body
    assert "回复" in body

    r2 = client.post("/chat", json={"message": "第二句"})
    assert r2.status_code == 200


def test_chat_requires_json_body(client):
    r = client.post("/chat", data="not json")
    assert r.status_code == 422
