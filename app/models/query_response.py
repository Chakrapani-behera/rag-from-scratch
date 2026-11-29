from pydantic import BaseModel

from app.models.search_result import SearchResult


class QueryResponse(BaseModel):
    answer: str
    sources: list[SearchResult]