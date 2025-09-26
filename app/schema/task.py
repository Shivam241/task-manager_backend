from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from uuid import UUID
import enum

class StatusEnum(str, enum.Enum):
    pending = "pending"
    in_progress = "in-progress"
    completed = "completed"

class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    status: Optional[StatusEnum] = StatusEnum.pending

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    status: Optional[StatusEnum] = None

class TaskResponse(BaseModel):
    id: UUID
    title: str
    description: Optional[str]
    status: StatusEnum
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True