"""Isi basis data dengan akun dan riwayat contoh, supaya laporan tidak kosong saat pertama dicoba.

    PYTHONPATH=backend python contoh/isi_demo.py

Hanya untuk mencoba. Kata sandi semua akun demo ditampilkan di akhir dan dibuat acak setiap kali.
"""
import random
import secrets
import sys
from datetime import timedelta

from app.core.config import load
from app.core.database import Base, make_engine, now
from app.models import Job, Role, Status, User
from app.services.accounts import create_user
from app.tasks import TASKS
from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

ORANG = [("ani", "Ani Rahmawati"), ("budi", "Budi Santoso"), ("citra", "Citra Dewi"), ("dimas", "Dimas Pratama")]
HARI = 14


def riwayat(pemilik: User, acak: random.Random) -> list[Job]:
    hasil = []
    for hari in range(HARI):
        for _ in range(acak.randint(0, 4)):
            mulai = now() - timedelta(days=hari, minutes=acak.randint(1, 600))
            selesai = mulai + timedelta(seconds=acak.randint(20, 900))
            if selesai > now():
                continue
            hasil.append(Job(
                owner=pemilik, task=acak.choice(list(TASKS)), size=acak.randint(1, 10),
                memory_mb=acak.choice([1024, 2048, 4096]), gpu=acak.randint(0, 1), log="Riwayat contoh.",
                status=acak.choices([Status.DONE, Status.FAILED, Status.CANCELLED], [8, 1, 1])[0],
                created_at=mulai - timedelta(seconds=acak.randint(0, 300)), started_at=mulai, finished_at=selesai,
            ))
    return hasil


def main() -> int:
    settings = load()
    engine = make_engine(settings.database_url)
    Base.metadata.create_all(engine)
    acak, sandi = random.Random(5), secrets.token_urlsafe(12)
    with sessionmaker(engine).begin() as db:
        if db.scalar(select(User.id).limit(1)):
            print("Basis data sudah berisi akun, tidak ada yang diubah.", file=sys.stderr)
            return 1
        create_user(db, "demo-admin", "Admin Demo", sandi, Role.ADMIN)
        semua = [job for akun in ORANG for job in riwayat(create_user(db, *akun, sandi), acak)]
        db.add_all(sorted(semua, key=lambda job: job.created_at))
    print(f"Siap: demo-admin, {', '.join(nama for nama, _ in ORANG)}")
    print(f"Kata sandi semuanya: {sandi}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
