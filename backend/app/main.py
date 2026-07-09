from fastapi import FastAPI

from app.config.settings import get_settings
from app.controllers.health_controller import router as health_router

settings = get_settings()

app = FastAPI(title=settings.app_name, version=settings.app_version)

app.include_router(health_router)
