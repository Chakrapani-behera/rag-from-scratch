from app.models.chunk_metadata import ChunkMetadata
from pydantic import BaseModel
class SearchResult(BaseModel):
    chunk_id:str
    text:str
    metadata:ChunkMetadata
    score:float
    rank:int