from typing import Any

import httpx

from app.core.config import get_settings


async def search_web(query: str, max_results: int = 5) -> list[dict[str, str]]:
    settings = get_settings()
    if settings.tavily_api_key:
        return await _tavily_search(query, max_results, settings.tavily_api_key)
    if settings.serpapi_key:
        return await _serpapi_search(query, max_results, settings.serpapi_key)
    return _mock_results(query)


async def _tavily_search(query: str, max_results: int, api_key: str) -> list[dict[str, str]]:
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(
            "https://api.tavily.com/search",
            json={"api_key": api_key, "query": query, "max_results": max_results},
        )
        resp.raise_for_status()
        data = resp.json()
    results: list[dict[str, str]] = []
    for item in data.get("results", []):
        results.append(
            {
                "url": item.get("url", ""),
                "title": item.get("title", "Untitled"),
                "snippet": item.get("content", "")[:500],
            }
        )
    return results


async def _serpapi_search(query: str, max_results: int, api_key: str) -> list[dict[str, str]]:
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.get(
            "https://serpapi.com/search",
            params={"q": query, "api_key": api_key, "engine": "google"},
        )
        resp.raise_for_status()
        data = resp.json()
    results: list[dict[str, str]] = []
    for item in data.get("organic_results", [])[:max_results]:
        results.append(
            {
                "url": item.get("link", ""),
                "title": item.get("title", "Untitled"),
                "snippet": item.get("snippet", "")[:500],
            }
        )
    return results


def _mock_results(query: str) -> list[dict[str, str]]:
    return [
        {
            "url": f"https://en.wikipedia.org/wiki/{query.replace(' ', '_')}",
            "title": f"{query} - Overview",
            "snippet": f"Foundational information about {query}.",
        },
        {
            "url": "https://example.com/research",
            "title": f"Latest research on {query}",
            "snippet": f"Recent studies and developments in {query}.",
        },
    ]
