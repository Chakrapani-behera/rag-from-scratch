from pydantic import BaseModel
from app.models.chunk_metadata import ChunkMetadata

class Chunk(BaseModel):
    chunk_id:str
    text:str
    metadata:ChunkMetadata
    