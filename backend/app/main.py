from fastapi import FastAPI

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
