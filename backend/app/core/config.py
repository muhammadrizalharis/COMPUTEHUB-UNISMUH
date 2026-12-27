"""Pengaturan aplikasi, dibaca dari variabel lingkungan. Daftarnya ada di docs/PENGATURAN.md."""
import os
from dataclasses import dataclass


def _number(name: str, default: int, low: int, high: int) -> int:
    value = int(os.environ.get(name, default))
    if not low <= value <= high:
        raise ValueError(f"{name} harus di antara {low} dan {high}")
    return value


def _flag(name: str, default: bool) -> bool:
    value = os.environ.get(name, "true" if default else "false").lower()
    if value not in {"true", "false"}:
        raise ValueError(f"{name} harus true atau false")
    return value == "true"


@dataclass(frozen=True)
class Settings:
    database_url: str = "sqlite:///computehub.db"
    gpu_count: int = 2
    gpu_memory_mb: int = 8192
    step_seconds: int = 1
    session_hours: int = 12
    cookie_secure: bool = False
    allow_registration: bool = True
    allowed_hosts: tuple[str, ...] = ("localhost", "127.0.0.1")


def load() -> Settings:
    hosts = os.environ.get("ALLOWED_HOSTS", ",".join(Settings.allowed_hosts))
    return Settings(
        database_url=os.environ.get("DATABASE_URL", Settings.database_url),
        gpu_count=_number("GPU_COUNT", Settings.gpu_count, 1, 16),
        gpu_memory_mb=_number("GPU_MEMORY_MB", Settings.gpu_memory_mb, 1024, 131072),
        step_seconds=_number("STEP_SECONDS", Settings.step_seconds, 0, 60),
        session_hours=_number("SESSION_HOURS", Settings.session_hours, 1, 168),
        cookie_secure=_flag("COOKIE_SECURE", Settings.cookie_secure),
        allow_registration=_flag("ALLOW_REGISTRATION", Settings.allow_registration),
        allowed_hosts=tuple(h.strip() for h in hosts.split(",") if h.strip()),
    )
