import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.exceptions import AppException
from app.core.logging_config import configure_logging
from app.api.v1.router import api_router

from pathlib import Path
from fastapi.staticfiles import StaticFiles

configure_logging()

logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-Enhanced e-Commerce Platform REST APIs"
)

@app.exception_handler(AppException)
async def app_exception_handler(
    request: Request,
    exc: AppException
):
    logger.warning(
        "%s %s - %s",
        request.method,
        request.url.path,
        exc.message
    )

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "message": exc.message
        }
    )

@app.exception_handler(Exception)
async def global_exception_handler(
    request: Request,
    exc: Exception
):
    logger.error(
        "Unexpected application error",
        exc_info=exc
    )

    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "Internal server error"
        }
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


FRONTEND_DIR = (
    Path(__file__).resolve().parents[2] / "frontend"
)

app.mount(
    "/shop",
    StaticFiles(
        directory=str(FRONTEND_DIR),
        html=True
    ),
    name="frontend"
)