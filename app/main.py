from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Query
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import engine, Base, SessionLocal
from app.routes import auth, rooms, messages
from app.websocket.chat import manager
from app.models import Message, User
from jose import jwt, JWTError

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Group Chat API",
    description="Real-time group chat application",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(rooms.router)
app.include_router(messages.router)

@app.get("/health")
def health_check():
    return {"status": "healthy", "env": settings.APP_ENV}

@app.websocket("/ws/{room_id}")
async def websocket_endpoint(websocket: WebSocket, room_id: int, token: str = Query(...)):
    db = SessionLocal()
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        user_id = int(payload.get("sub"))
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            await websocket.close(code=1008)
            return
    except JWTError:
        await websocket.close(code=1008)
        return

    await manager.connect(websocket, room_id)
    try:
        while True:
            data = await websocket.receive_json()
            new_message = Message(
                content=data["content"],
                user_id=user.id,
                room_id=room_id
            )
            db.add(new_message)
            db.commit()
            db.refresh(new_message)

            await manager.broadcast(room_id, {
                "id": new_message.id,
                "content": new_message.content,
                "user_id": user.id,
                "username": user.username,
                "room_id": room_id,
                "created_at": new_message.created_at.isoformat()
            })
    except WebSocketDisconnect:
        manager.disconnect(websocket, room_id)
    finally:
        db.close()