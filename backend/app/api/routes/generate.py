from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services import gemini_client
from app.services.generate_service import generate_presentation_content

router = APIRouter(tags=["generate"])


class GenerateRequest(BaseModel):
    topic: str = Field(..., min_length=2, max_length=500)


class GenerateResponse(BaseModel):
    title: str
    agenda: list[str]
    key_points: list[str]
    conclusion: str
    references: list[str]


@router.post("/generate", response_model=GenerateResponse)
def generate(body: GenerateRequest):
    """Direct Gemini generation — matches frontend / Windsurf spec."""
    if not gemini_client.is_configured():
        raise HTTPException(
            status_code=503,
            detail="GEMINI_API_KEY not configured. Add it to backend/.env and restart the server.",
        )
    try:
        data = generate_presentation_content(body.topic.strip())
        return GenerateResponse(**data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Generation failed: {exc}") from exc
