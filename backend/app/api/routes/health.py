from fastapi import APIRouter, Response, status

from app.core.config import get_settings
from app.db.session import database_is_reachable
from app.schemas.reference import HealthOut

router = APIRouter(tags=["système"])


@router.get("/health", response_model=HealthOut)
def health(response: Response) -> HealthOut:
    settings = get_settings()
    db_ok = database_is_reachable()
    if not db_ok:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return HealthOut(
        status="ok" if db_ok else "degraded",
        version=settings.app_version,
        environment=settings.app_env,
        database="ok" if db_ok else "unreachable",
    )
