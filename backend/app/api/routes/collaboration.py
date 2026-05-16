from fastapi import APIRouter

from app.services import job_store

router = APIRouter(prefix="/api/v1", tags=["collaboration"])


@router.get("/collaboration/{presentation_id}/state")
def get_collaboration_state(presentation_id: str):
    """Realtime collaboration stub — clients poll or use Supabase Realtime in production."""
    pres = job_store.get_presentation(presentation_id)
    if not pres:
        from fastapi import HTTPException

        raise HTTPException(status_code=404, detail="Presentation not found")
    return {
        "presentation_id": presentation_id,
        "active_users": [],
        "locked_slide": None,
        "last_updated": pres.get("created_at"),
        "message": "Connect Supabase Realtime for live multi-user editing.",
    }
