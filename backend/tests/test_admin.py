import pytest
from conftest import PASSWORD, Client

from app import cli
from app.services.usage import to_csv

POLICY = {"max_waiting": 1, "max_running": 1, "daily_gpu_minutes": 5}


def user_id(client, username):
    return next(u["id"] for u in client.get("/api/manage/users").json() if u["username"] == username)


@pytest.mark.parametrize("method,path", [
    ("GET", "/api/manage/users"), ("PUT", "/api/manage/users/1"), ("GET", "/api/manage/policy"),
    ("PUT", "/api/manage/policy"), ("GET", "/api/manage/audit"), ("GET", "/api/reports/usage.csv"),
])
def test_admin_pages_are_closed_to_others(guest, ani, method, path):
    assert guest.request(method, path, json={}).status_code == 401
    assert ani.request(method, path, json={}).status_code == 403


def test_every_api_except_the_front_door_needs_a_login(app, guest):
    public = {"/api/health", "/api/auth/config", "/api/auth/login", "/api/auth/register"}
    for path, methods in app.openapi()["paths"].items():
        for method in methods:
            if path not in public:
                url = path.replace("{job_id}", "1").replace("{user_id}", "1")
                assert guest.request(method, url, json={}).status_code == 401, f"{method} {path}"


def test_policy_applies_immediately(sari, ani, endless):
    assert sari.put("/api/manage/policy", json={**POLICY, "max_running": 0}).status_code == 422
    assert sari.put("/api/manage/policy", json=POLICY).json() == POLICY
    ani.wait(ani.submit().json()["id"], "running")
    assert ani.submit().status_code == 201
    assert ani.submit().status_code == 429


def test_disabling_a_user_ends_their_session(app, sari, ani):
    url = f"/api/manage/users/{user_id(sari, 'ani')}"
    assert sari.put(url, json={"role": "user", "active": False}).json()["active"] is False
    assert ani.get("/api/auth/me").status_code == 401
    assert Client(app).sign_in("ani").status_code == 401


def test_last_admin_cannot_be_removed(sari):
    me = f"/api/manage/users/{user_id(sari, 'sari')}"
    assert sari.put(me, json={"role": "user", "active": True}).status_code == 409
    assert sari.put(me, json={"role": "admin", "active": False}).status_code == 409
    other = f"/api/manage/users/{user_id(sari, 'budi')}"
    assert sari.put(other, json={"role": "admin", "active": True}).status_code == 200
    assert sari.put(me, json={"role": "user", "active": True}).status_code == 200
    assert sari.get("/api/manage/users").status_code == 403


def test_failed_logins_are_audited_without_the_password(guest, sari):
    guest.sign_in("ani", "salah-sekali")
    entry = sari.get("/api/manage/audit").json()[0]
    assert (entry["actor"], entry["action"]) == ("ani", "gagal masuk")
    assert "salah-sekali" not in sari.get("/api/manage/audit").text


def test_reports_show_only_what_you_may_see(ani, budi, sari):
    for client in (ani, budi):
        client.wait(client.submit().json()["id"], "done")
    assert [u["username"] for u in ani.get("/api/reports/usage").json()["users"]] == ["ani"]
    report = sari.get("/api/reports/usage?days=3").json()
    assert {u["username"] for u in report["users"]} == {"ani", "budi"}
    assert len(report["days"]) == 3
    csv = sari.get("/api/reports/usage.csv")
    assert csv.headers["content-type"].startswith("text/csv") and "budi" in csv.text


def test_csv_neutralises_formulas():
    row = {"username": "x", "name": "=HYPERLINK(1)", "jobs": 1, "seconds": 60}
    assert ",'=HYPERLINK(1),1,1.0" in to_csv({"users": [row]})


def test_command_line_creates_an_admin(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path}/cli.db")
    monkeypatch.setattr("sys.stdin", type("Stdin", (), {
        "isatty": lambda self: False, "readline": lambda self: PASSWORD + "\n"})())
    assert cli.main(["buat-admin", "sari", "Sari"]) == 0
    assert cli.main(["buat-admin", "sari", "Sari"]) == 1
    assert cli.main(["buat-admin", "x", "Sari"]) == 1
    assert PASSWORD not in "".join(capsys.readouterr())
