"""Web search tool for the RAG agent — fetches external game guides and tips."""

import logging
import os
from typing import Optional

import requests

logger = logging.getLogger(__name__)

SEARCH_SUFFIX = "Pokémon Let's Go Pikachu Évoli"


def search_web(query: str, max_results: int = 3) -> list[dict]:
    """Search the web for Pokemon Let's Go related content.

    Uses a search API (SearXNG or similar) to find relevant pages,
    then extracts text content.
    """
    search_url = os.getenv("SEARCH_API_URL")
    if not search_url:
        logger.warning("SEARCH_API_URL not configured, web search disabled")
        return []

    try:
        full_query = f"{query} {SEARCH_SUFFIX}"
        response = requests.get(
            search_url,
            params={
                "q": full_query,
                "format": "json",
                "categories": "general",
                "language": "fr",
            },
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()

        results = []
        for item in data.get("results", [])[:max_results]:
            results.append({
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "content": item.get("content", "")[:500],
            })

        return results

    except Exception as e:
        logger.error("Web search failed: %s", e)
        return []
