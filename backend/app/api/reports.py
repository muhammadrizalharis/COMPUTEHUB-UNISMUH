"""Laporan pemakaian. Pengguna melihat pemakaiannya sendiri; admin melihat semua orang."""
from fastapi import APIRouter, Query, Response

from ..models import Role
from ..services import usage
from .deps import AdminUser, CurrentUser, Db

router = APIRouter(prefix="/api/reports", tags=["laporan"])


@router.get("/usage")
def usage_report(db: Db, user: CurrentUser, days: int = Query(7, ge=1, le=90)) -> dict:
    return usage.report(db, days, None if user.role == Role.ADMIN else user.id)


@router.get("/usage.csv")
def usage_csv(db: Db, _admin: AdminUser, days: int = Query(30, ge=1, le=90)) -> Response:
    return Response(
        usage.to_csv(usage.report(db, days)), media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="pemakaian-{days}-hari.csv"'},
    )
