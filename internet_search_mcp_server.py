"""
Custom Internet Search MCP Server.

Run directly:
    python internet_search_mcp_server.py

This server exposes one MCP tool:
    internet_search(query: str, max_results: int = 5)
"""

from __future__ import annotations

from typing import Any

from ddgs import DDGS
from mcp.server.fastmcp import FastMCP

from search_models import SearchResponse, SearchResult


mcp = FastMCP("Internet Search MCP Server", json_response=True)


def _safe_text(value: Any) -> str:
    """Convert possibly missing values into clean strings."""
    if value is None:
        return ""
    return str(value).strip()


def search_duckduckgo(query: str, max_results: int = 5) -> SearchResponse:
    """Search DuckDuckGo and return a structured Pydantic response."""
    query = query.strip()
    if not query:
        raise ValueError("query cannot be empty")

    max_results = max(1, min(int(max_results), 10))
    results: list[SearchResult] = []

    # ddgs is a lightweight DuckDuckGo search package.
    # It may fail if network is blocked, so we raise a helpful error.
    try:
        with DDGS(timeout=15) as ddgs:
            for item in ddgs.text(query, max_results=max_results):
                title = _safe_text(item.get("title"))
                url = _safe_text(item.get("href") or item.get("url"))
                snippet = _safe_text(item.get("body") or item.get("snippet"))

                if title and url:
                    results.append(
                        SearchResult(
                            title=title,
                            url=url,
                            snippet=snippet,
                        )
                    )
    except Exception as exc:  # noqa: BLE001 - show clean MCP error to caller
        raise RuntimeError(
            "DuckDuckGo search failed. Check your internet connection or try again later. "
            f"Original error: {exc}"
        ) from exc

    return SearchResponse(query=query, results_count=len(results), results=results)


@mcp.tool()
def internet_search(query: str, max_results: int = 5) -> dict[str, Any]:
    """
    Search the internet for a user query and return structured results.

    Args:
        query: The user question or search phrase.
        max_results: Number of search results to return. Minimum 1, maximum 10.

    Returns:
        A dictionary containing query, results_count, and a list of results.
        Each result has title, url, snippet, and source.
    """
    response = search_duckduckgo(query=query, max_results=max_results)
    return response.model_dump(mode="json")


if __name__ == "__main__":
    # stdio is ideal for local MCP clients such as PydanticAI and CrewAI.
    mcp.run(transport="stdio")
