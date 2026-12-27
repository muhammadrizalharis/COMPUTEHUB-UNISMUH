import pytest
from conftest import signed_in
from fastapi.testclient import TestClient
from sqlalchemy import update

from app.core.database import now
from app.models import Job, Status
from app.tasks import TASKS, Task


@pytest.mark.parametrize("task", TASKS)
def test_every_task_finishes_with_a_log(ani, task):
    job = ani.wait(ani.submit(task=task).json()["id"], "done", "failed")
    assert job["status"] == "done" and job["log"] and job["gpu"] == 0


@pytest.mark.parametrize("changes", [
    {"task": "import os"}, {"task": ""}, {"size": 11}, {"size": 0}, {"memory_mb": 256}, {"memory_mb": 8192},
])
def test_invalid_job(ani, changes):
    assert ani.submit(**changes).status_code == 422


def test_users_cannot_see_or_cancel_each_others_jobs(ani, budi, sari, endless):
    job_id = ani.submit().json()["id"]
    assert budi.get("/api/jobs").json() == []
    assert budi.get(f"/api/jobs/{job_id}").status_code == 404
    assert budi.post(f"/api/jobs/{job_id}/cancel", json={}).status_code == 404
    assert [j["id"] for j in sari.get("/api/jobs").json()] == [job_id]
    assert sari.post(f"/api/jobs/{job_id}/cancel", json={}).json()["status"] == "cancelled"
    assert "milik ani" in sari.get("/api/manage/audit").json()[0]["detail"]


def test_queue_limits_and_cancel(ani, budi, endless):
    first = ani.submit(memory_mb=4096).json()["id"]
    ani.wait(first, "running")
    waiting = [ani.submit().json()["id"] for _ in range(5)]
    assert ani.submit().status_code == 429
    assert budi.submit().status_code == 201

    listed = {j["id"]: j["starts_in"] for j in ani.get("/api/jobs").json()}
    assert listed[first] is None and listed[waiting[0]] > 0

    overview = ani.get("/api/overview").json()
    assert overview["gpus"] == [{"index": 0, "total_mb": 4096, "used_mb": 4096, "jobs": 1}]
    assert (overview["running"], overview["waiting"]) == (1, 6)

    for job_id in [*waiting, first]:
        assert ani.post(f"/api/jobs/{job_id}/cancel", json={}).json()["status"] == "cancelled"
    assert ani.post(f"/api/jobs/{first}/cancel", json={}).status_code == 409


def test_one_user_cannot_fill_every_gpu(ani, budi, endless):
    mine = [ani.submit().json()["id"] for _ in range(3)]
    ani.wait(mine[1], "running")
    theirs = budi.submit().json()["id"]
    budi.wait(theirs, "running")
    assert ani.get(f"/api/jobs/{mine[2]}").json()["status"] == "waiting"


def test_daily_quota(app, ani, budi):
    job_id = ani.submit().json()["id"]
    ani.wait(job_id, "done")
    with app.state.sessions.begin() as db:
        db.execute(update(Job).values(started_at=now().replace(hour=0, minute=0, second=0),
                                      finished_at=now().replace(hour=2, minute=0, second=0)))
    assert "Jatah GPU" in ani.submit().json()["detail"]
    assert budi.submit().status_code == 201


def test_failure_does_not_leak_details(ani, monkeypatch):
    def broken(_size):
        yield "mulai"
        raise RuntimeError("rahasia internal")

    monkeypatch.setitem(TASKS, "primes", Task("primes", "Rusak", "", lambda size: 1, broken))
    job = ani.wait(ani.submit().json()["id"], "failed")
    assert "rahasia internal" not in job["log"]


def test_paging_and_filter(ani):
    ids = [ani.submit().json()["id"] for _ in range(3)]
    for job_id in ids:
        ani.wait(job_id, "done")
    assert [j["id"] for j in ani.get("/api/jobs?limit=2").json()] == ids[:0:-1]
    assert [j["id"] for j in ani.get(f"/api/jobs?before={ids[1]}").json()] == ids[:1]
    assert ani.get("/api/jobs?status=failed").json() == []
    assert ani.get("/api/jobs?limit=1000").status_code == 422


def test_interrupted_job_returns_to_the_queue(make_app, app, ani):
    job_id = ani.submit().json()["id"]
    ani.wait(job_id, "done")
    with app.state.sessions.begin() as db:
        db.execute(update(Job).values(status=Status.RUNNING, gpu=0, log="separuh"))
    restarted = make_app()
    with TestClient(restarted):
        job = signed_in(restarted, "ani").wait(job_id, "done")
    assert "separuh" not in job["log"]
