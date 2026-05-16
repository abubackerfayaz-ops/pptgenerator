import json

from app.services import gemini_client


def run(slides: list[dict], sources: list[dict]) -> dict:
    prompt = f"""Slides:
{json.dumps(slides, indent=2)}

Sources:
{json.dumps(sources, indent=2)}

Review for quality, missing citations, and hallucination risk.
Return JSON:
- review_summary: string
- slides: same slides with optional per-slide fields needs_source (bool), confidence (0-1), source_urls (list)
- flags: list of issue strings
"""
    system = "You are a reviewer agent focused on responsible AI and slide quality. Return valid JSON only."
    return gemini_client.generate_json(prompt, system)
