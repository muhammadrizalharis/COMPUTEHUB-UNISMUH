"""Perhitungan pemakaian GPU untuk kuota dan laporan."""
import csv
import io
from collections import defaultdict
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..core.database import now
from ..models import Job


def _jobs_since(db: Session, since: datetime, owner_id: int | None):
    query = select(Job).where(Job.started_at.is_not(None), Job.started_at >= since)
    if owner_id is not None:
        query = query.where(Job.owner_id == owner_id)
    return db.scalars(query)


def _seconds(job: Job) -> float:
    return ((job.finished_at or now()) - job.started_at).total_seconds()


def used_today(db: Session, owner_id: int) -> float:
    """Detik GPU yang dipakai sejak tengah malam UTC."""
    midnight = now().replace(hour=0, minute=0, second=0, microsecond=0)
    return sum(map(_seconds, _jobs_since(db, midnight, owner_id)))


def report(db: Session, days: int, owner_id: int | None = None) -> dict:
    first = now().replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=days - 1)
    per_day = {(first + timedelta(days=i)).date().isoformat(): 0.0 for i in range(days)}
    per_user: dict[str, dict] = defaultdict(lambda: {"jobs": 0, "seconds": 0.0})
    for job in _jobs_since(db, first, owner_id):
        seconds = _seconds(job)
        per_day[job.started_at.date().isoformat()] += seconds
        entry = per_user[job.owner.username]
        entry["name"] = job.owner.name
        entry["jobs"] += 1
        entry["seconds"] += seconds
    users = [{"username": name, **entry} for name, entry in per_user.items()]
    return {
        "days": [{"date": date, "seconds": round(s, 1)} for date, s in per_day.items()],
        "users": sorted(users, key=lambda u: -u["seconds"]),
    }


def _cell(value: object) -> object:
    """Excel menjalankan sel yang diawali tanda ini sebagai rumus, jadi dinetralkan dengan kutip."""
    return "'" + value if isinstance(value, str) and value[:1] in "=+-@\t\r" else value


def to_csv(data: dict) -> str:
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["pengguna", "nama", "jumlah_job", "menit_gpu"])
    for user in data["users"]:
        writer.writerow([_cell(user["username"]), _cell(user["name"]), user["jobs"], round(user["seconds"] / 60, 2)])
    return out.getvalue()
