"""Kirim, lihat, dan batalkan job. Pengguna hanya melihat miliknya; admin melihat semuanya."""
from fastapi import APIRouter, HTTPException, Query, Request
from sqlalchemy import func, select, update

from ..core.database import now
from ..models import ACTIVE, Job, Role, Status, User, get_policy, record
from ..schemas.job import JobDetail, JobIn, JobOut
from ..services.usage import used_today
from ..tasks import TASKS
from .deps import CurrentUser, Db

router = APIRouter(prefix="/api", tags=["job"])


def _visible(user: User):
    return True if user.role == Role.ADMIN else Job.owner_id == user.id


def _find(db: Db, user: User, job_id: int) -> Job:
    job = db.scalar(select(Job).where(Job.id == job_id, _visible(user)))
    if job is None:
        # Sama untuk "tidak ada" dan "milik orang lain", supaya nomor job tidak bisa ditebak-tebak.
        raise HTTPException(404, "Job ini tidak ditemukan.")
    return job


@router.get("/tasks")
def tasks(_user: CurrentUser) -> list[dict]:
    return [{"id": t.id, "title": t.title, "description": t.description} for t in TASKS.values()]


@router.get("/jobs", response_model=list[JobOut])
def jobs(request: Request, db: Db, user: CurrentUser, status: Status | None = None,
         before: int | None = Query(None, ge=1), limit: int = Query(30, ge=1, le=100)):
    query = select(Job).where(_visible(user)).order_by(Job.id.desc()).limit(limit)
    if status:
        query = query.where(Job.status == status)
    if before:
        query = query.where(Job.id < before)
    starts = request.app.state.worker.estimates(db)
    return [JobOut.model_validate(job).model_copy(update={"starts_in": starts.get(job.id)}) for job in db.scalars(query)]


@router.post("/jobs", response_model=JobOut, status_code=201)
def submit(data: JobIn, request: Request, db: Db, user: CurrentUser):
    policy, memory = get_policy(db), request.app.state.settings.gpu_memory_mb
    if data.memory_mb > memory:
        raise HTTPException(422, f"Memori paling banyak {memory} MB per GPU.")
    waiting = db.scalar(select(func.count()).where(Job.owner_id == user.id, Job.status == Status.WAITING))
    if waiting >= policy.max_waiting:
        raise HTTPException(429, "Antrean Anda penuh. Tunggu job sebelumnya mulai.")
    if used_today(db, user.id) >= policy.daily_gpu_minutes * 60:
        raise HTTPException(429, "Jatah GPU hari ini habis. Coba lagi besok.")
    job = Job(owner=user, **data.model_dump())
    db.add(job)
    db.flush()
    return job


@router.get("/jobs/{job_id}", response_model=JobDetail)
def detail(job_id: int, db: Db, user: CurrentUser):
    return _find(db, user, job_id)


@router.post("/jobs/{job_id}/cancel", response_model=JobOut)
def cancel(job_id: int, db: Db, user: CurrentUser):
    job = _find(db, user, job_id)
    changed = db.execute(
        update(Job).where(Job.id == job.id, Job.status.in_(ACTIVE))
        .values(status=Status.CANCELLED, finished_at=now())
    )
    if changed.rowcount == 0:
        raise HTTPException(409, "Job ini sudah selesai.")
    if job.owner_id != user.id:
        record(db, user.username, "batalkan job", f"#{job.id} milik {job.owner.username}")
    db.refresh(job)
    return job
