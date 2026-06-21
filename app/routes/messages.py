from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Message, Room, User
from app.schemas import MessageCreate, MessageResponse
from app.dependencies import get_current_user

router = APIRouter(prefix="/rooms", tags=["Messages"])

@router.get("/{room_id}/messages", response_model=list[MessageResponse])
def get_messages(
    room_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    room = db.query(Room).filter(Room.id == room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    
    messages = db.query(Message).filter(
        Message.room_id == room_id
    ).order_by(Message.created_at).all()
    
    return messages

@router.post("/{room_id}/messages", response_model=MessageResponse, status_code=201)
def send_message(
    room_id: int,
    message: MessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    room = db.query(Room).filter(Room.id == room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    
    new_message = Message(
        content=message.content,
        user_id=current_user.id,
        room_id=room_id
    )
    db.add(new_message)
    db.commit()
    db.refresh(new_message)
    return new_message