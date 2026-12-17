import sys
import asyncio
import os
from pathlib import Path

# Ensure backend_api is in sys.path when imported from root or other packages
backend_dir = str(Path(__file__).resolve().parent)
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from contextlib import asynccontextmanager
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.database import db_manager
from app.api.api import api_router
from app.api.endpoints.events import router as events_router
from app.services.public_live import live_status, monitor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Connect to DBs
    logger.info("Initializing application services...")
    await db_manager.connect_mongo()
    await db_manager.connect_redis()
    db_manager.init_supabase()
    task = asyncio.create_task(monitor()) if os.getenv("LIVE_MONITOR") == "1" else None
    try:
        yield
    finally:
        if task:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
    # Shutdown: Close connections
    logger.info("Shutting down application services...")
    await db_manager.close_mongo()
    await db_manager.close_redis()

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="SNH48 OSINT & Fan Hub Backend API - Polyglot Architecture",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.get("/api/v1/live")(live_status)
app.include_router(events_router)

# Mount API Routers
app.include_router(api_router, prefix=settings.API_V1_STR)
app.include_router(api_router)  # Also mount at root for /health convenience

@app.get("/")
def read_root():
    if os.getenv("PORTAL_STATIC"):
        from fastapi.responses import FileResponse
        return FileResponse(Path(os.environ["PORTAL_STATIC"]) / "index.html")
    return {
        "project": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "docs_url": "/docs",
        "health_check": "/health"
    }

if os.getenv("PORTAL_STATIC"):
    from fastapi.staticfiles import StaticFiles
    app.mount("/", StaticFiles(directory=os.environ["PORTAL_STATIC"], html=True))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
