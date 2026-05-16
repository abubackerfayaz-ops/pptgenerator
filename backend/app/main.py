from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.api.routes import collaboration, generate, health, presentations, research, voice
from app.core.config import get_settings
from app.core.rate_limit import limiter
from app.services.job_store import load_persisted
from app.services.task_queue import shutdown_executor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    load_persisted()
    settings = get_settings()
    gemini_status = "configured" if settings.gemini_api_key else "MISSING — set GEMINI_API_KEY in .env"
    logger.info("API ready — worker_mode=%s — Gemini: %s", settings.worker_mode, gemini_status)
    yield
    shutdown_executor()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Research PPT Intelligence Platform",
        description="Multi-agent autonomous research and presentation generation",
        version="1.1.0",
        lifespan=lifespan,
    )
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    @app.middleware("http")
    async def add_cache_headers(request: Request, call_next):
        response = await call_next(request)
        if request.url.path.startswith("/api/v1/presentations") and request.method == "GET":
            if "export" not in request.url.path:
                response.headers["Cache-Control"] = "private, max-age=10"
        return response

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(health.router)
    app.include_router(generate.router)
    app.include_router(research.router)
    app.include_router(presentations.router)
    app.include_router(voice.router)
    app.include_router(collaboration.router)
    return app


app = create_app()
