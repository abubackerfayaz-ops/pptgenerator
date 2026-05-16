from typing import Any

from app.core.config import get_settings

_client = None


def get_supabase():
    global _client
    settings = get_settings()
    if not settings.supabase_url or not settings.supabase_service_key:
        return None
    if _client is None:
        from supabase import create_client

        _client = create_client(settings.supabase_url, settings.supabase_service_key)
    return _client


def save_project(user_id: str | None, data: dict[str, Any]) -> None:
    client = get_supabase()
    if not client or not user_id:
        return
    try:
        client.table("projects").insert({**data, "user_id": user_id}).execute()
    except Exception:
        pass


def list_user_projects(user_id: str, limit: int = 20) -> list[dict]:
    client = get_supabase()
    if not client or not user_id:
        return []
    try:
        resp = client.table("projects").select("*").eq("user_id", user_id).order("created_at", desc=True).limit(limit).execute()
        return resp.data or []
    except Exception:
        return []
