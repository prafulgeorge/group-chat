from pydantic import BaseModel
from datetime import datetime

class MessageCreate(BaseModel):
    content: str

class MessageResponse(BaseModel):
    id: int
    content: str
    user_id: int
    room_id: int
    created_at: datetime
    sender_username: str | None = None

    model_config = {"from_attributes": True}