import json

from app.models.schemas import SourceItem
from app.services import gemini_client, tavily_client


async def run(topic: str) -> dict:
    raw_sources = await tavily_client.search_web(topic, max_results=6)
    prompt = f"""Topic: {topic}

Web search results:
{json.dumps(raw_sources, indent=2)}

Return JSON with:
- key_points: list of unique factual bullet strings (deduplicated)
- sources: list of {{url, title, snippet}} from the search results
"""
    system = "You are a research agent. Extract factual key points and preserve source attribution. Return valid JSON only."
    result = gemini_client.generate_json(prompt, system)
    sources = [SourceItem(**s) for s in result.get("sources", raw_sources)]
    if not sources and raw_sources:
        sources = [SourceItem(**s) for s in raw_sources]
    return {
        "key_points": result.get("key_points", []),
        "sources": [s.model_dump() for s in sources],
    }
