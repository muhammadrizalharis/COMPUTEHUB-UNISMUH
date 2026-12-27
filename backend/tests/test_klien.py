import importlib.util
import socket
import threading
import time
from pathlib import Path

import pytest
import uvicorn
from conftest import PASSWORD

from app.main import create_app
from app.services.accounts import create_user

ASAL = Path(__file__).resolve().parents[2] / "contoh" / "klien.py"


@pytest.fixture
def klien(settings):
    """Contoh klien yang terhubung ke server sungguhan di alamat lokal."""
    spec = importlib.util.spec_from_file_location("klien", ASAL)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)

    colokan = socket.create_server(("127.0.0.1", 0))
    app = create_app(type(settings)(**{**vars(settings), "allowed_hosts": ("127.0.0.1",)}))
    app.state.worker.interval = 0.05
    server = uvicorn.Server(uvicorn.Config(app, log_level="warning"))
    utas = threading.Thread(target=server.run, kwargs={"sockets": [colokan]})
    utas.start()
    while not server.started:
        time.sleep(0.02)
    with app.state.sessions.begin() as db:
        create_user(db, "ani", "Ani", PASSWORD)
    yield modul, modul.Klien(f"http://127.0.0.1:{colokan.getsockname()[1]}")
    server.should_exit = True
    utas.join()


def test_example_client_follows_a_job(klien):
    modul, k = klien
    with pytest.raises(modul.GagalApi, match="salah"):
        k.masuk("ani", "salah-sekali")
    k.masuk("ani", PASSWORD)
    job = k.kirim("monte-carlo", 3, 1024)
    log = "\n".join(k.ikuti(job["id"], jeda=0.02))
    assert "langkah 3/3" in log
    assert k.daftar()[0]["status"] == "done"
    with pytest.raises(modul.GagalApi, match="sudah selesai"):
        k.batal(job["id"])
