import asyncio
from typing import Any

from app.agents import (
    research_agent,
    reviewer_agent,
    slide_planner_agent,
    speaker_agent,
    summarizer_agent,
    visual_agent,
)
from app.models.schemas import AgentStep, JobStatus, PresentationMode, ResearchRequest, SlideItem, SourceItem, ThemeName
from app.services import job_store
from app.services.citation_service import attach_citations
from app.services.ppt_generator import generate_pptx
from app.services.pdf_service import generate_pdf_from_pptx, generate_pdf_from_slides


def _merge_slides(
    planned: list[dict],
    speaker_data: dict,
    visual_data: dict,
    review_data: dict,
) -> list[SlideItem]:
    charts = {c.get("slide_index", -1): c for c in visual_data.get("charts", [])}
    speaker_by_index = {s.get("index", i): s for i, s in enumerate(speaker_data.get("slides", []))}
    review_slides = {s.get("index", i): s for i, s in enumerate(review_data.get("slides", []))}

    slides: list[SlideItem] = []
    for i, raw in enumerate(planned):
        sp = speaker_by_index.get(i, {})
        rv = review_slides.get(i, {})
        chart_raw = charts.get(i)
        chart = None
        if chart_raw:
            from app.models.schemas import ChartSpec

            chart = ChartSpec(**chart_raw)
        slides.append(
            SlideItem(
                index=i,
                layout=raw.get("layout", "content"),
                title=raw.get("title", f"Slide {i + 1}"),
                bullets=raw.get("bullets", []),
                speaker_notes=sp.get("speaker_notes", ""),
                speaking_points=sp.get("speaking_points", []),
                estimated_seconds=sp.get("estimated_seconds", 60),
                source_urls=rv.get("source_urls", raw.get("source_urls", [])),
                needs_source=rv.get("needs_source", False),
                confidence=float(rv.get("confidence", 1.0)),
                chart=chart,
            )
        )
    return slides


async def run_pipeline(job_id: str) -> None:
    job = job_store.get_job(job_id)
    if not job:
        return
    req = ResearchRequest(**job["request"])
    presentation_id = job["presentation_id"]

    steps = [
        (AgentStep.RESEARCH, 10),
        (AgentStep.SUMMARIZER, 25),
        (AgentStep.SLIDE_PLANNER, 45),
        (AgentStep.VISUAL, 60),
        (AgentStep.SPEAKER, 75),
        (AgentStep.REVIEWER, 85),
        (AgentStep.PPT_GENERATION, 95),
    ]

    try:
        job_store.update_job(job_id, status=JobStatus.RUNNING, message="Starting pipeline")

        job_store.update_job(
            job_id, current_step=AgentStep.RESEARCH, progress=10, message="Researching topic"
        )
        research = await research_agent.run(req.topic)
        job_store.update_job(job_id, artifact_key="research", artifact=research)

        job_store.update_job(
            job_id, current_step=AgentStep.SUMMARIZER, progress=25, message="Summarizing findings"
        )
        summary = summarizer_agent.run(req.topic, research, req.mode)
        job_store.update_job(job_id, artifact_key="summary", artifact=summary)

        job_store.update_job(
            job_id, current_step=AgentStep.SLIDE_PLANNER, progress=45, message="Planning slides"
        )
        plan = slide_planner_agent.run(req.topic, summary, req.mode)
        planned_slides = plan.get("slides", [])
        job_store.update_job(job_id, artifact_key="plan", artifact=plan)

        job_store.update_job(
            job_id, current_step=AgentStep.VISUAL, progress=60, message="Generating chart ideas"
        )
        visual = visual_agent.run(req.topic, plan)
        job_store.update_job(job_id, artifact_key="visual", artifact=visual)

        job_store.update_job(
            job_id, current_step=AgentStep.SPEAKER, progress=75, message="Writing speaker notes"
        )
        speaker = speaker_agent.run(planned_slides)
        job_store.update_job(job_id, artifact_key="speaker", artifact=speaker)

        job_store.update_job(
            job_id, current_step=AgentStep.REVIEWER, progress=85, message="Reviewing quality"
        )
        review = reviewer_agent.run(planned_slides, research.get("sources", []))
        job_store.update_job(job_id, artifact_key="review", artifact=review)

        slides = _merge_slides(planned_slides, speaker, visual, review)
        sources = [SourceItem(**s) for s in research.get("sources", [])]
        slides = attach_citations(slides, sources)
        title = req.title or req.topic

        job_store.update_job(
            job_id, current_step=AgentStep.PPT_GENERATION, progress=95, message="Building presentation"
        )
        pptx_path = generate_pptx(
            presentation_id=presentation_id,
            title=title,
            topic=req.topic,
            slides=slides,
            sources=sources,
            theme=req.theme,
        )
        pdf_path = generate_pdf_from_slides(
            presentation_id=presentation_id,
            title=title,
            topic=req.topic,
            slides=slides,
            sources=sources,
        )
        if not pdf_path.exists():
            pdf_path = generate_pdf_from_pptx(pptx_path, presentation_id) or pdf_path

        job_store.update_presentation(
            presentation_id,
            title=title,
            status=JobStatus.COMPLETED,
            slides=[s.model_dump() for s in slides],
            sources=[s.model_dump() for s in sources],
            review_summary=review.get("review_summary", ""),
            pptx_path=str(pptx_path),
            pdf_path=str(pdf_path) if pdf_path else None,
        )
        job_store.update_job(
            job_id,
            status=JobStatus.COMPLETED,
            current_step=AgentStep.COMPLETED,
            progress=100,
            message="Presentation ready",
        )
    except Exception as exc:
        job_store.update_job(
            job_id,
            status=JobStatus.FAILED,
            current_step=AgentStep.FAILED,
            error=str(exc),
            message="Pipeline failed",
        )
        job_store.update_presentation(presentation_id, status=JobStatus.FAILED)

