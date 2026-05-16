import json

from app.models.schemas import PresentationMode
from app.services import gemini_client


def run(topic: str, research: dict, mode: PresentationMode) -> dict:
    prompt = f"""Topic: {topic}
Presentation mode: {mode.value}
Research data:
{json.dumps(research, indent=2)}

Return JSON with:
- narrative: concise 2-3 paragraph summary
- sections: ordered section titles for the presentation
"""
    system = "You are a summarizer agent. Produce clear, mode-appropriate academic/business narrative. Return valid JSON only."
    return gemini_client.generate_json(prompt, system)
