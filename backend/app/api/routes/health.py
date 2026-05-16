from fastapi import APIRouter

from app.core.config import get_settings
from app.db.session import get_engine
from app.models.schemas import HealthResponse
from app.services import gemini_client

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health():
    settings = get_settings()
    if not gemini_client.is_configured():
        return HealthResponse(
            status="degraded",
            service="research-ppt-platform",
            database="ok",
            queue="n/a",
            worker_mode=settings.worker_mode,
        )
    db_status = "ok"
    try:
        with get_engine().connect() as conn:
            conn.exec_driver_sql("SELECT 1")
    except Exception as exc:
        db_status = f"error: {exc}"

    queue_status = "redis" if settings.use_redis_queue else "in-process"
    if settings.use_external_worker and not settings.use_redis_queue:
        queue_status = "misconfigured"

    return HealthResponse(
        status="ok" if db_status == "ok" else "degraded",
        service="research-ppt-platform",
        database=db_status,
        queue=queue_status,
        worker_mode=settings.worker_mode,
    )
