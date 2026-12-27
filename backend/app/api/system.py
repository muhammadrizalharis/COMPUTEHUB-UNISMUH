"""Keadaan aplikasi dan GPU."""
from fastapi import APIRouter, Request

from ..models import get_policy
from ..services.usage import used_today
from .deps import CurrentUser, Db

router = APIRouter(prefix="/api", tags=["sistem"])


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.get("/overview")
def overview(request: Request, db: Db, user: CurrentUser) -> dict:
    waiting, running, free = request.app.state.worker.snapshot(db)
    total, policy = request.app.state.settings.gpu_memory_mb, get_policy(db)
    return {
        "gpus": [
            {"index": i, "total_mb": total, "used_mb": total - mb, "jobs": sum(r.gpu == i for r in running)}
            for i, mb in free.items()
        ],
        "waiting": len(waiting),
        "running": len(running),
        "quota": {
            "used_minutes": round(used_today(db, user.id) / 60, 1),
            "daily_minutes": policy.daily_gpu_minutes,
            "max_waiting": policy.max_waiting,
            "max_running": policy.max_running,
        },
    }
