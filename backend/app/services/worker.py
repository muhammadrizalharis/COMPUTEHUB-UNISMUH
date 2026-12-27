"""Menjalankan antrean: memilih job, menyebarkannya ke GPU simulasi, dan mencatat hasilnya."""
import asyncio
import logging
import threading
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from sqlalchemy import select, update
from sqlalchemy.orm import Session, sessionmaker

from ..core.config import Settings
from ..core.database import now
from ..models import Job, Status, get_policy
from ..tasks import TASKS
from .scheduler import Request, Running, estimate_starts, place

logger = logging.getLogger("computehub")
MAX_PARALLEL = 32


class Worker:
    def __init__(self, settings: Settings, sessions: sessionmaker[Session], interval: float = 0.5):
        self.settings, self.sessions, self.interval = settings, sessions, interval
        self.pool = ThreadPoolExecutor(max_workers=MAX_PARALLEL, thread_name_prefix="job")
        self.stopping = threading.Event()

    def recover(self) -> None:
        """Job yang terputus karena aplikasi berhenti dikembalikan ke antrean."""
        with self.sessions.begin() as db:
            db.execute(
                update(Job).where(Job.status == Status.RUNNING)
                .values(status=Status.WAITING, gpu=None, started_at=None, log="")
            )

    def seconds(self, job: Job) -> int:
        return TASKS[job.task].steps(job.size) * max(self.settings.step_seconds, 1)

    def snapshot(self, db: Session) -> tuple[list[Request], list[Running], dict[int, int]]:
        jobs = db.scalars(select(Job).where(Job.status.in_([Status.WAITING, Status.RUNNING])).order_by(Job.id)).all()
        waiting = [Request(j.id, j.owner_id, j.memory_mb, self.seconds(j)) for j in jobs if j.status == Status.WAITING]
        running = [
            Running(j.owner_id, j.gpu, j.memory_mb,
                    max(0.0, self.seconds(j) - (now() - j.started_at).total_seconds()))
            for j in jobs if j.status == Status.RUNNING
        ]
        free = {i: self.settings.gpu_memory_mb for i in range(self.settings.gpu_count)}
        for item in running:
            free[item.gpu] -= item.memory_mb
        return waiting, running, free

    def estimates(self, db: Session) -> dict[int, float]:
        waiting, running, free = self.snapshot(db)
        return estimate_starts(waiting, running, free, get_policy(db).max_running, MAX_PARALLEL)

    def start_ready(self) -> list[int]:
        with self.sessions.begin() as db:
            waiting, running, free = self.snapshot(db)
            owners = Counter(item.owner_id for item in running)
            placed = place(waiting, free, owners, get_policy(db).max_running, MAX_PARALLEL - len(running))
            for job_id, gpu in placed:
                db.execute(
                    update(Job).where(Job.id == job_id)
                    .values(status=Status.RUNNING, gpu=gpu, started_at=now())
                )
        return [job_id for job_id, _ in placed]

    def run(self, job_id: int) -> None:
        with self.sessions() as db:
            job = db.get_one(Job, job_id)
            task, size = TASKS[job.task], job.size
        status, lines = Status.DONE, []
        try:
            for line in task.run(size):
                lines.append(line)
                if not self._save(job_id, log="\n".join(lines)):
                    return  # dibatalkan
                if self.stopping.wait(self.settings.step_seconds):
                    return  # aplikasi berhenti; recover() mengembalikannya ke antrean
        except Exception:
            logger.exception("Job %s gagal", job_id)
            status = Status.FAILED
            lines.append("Job gagal. Rinciannya ada di log server.")
        self._save(job_id, log="\n".join(lines), status=status, finished_at=now())

    def _save(self, job_id: int, **values) -> bool:
        with self.sessions.begin() as db:
            result = db.execute(
                update(Job).where(Job.id == job_id, Job.status == Status.RUNNING).values(**values)
            )
            return result.rowcount == 1

    async def loop(self) -> None:
        while True:
            try:
                for job_id in await asyncio.to_thread(self.start_ready):
                    self.pool.submit(self.run, job_id)
            except Exception:
                logger.exception("Antrean gagal diproses, dicoba lagi")
            await asyncio.sleep(self.interval)

    def stop(self) -> None:
        self.stopping.set()
        self.pool.shutdown()
