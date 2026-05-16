from math import ceil
from pathlib import Path

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse

from app.core.config import get_settings
from app.models.schemas import PaginatedPresentations, PresentationResponse
from app.services import job_store
from app.services.pdf_service import ensure_pdf_for_presentation

router = APIRouter(prefix="/api/v1", tags=["presentations"])


def _safe_filename(name: str, ext: str) -> str:
    safe = "".join(c if c.isalnum() or c in " -_" else "_" for c in name).strip()
    return (safe or "presentation")[:80] + ext


@router.get("/presentations", response_model=PaginatedPresentations)
def list_presentations(
    page: int = Query(1, ge=1),
    limit: int | None = Query(None, ge=1, le=100),
    q: str | None = Query(None, max_length=200),
):
    settings = get_settings()
    page_size = limit or settings.presentations_page_size
    page_size = min(page_size, settings.presentations_page_size_max)
    items, total = job_store.list_presentations_page(page=page, limit=page_size, query=q)
    pages = max(1, ceil(total / page_size)) if total else 1
    return PaginatedPresentations(
        items=[job_store.presentation_to_response(i) for i in items],
        total=total,
        page=page,
        limit=page_size,
        pages=pages,
    )


@router.get("/presentations/all", response_model=list[PresentationResponse], deprecated=True)
def list_presentations_legacy(limit: int = Query(50, ge=1, le=100)):
    items = job_store.list_presentations(limit=limit)
    return [job_store.presentation_to_response(i) for i in items]


@router.get("/presentations/{presentation_id}", response_model=PresentationResponse)
def get_presentation(presentation_id: str):
    data = job_store.get_presentation(presentation_id)
    if not data:
        raise HTTPException(status_code=404, detail="Presentation not found")
    return job_store.presentation_to_response(data)


@router.delete("/presentations/{presentation_id}")
def delete_presentation(presentation_id: str):
    if not job_store.delete_presentation(presentation_id):
        raise HTTPException(status_code=404, detail="Presentation not found")
    return {"ok": True}


@router.get("/presentations/{presentation_id}/export/pptx")
def export_pptx(presentation_id: str):
    data = job_store.get_presentation(presentation_id)
    if not data or not data.get("pptx_path"):
        raise HTTPException(status_code=404, detail="PPTX not available")
    path = Path(data["pptx_path"])
    if not path.exists():
        raise HTTPException(status_code=404, detail="File missing")
    return FileResponse(
        path,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        filename=_safe_filename(data.get("title", "presentation"), ".pptx"),
        headers={"Content-Disposition": "attachment"},
    )


@router.get("/presentations/{presentation_id}/export/pdf")
def export_pdf(presentation_id: str):
    data = job_store.get_presentation(presentation_id)
    if not data:
        raise HTTPException(status_code=404, detail="Presentation not found")
    if data.get("status") != "completed":
        raise HTTPException(status_code=400, detail="Presentation not ready yet")

    try:
        path = ensure_pdf_for_presentation(data)
        job_store.update_presentation(presentation_id, pdf_path=str(path))
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {exc}") from exc

    return FileResponse(
        path,
        media_type="application/pdf",
        filename=_safe_filename(data.get("title", "presentation"), ".pdf"),
        headers={"Content-Disposition": "attachment"},
    )
