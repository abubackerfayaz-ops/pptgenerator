import json

from app.services import gemini_client


def run(slides: list[dict]) -> dict:
    prompt = f"""Slides:
{json.dumps(slides, indent=2)}

For each slide return JSON slides array with:
- index (0-based)
- speaker_notes (paragraph for presenter)
- speaking_points (bullet list)
- estimated_seconds (integer)
"""
    system = "You are a speaker coach agent. Write clear presenter notes. Return valid JSON only."
    return gemini_client.generate_json(prompt, system)
