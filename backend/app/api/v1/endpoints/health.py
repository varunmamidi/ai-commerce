import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.database import get_db

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/health",
    tags=["Health"]
)

@router.get("")
def health_check():

    return {
        "status": "UP",
        "application": settings.app_name,
        "version": settings.app_version,
        "environment": settings.app_env
    }

@router.get("/ready")
def readiness_check(
    db: Session = Depends(get_db)
):

    try:
        db.execute(text("SELECT 1"))

        return {
            "status": "UP",
            "database": "UP"
        }

    except SQLAlchemyError:

        logger.exception("Database readiness check failed")

        raise HTTPException(
            status_code=503,
            detail={
                "status": "DOWN",
                "database": "DOWN"
            }
        )