from pydantic import BaseModel
from app.models.search_result import SearchResult
class SearchResponse(BaseModel):
    query:str
    total_results:int
    results:list[SearchResult]