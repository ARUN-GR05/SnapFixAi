import os
import tempfile

os.environ["JWT_SECRET"] = "test-secret-that-is-at-least-32-bytes-long"
os.environ["OPENAI_API_KEY"] = ""
os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/test.db"

from config import config

config.JWT_SECRET = os.environ["JWT_SECRET"]
config.OPENAI_API_KEY = ""
config.DATABASE_URL = os.environ["DATABASE_URL"]

from fastapi.testclient import TestClient
from main import app


def test_end_to_end():
    with TestClient(app) as c:
        creds = {"email": "demo@example.com", "password": "password123"}
        token = c.post("/api/auth/register", json=creds).json()["access_token"]
        assert c.post("/api/auth/login", json=creds).status_code == 200
        h = {"Authorization": f"Bearer {token}"}

        r = c.post("/api/diagnose", data={"text": "Error E21, serial WM-1001, will not drain"}, headers=h).json()
        assert r["tools"]["part"]["part"] == "Drain pump"
        assert r["tools"]["part"]["price_inr"] == 1450
        assert r["tools"]["warranty"]["active"] is True
        assert r["tools"]["warranty"]["expires_on"]

        r = c.post("/api/diagnose", data={"text": "Error E11, serial WM-2002, does not fill"}, headers=h).json()
        assert r["tools"]["part"]["part"] == "Water fill solenoid valve"
        assert r["tools"]["warranty"]["active"] is False

        r = c.post("/api/diagnose", data={"text": "I see smoke"}, headers=h).json()
        assert r["urgency"] == "Critical"
        assert c.get("/api/tickets", headers=h).json() == []  # never auto-created

        assert c.post("/api/tickets", json={"summary": "Smoke", "urgency": "Critical"}, headers=h).status_code == 201
        tickets = c.get("/api/tickets", headers=h).json()
        assert len(tickets) == 1
        assert tickets[0]["created_at"].endswith(("Z", "+00:00"))


def test_requires_auth():
    with TestClient(app) as c:
        assert c.get("/api/tickets").status_code in (401, 403)


def test_grade_documents_filters_concurrently(monkeypatch):
    import asyncio
    from types import SimpleNamespace
    from agent import nodes

    class FakeLLM:
        async def ainvoke(self, _prompt: str):
            return SimpleNamespace(content="1, 3")

    monkeypatch.setattr(nodes, "chat_model", lambda **_kwargs: FakeLLM())
    out = asyncio.run(
        nodes.grade_documents(
            {
                "query": "machine drains slowly",
                "docs": [{"text": "keep 1"}, {"text": "drop 2"}, {"text": "keep 3"}],
                "trace": [],
            }
        )
    )
    assert [d["text"] for d in out["docs"]] == ["keep 1", "keep 3"]
    assert out["relevant"] is True
    assert out["trace"][-1] == "graded: 2 relevant"


def test_grade_documents_fast_path_on_error_code(monkeypatch):
    import asyncio
    from agent import nodes

    def should_not_call_llm(**_kwargs):
        raise AssertionError("LLM grading should be skipped when error code matches retrieved chunks")

    monkeypatch.setattr(nodes, "chat_model", should_not_call_llm)
    out = asyncio.run(
        nodes.grade_documents(
            {
                "query": "Error E21",
                "error_code": "E21",
                "docs": [{"text": "E21 difficulty draining"}, {"text": "Door lock check"}],
                "trace": [],
            }
        )
    )
    assert [d["text"] for d in out["docs"]] == ["E21 difficulty draining"]
    assert out["relevant"] is True


def test_llm_client_uses_bounded_timeouts(monkeypatch):
    from config import config
    from services.llm_client import chat_model, embedding_model

    monkeypatch.setattr(config, "OPENAI_API_KEY", "sk-test-dummy")
    monkeypatch.setattr(config, "OPENAI_BASE_URL", "https://example.invalid/v1")
    monkeypatch.setattr(config, "CHAT_MODEL", "demo-chat")
    monkeypatch.setattr(config, "EMBEDDING_MODEL", "demo-embed")
    c = chat_model()
    e = embedding_model()
    assert c.request_timeout == 15 or getattr(c, "timeout", None) == 15
    assert c.max_retries == 1
    assert e.max_retries == 1
