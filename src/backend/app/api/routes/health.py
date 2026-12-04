"""Liveness/readiness endpoint. Reports AI mode as a boolean only (never the key)."""
from fastapi import APIRouter

from app.config import get_settings

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict[str, str | bool]:
    settings = get_settings()
    return {
        "status": "ok",
        "environment": settings.app_env,
        "ai_evaluation": "enabled" if settings.ai_available else "deterministic-only",
    }
