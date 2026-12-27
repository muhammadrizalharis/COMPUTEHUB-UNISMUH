"""Merakit aplikasi."""
import asyncio
from contextlib import asynccontextmanager, suppress
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import sessionmaker

from .api import admin, auth, jobs, reports, system
from .core import middleware
from .core.config import Settings, load
from .core.database import Base, make_engine
from .core.security import Limiter
from .services.worker import Worker

STATIC = Path(__file__).resolve().parents[1] / "static"


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or load()
    engine = make_engine(settings.database_url)
    sessions = sessionmaker(engine, expire_on_commit=False)
    worker = Worker(settings, sessions)

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        Base.metadata.create_all(engine)
        worker.recover()
        runner = asyncio.create_task(worker.loop())
        yield
        runner.cancel()
        with suppress(asyncio.CancelledError):
            await runner
        await asyncio.to_thread(worker.stop)
        engine.dispose()

    app = FastAPI(title="ComputeHub UNISMUH", version="1.0.0", lifespan=lifespan,
                  docs_url=None, redoc_url=None, openapi_url="/api/openapi.json")
    app.state.settings, app.state.sessions, app.state.worker = settings, sessions, worker
    app.state.login_limiter = Limiter(limit=5, seconds=15 * 60)
    # Lebih longgar: satu alamat bisa dipakai banyak orang, misalnya satu lab atau di balik proksi.
    app.state.address_limiter = Limiter(limit=50, seconds=15 * 60)
    app.state.register_limiter = Limiter(limit=10, seconds=60 * 60)
    middleware.install(app, settings.allowed_hosts)
    for module in (system, auth, jobs, reports, admin):
        app.include_router(module.router)
    if STATIC.is_dir():
        app.mount("/", StaticFiles(directory=STATIC, html=True))
    return app
