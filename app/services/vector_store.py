from chromadb import PersistentClient
from typing import Any
from app.core.logger import logger
from app.core.config import settings
from app.models.chunk import Chunk
class VectorStore:
    """
    Service responsible for storing and retrieving vectors
    from ChromaDB.
    """
    def __init__(self)->None:
        """
        Initialize ChromaDB client and collection.
        """
        logger.info("Initializing ChromaDB...")
        try:
            self.client=PersistentClient(path=settings.CHROMA_DB_PATH)
            self.collection=self.client.get_or_create_collection(name=settings.COLLECTION_NAME)
            logger.info(
                "Connected to collection '%s'.",
                settings.COLLECTION_NAME,
            )
        except Exception:
            logger.exception(
                "Failed to initialize ChromaDB."
            )
            raise
    def _batch_chunks(self,chunks:list[Chunk],embeddings:list[list[float]],batch_size:int):
        for i in range(0,len(chunks),batch_size):
            yield(
                chunks[i:i+batch_size],
                embeddings[i:i+batch_size]
            )
    def health_check(self) -> bool:
        try:
            self.collection.count()
            return True
        except Exception:
            logger.exception(
                "Vector store health check failed."
            )
            return False
    def document_exists(self,document_id:str):

        result = self.collection.get(
            where={
                "document_id": document_id
            },
            limit=1,
        )

        return len(result["ids"]) > 0
        
    def add_chunks(self,chunks:list[Chunk],embeddings:list[list[float]])->None:
        """
        Store chunks and their embeddings.
        """
        if not chunks:
            return
        if len(chunks) != len(embeddings):
            raise ValueError(
                "Chunks and embeddings count must match."
            )
        try:
            for batch_chunks, batch_embeddings in self._batch_chunks(
            chunks,
            embeddings,
            batch_size=100,
            ):

                self.collection.add(
                    ids=[
                        chunk.chunk_id
                        for chunk in batch_chunks
                    ],
                    documents=[
                        chunk.text
                        for chunk in batch_chunks
                    ],
                    embeddings=batch_embeddings,
                    metadatas=[
                        chunk.metadata.model_dump()
                        for chunk in batch_chunks
                    ],
                )
        except Exception:
            logger.exception(
                "Failed to store vectors."
            )
            raise
   

    def similarity_search(
        self,
        query_embedding: list[float],
        top_k: int | None = None,
        filters: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Retrieve the most similar chunks.
        """
        try:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                where=filters,
                n_results=top_k or settings.TOP_K,
            )

            return results

        except Exception:
            logger.exception("Similarity search failed.")
            raise
    def delete_document(self,document_id:str)->None:
        """
        Delete all chunks belonging to a document.
        """
        if not self.document_exists(document_id):
            raise ValueError("document does not exist")
        try:
            self.collection.delete(
                where={
                    "document_id": document_id
                }
            )
        except Exception:
            logger.exception(
                "Failed to delete document."
            )
            raise
    def count(self) -> int:
        """
        Return total stored chunks.
        """

        try:
            return self.collection.count()

        except Exception:
            logger.exception(
                "Failed to count vectors."
            )
            raise
    