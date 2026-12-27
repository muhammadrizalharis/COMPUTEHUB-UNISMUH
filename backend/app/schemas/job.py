from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from ..models import Status
from ..tasks import TASKS


class JobIn(BaseModel):
    task: Literal[tuple(TASKS)]
    size: int = Field(default=3, ge=1, le=10)
    memory_mb: int = Field(default=2048, ge=512, le=131072)


class Owner(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    username: str
    name: str


class JobOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner: Owner
    task: str
    size: int
    memory_mb: int
    status: Status
    gpu: int | None
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None
    starts_in: float | None = None


class JobDetail(JobOut):
    log: str
