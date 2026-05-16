"""Run: python -m app.worker (requires REDIS_URL and WORKER_MODE=external)"""

import asyncio
import logging
import sys

from app.agents.orchestrator import run_pipeline
from app.core.config import get_settings
from app.db.session import init_db
from app.services.job_store import load_persisted
from app.services.task_queue import dequeue_blocking

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("worker")


def main() -> None:
    settings = get_settings()
    if not settings.use_redis_queue:
        logger.error("Worker requires REDIS_URL to be set")
        sys.exit(1)

    load_persisted()
    init_db()
    logger.info("Pipeline worker started (Redis queue)")

    while True:
        job_id = dequeue_blocking(timeout=10)
        if not job_id:
            continue
        logger.info("Processing job %s", job_id)
        try:
            asyncio.run(run_pipeline(job_id))
            logger.info("Completed job %s", job_id)
        except Exception as exc:
            logger.exception("Job %s failed: %s", job_id, exc)


if __name__ == "__main__":
    main()
