import time

import pytest
from fastapi.testclient import TestClient

from app.core.config import load
from app.core.security import Limiter


def test_requests_from_other_sites_are_refused(app):
    response = TestClient(app).post("/api/auth/login", json={"username": "ani", "password": "x"})
    assert response.status_code == 403


def test_unknown_host_is_refused(app):
    assert TestClient(app, base_url="http://jahat.example").get("/api/health").status_code == 400


def test_large_and_chunked_bodies_are_refused(guest):
    assert guest.post("/api/auth/login", content=b"x" * 70_000).status_code == 413
    assert guest.post("/api/auth/login", content=iter([b"{}"])).status_code == 411


def test_wrong_input_is_not_echoed(guest):
    response = guest.post("/api/auth/login", json={"username": ["ani"], "password": "rahasia-sekali"})
    assert response.status_code == 422 and "rahasia-sekali" not in response.text
    assert set(response.json()["detail"][0]) == {"loc", "msg", "type"}
    response = guest.post("/api/auth/register", json={"username": "ani", "password": "rahasia"})
    assert response.status_code == 422 and "rahasia" not in response.text


def test_broken_characters_are_refused(guest):
    for body in (b'{"username": "a\\ud800b", "password": "x"}', b'{"username": "ani", "password": "\\ud800"}'):
        response = guest.post("/api/auth/login", content=body, headers={"Content-Type": "application/json"})
        assert response.status_code == 422


def test_security_headers_on_success_and_refusal(app, guest):
    for response in (guest.get("/api/health"), TestClient(app).post("/api/jobs")):
        assert "default-src 'self'" in response.headers["content-security-policy"]
        assert response.headers["x-frame-options"] == "DENY"
        assert response.headers["cache-control"] == "no-store"
        assert "access-control-allow-origin" not in response.headers


def test_limiter_forgets_old_events():
    limiter = Limiter(limit=2, seconds=0.05)
    limiter.add("a"), limiter.add("a")
    assert limiter.blocked("a") and not limiter.blocked("b")
    time.sleep(0.06)
    assert not limiter.blocked("a")


@pytest.mark.parametrize("name,value", [("GPU_COUNT", "0"), ("STEP_SECONDS", "61"), ("COOKIE_SECURE", "ya")])
def test_wrong_settings_stop_the_app(monkeypatch, name, value):
    monkeypatch.setenv(name, value)
    with pytest.raises(ValueError, match=name):
        load()
