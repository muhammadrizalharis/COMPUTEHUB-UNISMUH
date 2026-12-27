from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PolicyData(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    max_waiting: int = Field(ge=1, le=100)
    max_running: int = Field(ge=1, le=32)
    daily_gpu_minutes: int = Field(ge=1, le=1440)


class AuditOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    at: datetime
    actor: str
    action: str
    detail: str
