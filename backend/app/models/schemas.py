from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class PresentationMode(str, Enum):
    ACADEMIC = "academic"
    STARTUP_PITCH = "startup_pitch"
    CORPORATE = "corporate"
    TECHNICAL_SEMINAR = "technical_seminar"
    RESEARCH_PAPER = "research_paper"
    INVESTOR_PITCH = "investor_pitch"


class ThemeName(str, Enum):
    MODERN = "modern"
    DARK = "dark"
    MINIMAL = "minimal"
    ACADEMIC = "academic"
    CORPORATE = "corporate"


class AgentStep(str, Enum):
    RESEARCH = "research"
    SUMMARIZER = "summarizer"
    SLIDE_PLANNER = "slide_planner"
    VISUAL = "visual"
    SPEAKER = "speaker"
    REVIEWER = "reviewer"
    PPT_GENERATION = "ppt_generation"
    COMPLETED = "completed"
    FAILED = "failed"


class JobStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class SourceItem(BaseModel):
    url: str
    title: str
    snippet: str
    cited_on_slide: int | None = None


class ChartSpec(BaseModel):
    slide_index: int
    chart_type: str
    title: str
    labels: list[str]
    values: list[float]
    unit: str | None = None


class SlideItem(BaseModel):
    index: int
    layout: str = "content"
    title: str
    bullets: list[str] = Field(default_factory=list)
    speaker_notes: str = ""
    speaking_points: list[str] = Field(default_factory=list)
    estimated_seconds: int = 60
    source_urls: list[str] = Field(default_factory=list)
    needs_source: bool = False
    confidence: float = 1.0
    chart: ChartSpec | None = None


class ResearchRequest(BaseModel):
    topic: str = Field(..., min_length=2, max_length=500)
    mode: PresentationMode = PresentationMode.ACADEMIC
    theme: ThemeName = ThemeName.MODERN
    title: str | None = None
    user_id: str | None = None


class JobResponse(BaseModel):
    job_id: str
    status: JobStatus
    current_step: AgentStep | None = None
    progress: int = 0
    message: str = ""
    presentation_id: str | None = None
    error: str | None = None


class PresentationResponse(BaseModel):
    id: str
    topic: str
    title: str
    mode: PresentationMode
    theme: ThemeName
    status: JobStatus
    slides: list[SlideItem] = Field(default_factory=list)
    sources: list[SourceItem] = Field(default_factory=list)
    review_summary: str = ""
    pptx_path: str | None = None
    pdf_path: str | None = None


class PaginatedPresentations(BaseModel):
    items: list[PresentationResponse]
    total: int
    page: int
    limit: int
    pages: int


class VoiceAnalyzeRequest(BaseModel):
    transcript: str = Field(..., min_length=10)
    slide_count: int = 1


class VoiceAnalyzeResponse(BaseModel):
    confidence_score: float
    filler_word_count: int
    filler_words: list[str]
    words_per_minute: float
    pacing_feedback: str
    suggestions: list[str]


class HealthResponse(BaseModel):
    status: str
    service: str
    database: str
    queue: str
    worker_mode: str
