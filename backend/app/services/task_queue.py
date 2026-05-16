import asyncio
import logging
from concurrent.futures import ThreadPoolExecutor

from app.core.config import get_settings

logger = logging.getLogger(__name__)

_executor: ThreadPoolExecutor | None = None
_redis_client = None

QUEUE_KEY = "research_ppt:jobs"


def _get_executor() -> ThreadPoolExecutor:
    global _executor
    if _executor is None:
        settings = get_settings()
        _executor = ThreadPoolExecutor(max_workers=settings.max_workers, thread_name_prefix="pipeline")
    return _executor


def _get_redis():
    global _redis_client
    if _redis_client is None:
        import redis

        _redis_client = redis.from_url(get_settings().redis_url, decode_responses=True)
    return _redis_client


def enqueue_pipeline(job_id: str) -> None:
    """Queue a pipeline job for async execution."""
    settings = get_settings()

    if settings.use_external_worker:
        if settings.use_redis_queue:
            _get_redis().lpush(QUEUE_KEY, job_id)
            logger.info("Enqueued job %s to Redis", job_id)
        else:
            raise RuntimeError("external worker mode requires REDIS_URL")
        return

    from app.agents.orchestrator import run_pipeline

    def _run() -> None:
        asyncio.run(run_pipeline(job_id))

    _get_executor().submit(_run)
    logger.info("Submitted job %s to thread pool", job_id)


def dequeue_blocking(timeout: int = 5) -> str | None:
    """Used by external worker process."""
    if not get_settings().use_redis_queue:
        return None
    result = _get_redis().brpop(QUEUE_KEY, timeout=timeout)
    if result:
        return result[1]
    return None


def shutdown_executor() -> None:
    global _executor
    if _executor:
        _executor.shutdown(wait=False, cancel_futures=True)
        _executor = None
