import os
import tempfile

os.environ.setdefault("JWT_SECRET", "test-secret-that-is-at-least-32-bytes-long")
os.environ.setdefault("OPENAI_API_KEY", "")
os.environ.setdefault("DATABASE_URL", f"sqlite:///{tempfile.mkdtemp()}/test_hardening.db")

from config import config

config.JWT_SECRET = os.environ["JWT_SECRET"]
config.OPENAI_API_KEY = ""

from fastapi.testclient import TestClient
import httpx
from openai import APITimeoutError, AuthenticationError
from pypdf.errors import PdfReadError
from auth.security import LOGIN_MAX_ATTEMPTS, reset_login_rate_limit
from main import app


def _register_and_headers(client: TestClient, email: str, password: str = "password123") -> dict[str, str]:
    resp = client.post("/api/auth/register", json={"email": email, "password": password})
    if resp.status_code == 409:
        resp = client.post("/api/auth/login", json={"email": email, "password": password})
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_manual_upload_requires_admin(monkeypatch):
    reset_login_rate_limit()
    try:
        with TestClient(app) as c:
            monkeypatch.setattr(config, "ADMIN_EMAILS", "admin@example.com")
            monkeypatch.setattr(config, "OPENAI_API_KEY", "sk-test-fake")

            user_headers = _register_and_headers(c, "regular@example.com")
            denied = c.post(
                "/api/manuals/upload",
                files={"file": ("manual.pdf", b"%PDF-1.4 demo", "application/pdf")},
                headers=user_headers,
            )
            assert denied.status_code == 403
            assert "Admin" in denied.json()["detail"]

            admin_headers = _register_and_headers(c, "admin@example.com")
            monkeypatch.setattr("api.manuals.ingest_pdf", lambda data, name: 3)
            allowed = c.post(
                "/api/manuals/upload",
                files={"file": ("manual.pdf", b"%PDF-1.4 demo", "application/pdf")},
                headers=admin_headers,
            )
            assert allowed.status_code == 200
            assert allowed.json() == {"chunks": 3}

            def bad_pdf(_data, _name):
                raise PdfReadError("corrupt")

            monkeypatch.setattr("api.manuals.ingest_pdf", bad_pdf)
            corrupt = c.post(
                "/api/manuals/upload",
                files={"file": ("bad.pdf", b"%PDF-1.4 corrupt", "application/pdf")},
                headers=admin_headers,
            )
            assert corrupt.status_code == 422
    finally:
        reset_login_rate_limit()


def test_login_rate_limit():
    reset_login_rate_limit()
    try:
        with TestClient(app) as c:
            for _ in range(LOGIN_MAX_ATTEMPTS):
                resp = c.post("/api/auth/login", json={"email": "nobody@example.com", "password": "wrongpassword"})
                assert resp.status_code == 401

            blocked = c.post("/api/auth/login", json={"email": "nobody@example.com", "password": "wrongpassword"})
            assert blocked.status_code == 429
            assert "Too many login attempts" in blocked.json()["detail"]
    finally:
        reset_login_rate_limit()


def test_provider_errors_return_friendly_status(monkeypatch):
    reset_login_rate_limit()
    try:
        with TestClient(app) as c:
            headers = _register_and_headers(c, "errors@example.com")

            async def fail_auth(_state):
                req = httpx.Request("POST", "https://example.com/v1/chat/completions")
                resp = httpx.Response(401, request=req)
                raise AuthenticationError("Invalid key sk-secret-123", response=resp, body=None)

            monkeypatch.setattr("api.diagnose.graph.ainvoke", fail_auth)
            r_auth = c.post("/api/diagnose", data={"text": "Error E21"}, headers=headers)
            assert r_auth.status_code == 502
            assert "OPENAI_API_KEY" in r_auth.json()["detail"]
            assert "sk-secret-123" not in r_auth.json()["detail"]

            async def fail_timeout(_state):
                req = httpx.Request("POST", "https://example.com/v1/chat/completions")
                raise APITimeoutError(request=req)

            monkeypatch.setattr("api.diagnose.graph.ainvoke", fail_timeout)
            r_timeout = c.post("/api/diagnose", data={"text": "Error E21"}, headers=headers)
            assert r_timeout.status_code == 504
            assert "timed out" in r_timeout.json()["detail"].lower()

            monkeypatch.setattr(config, "OPENAI_API_KEY", "sk-test-fake")
            monkeypatch.setattr(config, "ADMIN_EMAILS", "errors@example.com")

            def fail_embed(_data, _name):
                req = httpx.Request("POST", "https://example.com/v1/embeddings")
                resp = httpx.Response(401, request=req)
                raise AuthenticationError("Bad embed key", response=resp, body=None)

            monkeypatch.setattr("api.manuals.ingest_pdf", fail_embed)
            bad_key_upload = c.post(
                "/api/manuals/upload",
                files={"file": ("manual.pdf", b"%PDF-1.4 demo", "application/pdf")},
                headers=headers,
            )
            assert bad_key_upload.status_code == 502
            assert "OPENAI_API_KEY" in bad_key_upload.json()["detail"]
    finally:
        reset_login_rate_limit()


