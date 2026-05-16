import json
import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import func, or_, select

from app.db.models import JobRow, PresentationRow
from app.db.session import session_scope
from app.models.schemas import AgentStep, JobStatus, PresentationResponse, ResearchRequest


def _dump(obj: Any) -> str:
    return json.dumps(obj, default=str)


def _load(raw: str, default: Any) -> Any:
    try:
        return json.loads(raw) if raw else default
    except json.JSONDecodeError:
        return default


def create_job(request: ResearchRequest) -> str:
    job_id = str(uuid.uuid4())
    presentation_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc)
    with session_scope() as session:
        session.add(
            JobRow(
                id=job_id,
                presentation_id=presentation_id,
                status=JobStatus.PENDING.value,
                message="Queued",
                request_json=_dump(request.model_dump()),
            )
        )
        session.add(
            PresentationRow(
                id=presentation_id,
                job_id=job_id,
                topic=request.topic,
                title=request.title or request.topic,
                mode=request.mode.value if hasattr(request.mode, "value") else str(request.mode),
                theme=request.theme.value if hasattr(request.theme, "value") else str(request.theme),
                status=JobStatus.PENDING.value,
                created_at=now,
            )
        )
    return job_id


def update_job(
    job_id: str,
    *,
    status: JobStatus | None = None,
    current_step: AgentStep | None = None,
    progress: int | None = None,
    message: str | None = None,
    error: str | None = None,
    artifact_key: str | None = None,
    artifact: Any = None,
) -> None:
    with session_scope() as session:
        row = session.get(JobRow, job_id)
        if not row:
            return
        if status is not None:
            row.status = status.value if hasattr(status, "value") else str(status)
        if current_step is not None:
            row.current_step = current_step.value if hasattr(current_step, "value") else str(current_step)
        if progress is not None:
            row.progress = progress
        if message is not None:
            row.message = message
        if error is not None:
            row.error = error
        if artifact_key and artifact is not None:
            artifacts = _load(row.artifacts_json, {})
            artifacts[artifact_key] = artifact
            row.artifacts_json = _dump(artifacts)
        row.updated_at = datetime.now(timezone.utc)


def update_presentation(presentation_id: str, **fields: Any) -> None:
    with session_scope() as session:
        row = session.get(PresentationRow, presentation_id)
        if not row:
            return
        if "slides" in fields:
            row.slides_json = _dump(fields.pop("slides"))
        if "sources" in fields:
            row.sources_json = _dump(fields.pop("sources"))
        if "status" in fields and hasattr(fields["status"], "value"):
            fields["status"] = fields["status"].value
        for key, val in fields.items():
            if hasattr(row, key):
                setattr(row, key, val)


def _job_to_dict(row: JobRow) -> dict[str, Any]:
    return {
        "job_id": row.id,
        "presentation_id": row.presentation_id,
        "status": row.status,
        "current_step": row.current_step,
        "progress": row.progress,
        "message": row.message,
        "error": row.error,
        "request": _load(row.request_json, {}),
        "artifacts": _load(row.artifacts_json, {}),
        "created_at": row.created_at.isoformat() if row.created_at else "",
    }


def _pres_to_dict(row: PresentationRow) -> dict[str, Any]:
    return {
        "id": row.id,
        "job_id": row.job_id,
        "topic": row.topic,
        "title": row.title,
        "mode": row.mode,
        "theme": row.theme,
        "status": row.status,
        "slides": _load(row.slides_json, []),
        "sources": _load(row.sources_json, []),
        "review_summary": row.review_summary or "",
        "pptx_path": row.pptx_path,
        "pdf_path": row.pdf_path,
        "created_at": row.created_at.isoformat() if row.created_at else "",
    }


def get_job(job_id: str) -> dict[str, Any] | None:
    with session_scope() as session:
        row = session.get(JobRow, job_id)
        return _job_to_dict(row) if row else None


def get_presentation(presentation_id: str) -> dict[str, Any] | None:
    with session_scope() as session:
        row = session.get(PresentationRow, presentation_id)
        return _pres_to_dict(row) if row else None


def list_presentations_page(
    page: int = 1,
    limit: int = 20,
    query: str | None = None,
) -> tuple[list[dict[str, Any]], int]:
    page = max(1, page)
    limit = max(1, min(limit, 100))
    offset = (page - 1) * limit

    with session_scope() as session:
        base = select(PresentationRow)
        count_q = select(func.count()).select_from(PresentationRow)

        if query and query.strip():
            q = f"%{query.strip().lower()}%"
            filt = or_(
                func.lower(PresentationRow.title).like(q),
                func.lower(PresentationRow.topic).like(q),
            )
            base = base.where(filt)
            count_q = count_q.where(filt)

        total = session.scalar(count_q) or 0
        rows = session.scalars(
            base.order_by(PresentationRow.created_at.desc()).offset(offset).limit(limit)
        ).all()
        return [_pres_to_dict(r) for r in rows], int(total)


def list_presentations(limit: int = 50) -> list[dict[str, Any]]:
    items, _ = list_presentations_page(page=1, limit=limit)
    return items


def delete_presentation(presentation_id: str) -> bool:
    with session_scope() as session:
        row = session.get(PresentationRow, presentation_id)
        if not row:
            return False
        job_id = row.job_id
        session.delete(row)
        if job_id:
            job = session.get(JobRow, job_id)
            if job:
                session.delete(job)
    return True


def presentation_to_response(data: dict[str, Any]) -> PresentationResponse:
    return PresentationResponse.model_validate(data)


def migrate_json_store_if_needed() -> int:
    """One-time import from legacy jobs.json / presentations.json."""
    from pathlib import Path

    from app.core.config import get_settings

    base = Path(get_settings().storage_path)
    jobs_file = base / "jobs.json"
    pres_file = base / "presentations.json"
    if not jobs_file.exists() and not pres_file.exists():
        return 0

    migrated = 0
    with session_scope() as session:
        if (session.scalar(select(func.count()).select_from(PresentationRow)) or 0) > 0:
            return 0

        jobs = _load(jobs_file.read_text(encoding="utf-8"), {}) if jobs_file.exists() else {}
        pres = _load(pres_file.read_text(encoding="utf-8"), {}) if pres_file.exists() else {}

        for jid, job in jobs.items():
            session.merge(
                JobRow(
                    id=jid,
                    presentation_id=job.get("presentation_id", ""),
                    status=job.get("status", "pending"),
                    current_step=job.get("current_step"),
                    progress=job.get("progress", 0),
                    message=job.get("message", ""),
                    error=job.get("error"),
                    request_json=_dump(job.get("request", {})),
                    artifacts_json=_dump(job.get("artifacts", {})),
                )
            )
            migrated += 1

        for pid, p in pres.items():
            session.merge(
                PresentationRow(
                    id=pid,
                    job_id=p.get("job_id", ""),
                    topic=p.get("topic", ""),
                    title=p.get("title", ""),
                    mode=p.get("mode", "academic"),
                    theme=p.get("theme", "modern"),
                    status=p.get("status", "pending"),
                    slides_json=_dump(p.get("slides", [])),
                    sources_json=_dump(p.get("sources", [])),
                    review_summary=p.get("review_summary", ""),
                    pptx_path=p.get("pptx_path"),
                    pdf_path=p.get("pdf_path"),
                )
            )
    return migrated
