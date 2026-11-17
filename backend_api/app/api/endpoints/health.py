from fastapi import APIRouter
from app.core.database import db_manager
from app.core.config import settings

router = APIRouter()

@router.get("/health", summary="Health check for services and databases")
async def health_check():
    status = {
        "status": "ok",
        "version": settings.VERSION,
        "services": {
            "mongodb": "disconnected",
            "redis": "disconnected",
            "supabase": "unconfigured"
        }
    }

    # Test MongoDB
    if db_manager.mongo_client:
        try:
            await db_manager.mongo_client.admin.command("ping")
            status["services"]["mongodb"] = "connected"
        except Exception as e:
            status["services"]["mongodb"] = f"error: {str(e)}"
    
    # Test Redis
    if db_manager.redis_client:
        try:
            pong = await db_manager.redis_client.ping()
            if pong:
                status["services"]["redis"] = "connected"
        except Exception as e:
            status["services"]["redis"] = f"error: {str(e)}"

    # Test Supabase
    if db_manager.supabase_client:
        try:
            # Simple check
            status["services"]["supabase"] = "initialized"
        except Exception as e:
            status["services"]["supabase"] = f"error: {str(e)}"

    return status

