import json

from app.services import gemini_client


def run(topic: str, slides: dict) -> dict:
    prompt = f"""Topic: {topic}
Slides:
{json.dumps(slides, indent=2)}

If statistics, trends, or comparisons are relevant, return JSON with charts array.
Each chart: slide_index (0-based content slide), chart_type (bar|pie|line), title, labels, values, unit (optional).
If no charts needed, return {{"charts": []}}.
"""
    system = "You are a visual agent. Propose data visualizations only when justified by content. Return valid JSON only."
    return gemini_client.generate_json(prompt, system)
