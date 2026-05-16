import json

from app.models.schemas import PresentationMode
from app.services import gemini_client


def run(topic: str, summary: dict, mode: PresentationMode) -> dict:
    prompt = f"""Topic: {topic}
Mode: {mode.value}
Summary:
{json.dumps(summary, indent=2)}

Create a slide deck plan. Return JSON with slides array. Each slide:
- title: string
- bullets: list of 3-5 concise points
- layout: one of title, agenda, content, conclusion, references

Include: title slide, agenda, 4-8 content slides, conclusion, references.
"""
    system = "You are a slide planner agent. Structure professional presentations. Return valid JSON only."
    return gemini_client.generate_json(prompt, system)
