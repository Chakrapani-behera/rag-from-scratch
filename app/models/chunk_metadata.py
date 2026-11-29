from pydantic import BaseModel
class ChunkMetadata(BaseModel):
    document_id:str
    source:str
    page:int
    chunk_index:int
    