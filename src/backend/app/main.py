from fastapi import FastAPI

from app.config import get_settings
from app.database import Base, engine
from app.api.routes import audits
from app.models import Conversation, Audit
from app.api.routes import conversations

settings = get_settings()

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="VoiceGuard AI",
    description=(
        "AI Voice Agent Safety and "
        "Invariant Verification Framework"
    ),
    version="1.0.0"
)

# Register API routes
app.include_router(conversations.router)
app.include_router(audits.router)
@app.get("/")
def home():
    return {
        "message": "Welcome to VoiceGuard AI",
        "project": "AI Voice Agent Safety Framework",
        "status": "running"
    }

@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "environment": settings.app_env,
        "ai_evaluation": (
            "enabled"
            if settings.ai_available
            else "deterministic-only"
        )
    }