def test_voice_without_stt_model_returns_friendly_503(monkeypatch):
    reset_login_rate_limit()
    try:
        with TestClient(app) as c:
            headers = _register_and_headers(c, "voice503@example.com")
            monkeypatch.setattr(config, "OPENAI_API_KEY", "sk-test-fake")
            monkeypatch.setattr(config, "STT_MODEL", "")
            r_stt = c.post(
                "/api/diagnose",
                files={"audio": ("voice.webm", b"webm-bytes", "audio/webm")},
                headers=headers,
            )
            assert r_stt.status_code == 503
            assert "STT_MODEL" in r_stt.json()["detail"]
    finally:
        reset_login_rate_limit()


def test_edge_cases_empty_uploads_and_blank_vision(monkeypatch):
    reset_login_rate_limit()
    try:
        with TestClient(app) as c:
            headers = _register_and_headers(c, "edge@example.com")

            empty_img = c.post(
                "/api/diagnose",
                files={"image": ("empty.png", b"", "image/png")},
                headers=headers,
            )
            assert empty_img.status_code == 422
            assert "empty" in empty_img.json()["detail"].lower()

            empty_audio = c.post(
                "/api/diagnose",
                files={"audio": ("empty.webm", b"", "audio/webm")},
                headers=headers,
            )
            assert empty_audio.status_code == 422
            assert "empty" in empty_audio.json()["detail"].lower()

            # Image-only upload in demo mode yields empty query; must not crash RAG or ML triage
            blank_vision = c.post(
                "/api/diagnose",
                files={"image": ("blur.png", b"png-bytes", "image/png")},
                headers=headers,
            )
            assert blank_vision.status_code == 200
            assert blank_vision.json()["urgency"] == "Low"

            monkeypatch.setattr(config, "OPENAI_API_KEY", "sk-test-fake")
            monkeypatch.setattr(config, "ADMIN_EMAILS", "edge@example.com")
            monkeypatch.setattr("api.manuals.ingest_pdf", lambda _d, _n: 0)
            scanned_pdf = c.post(
                "/api/manuals/upload",
                files={"file": ("scan.pdf", b"%PDF-1.4 scan", "application/pdf")},
                headers=headers,
            )
            assert scanned_pdf.status_code == 422
            assert "readable text" in scanned_pdf.json()["detail"].lower()

            # CORS supports both localhost and 127.0.0.1 Vite origins
            cors = c.options(
                "/api/tickets",
                headers={
                    "Origin": "http://127.0.0.1:5173",
                    "Access-Control-Request-Method": "GET",
                },
            )
            assert cors.headers.get("access-control-allow-origin") == "http://127.0.0.1:5173"
    finally:
        reset_login_rate_limit()


def test_vision_validation_error_returns_502(monkeypatch):
    from pydantic import ValidationError
    from services import vision_service

    monkeypatch.setattr(config, "OPENAI_API_KEY", "sk-test-fake")

    class BrokenVisionLLM:
        def with_structured_output(self, *_args, **_kwargs):
            return self

        def invoke(self, *_args, **_kwargs):
            vision_service.VisionResult.model_validate({"error_code": 12345})

    monkeypatch.setattr(vision_service, "chat_model", lambda *_a, **_kw: BrokenVisionLLM())
    try:
        vision_service.analyze_image(b"png-bytes", "image/png")
        raise AssertionError("Expected ProviderError")
    except vision_service.ProviderError as exc:
        assert exc.status_code == 502
        assert "Vision model" in exc.detail
