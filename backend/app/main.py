from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.config.settings import get_settings
from app.controllers.agent_controller import router as agent_router
from app.controllers.health_controller import router as health_router
from app.controllers.ingestion_controller import router as ingestion_router
from app.controllers.retrieval_controller import router as retrieval_router

settings = get_settings()

app = FastAPI(title=settings.app_name, version=settings.app_version)

app.include_router(health_router)
app.include_router(ingestion_router)
app.include_router(retrieval_router)
app.include_router(agent_router)

# Mounted last so explicit API routes above take precedence; serves the static SPA
# (frontend/index.html, app.js, styles.css) for every path the API routers don't own.
_frontend_dir = Path(__file__).resolve().parents[2] / "frontend"
if _frontend_dir.is_dir():
    app.mount("/", StaticFiles(directory=_frontend_dir, html=True), name="frontend")
