from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app


ROOT = Path(__file__).resolve().parents[2]
FRONTEND = ROOT / "frontend"
INLINE_EVENT_ATTRIBUTES = (
    "onclick=",
    "onchange=",
    "oninput=",
    "onsubmit=",
    "onload=",
    "onerror=",
)


def test_frontend_sources_do_not_emit_inline_script_handlers():
    sources = [*FRONTEND.glob("*.html"), *FRONTEND.glob("*.js")]
    offenders = {}
    for path in sources:
        text = path.read_text(encoding="utf-8").lower()
        found = [attribute for attribute in INLINE_EVENT_ATTRIBUTES if attribute in text]
        if found:
            offenders[path.name] = found
    assert offenders == {}


def test_content_security_policy_rejects_inline_scripts():
    with TestClient(app) as client:
        response = client.get("/")

    assert response.status_code == 200
    policy = response.headers["content-security-policy"]
    directives = {
        parts[0]: parts[1:]
        for raw in policy.split(";")
        if (parts := raw.strip().split())
    }
    assert directives["script-src"] == ["'self'"]
    assert "'unsafe-inline'" not in directives["script-src"]
    assert "'unsafe-inline'" in directives["style-src"]
