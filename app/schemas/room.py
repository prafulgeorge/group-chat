from pydantic import BaseModel
from datetime import datetime

class RoomCreate(BaseModel):
    name: str
    description: str | None = None

class RoomResponse(BaseModel):
    id: int
    name: str
    description: str | None
    created_by: int
    created_at: datetime

    model_config = {"from_attributes": True}