"""Health check endpoint."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import check_database_connection, get_db
from app.schemas.common import HealthResponse

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse)
def health_check(db: Session = Depends(get_db)) -> HealthResponse:
    """Verify API and PostgreSQL database connectivity."""
    check_database_connection(db)
    settings = get_settings()
    return HealthResponse(
        status="ok",
        database="connected",
        environment=settings.app_env,
    )
