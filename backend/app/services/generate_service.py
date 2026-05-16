"""Single-shot Gemini generation for POST /generate."""

from app.services import gemini_client

SYSTEM = """You are an expert presentation researcher and slide writer.
Return valid JSON only. Be factual, structured, and professional."""


def generate_presentation_content(topic: str) -> dict:
    prompt = f"""Create a complete presentation outline for the topic: "{topic}"

Return JSON with exactly these fields:
{{
  "title": "presentation title string",
  "agenda": ["agenda item 1", "agenda item 2", ...],
  "key_points": ["detailed point 1", "detailed point 2", ... at least 6 points],
  "conclusion": "2-3 sentence conclusion",
  "references": ["Author/Source - brief description", ... at least 3 references]
}}
"""
    result = gemini_client.generate_json(prompt, SYSTEM)
    return {
        "title": result.get("title") or topic,
        "agenda": result.get("agenda") or [],
        "key_points": result.get("key_points") or [],
        "conclusion": result.get("conclusion") or "",
        "references": result.get("references") or [],
    }
