from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import engine, Base
from app.routes import auth, rooms, messages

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