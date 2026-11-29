from uuid import uuid4
from app.models.chunk import Chunk
from app.models.chunk_metadata import ChunkMetadata
from app.services.chunker import TextChunker
from app.services.embedder import EmbeddingService
from app.services.pdf_loader import PDFLoader
from app.services.vector_store import VectorStore


class IngestionService:

  def __init__(
      self,
      pdf_loader: PDFLoader,
      chunker: TextChunker,
      embedding_service: EmbeddingService,
      vector_store: VectorStore,
  ):
    self.pdf_loader = pdf_loader
    self.chunker = chunker
    self.embedding_service = embedding_service
    self.vector_store = vector_store

  def ingest(self, document_id: str, pdf_path):
    pages = self.pdf_loader.load(pdf_path)
    all_chunks = []
    for page in pages:
      chunks = self.chunker.split(page.text)
      for chunk_index, chunk_text in enumerate(chunks, start=1):
        metadata = ChunkMetadata(
            document_id=document_id,
            source=pdf_path.name,
            page=page.page_number,
            chunk_index=chunk_index,
        )
        chunk = Chunk(
            text=chunk_text, chunk_id=str(uuid4()), metadata=metadata
        )
        all_chunks.append(chunk)

    if all_chunks:
      texts = [chunk.text for chunk in all_chunks]
      embeddings = self.embedding_service.embed_documents(texts)
      self.vector_store.add_chunks(all_chunks, embeddings)

    return all_chunks