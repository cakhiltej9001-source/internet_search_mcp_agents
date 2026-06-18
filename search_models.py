"""Pydantic models for structured internet search results."""

from pydantic import BaseModel, Field, HttpUrl


class SearchResult(BaseModel):
    title: str = Field(..., description="Title of the search result")
    url: HttpUrl | str = Field(..., description="URL of the search result")
    snippet: str = Field(..., description="Short text snippet/description from the search result")
    source: str = Field(default="DuckDuckGo", description="Search provider used")


class SearchResponse(BaseModel):
    query: str = Field(..., description="Original user search query")
    results_count: int = Field(..., description="Number of results returned")
    results: list[SearchResult] = Field(default_factory=list)
