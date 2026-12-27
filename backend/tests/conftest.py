import dataclasses
import time

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app
from app.models import Role
from app.services.accounts import create_user

PASSWORD = "kata-sandi-uji"


class Client(TestClient):
    """Peramban satu pengguna: header wajib ikut terkirim dan cookie tersimpan."""

    def __init__(self, app):
        super().__init__(app, headers={"X-Requested-With": "computehub"})

    def sign_in(self, username, password=PASSWORD):
        return self.post("/api/auth/login", json={"username": username, "password": password})

    def submit(self, **changes):
        return self.post("/api/jobs", json={"task": "primes", "size": 1, "memory_mb": 1024, **changes})

    def wait(self, job_id, *statuses):
        for _ in range(150):
            job = self.get(f"/api/jobs/{job_id}").json()
            if job["status"] in statuses:
                return job
            time.sleep(0.05)
        raise AssertionError(f"job {job_id} masih {job['status']}")


@pytest.fixture
def settings(tmp_path):
    return Settings(database_url=f"sqlite:///{tmp_path}/uji.db", gpu_count=1, gpu_memory_mb=4096,
                    step_seconds=0, allowed_hosts=("testserver",))


@pytest.fixture
def make_app(settings):
    """Aplikasi dengan akun ani, budi (pengguna), dan sari (admin)."""
    def build(**changes):
        app = create_app(dataclasses.replace(settings, **changes))
        app.state.worker.interval = 0.05
        return app
    return build


@pytest.fixture
def app(make_app):
    app = make_app()
    with TestClient(app):
        with app.state.sessions.begin() as db:
            for username, role in (("ani", Role.USER), ("budi", Role.USER), ("sari", Role.ADMIN)):
                create_user(db, username, username.title(), PASSWORD, role)
        yield app


def signed_in(app, username):
    client = Client(app)
    assert client.sign_in(username).status_code == 200
    return client


@pytest.fixture
def ani(app):
    return signed_in(app, "ani")


@pytest.fixture
def budi(app):
    return signed_in(app, "budi")


@pytest.fixture
def sari(app):
    return signed_in(app, "sari")


@pytest.fixture
def guest(app):
    return Client(app)


@pytest.fixture
def endless(monkeypatch):
    """Ganti 'primes' dengan pekerjaan yang tidak pernah selesai sampai dibatalkan."""
    from app.tasks import TASKS, Task

    def run(_size):
        while True:
            time.sleep(0.02)
            yield "bekerja"

    monkeypatch.setitem(TASKS, "primes", Task("primes", "Lambat", "", lambda size: 60, run))
