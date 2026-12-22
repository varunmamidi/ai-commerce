from fastapi import FastAPI

from app.core.config import settings
from app.api.v1.router import api_router


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-Enhanced e-Commerce Platform REST APIs"
)


app.include_router(
    api_router,
    prefix=settings.api_v1_prefix
)


@app.get("/", tags=["Root"])
def root():
    return {
        "message": "Welcome to AI-Commerce",
        "documentation": "/docs"
    }
