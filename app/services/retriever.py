from typing import Any

from app.core.logger import logger
from app.models.chunk_metadata import ChunkMetadata
from app.models.search_result import SearchResult
from app.models.search_response import SearchResponse
from app.services.embedder import EmbeddingService
from app.services.vector_store import VectorStore


class Retriever:
    """
    Service responsible for retrieving the most relevant chunks
    for a user query.
    """

    def __init__(
        self,
        embedding_service: EmbeddingService,
        vector_store: VectorStore,
    ) -> None:
        self.embedding_service = embedding_service
        self.vector_store = vector_store

    def retrieve(
        self,
        query: str,
        top_k: int | None = None,
        filters: dict[str, Any] | None = None,
    ) -> SearchResponse:
        """
        Retrieve the most relevant chunks for a query.

        Args:
            query:
                User question.

            top_k:
                Number of chunks to retrieve.

            filters:
                Optional metadata filters.

        Returns:
            SearchResponse
        """

        if not query.strip():
            raise ValueError("Query cannot be empty.")

        logger.info(
            "Searching knowledge base for query: %s",
            query,
        )

        query_embedding = self.embedding_service.embed(query)

        raw_results = self.vector_store.similarity_search(
            query_embedding=query_embedding,
            top_k=top_k,
            filters=filters,
        )

        search_results: list[SearchResult] = []

        ids = raw_results.get("ids", [[]])[0]
        documents = raw_results.get("documents", [[]])[0]
        metadatas = raw_results.get("metadatas", [[]])[0]
        distances = raw_results.get("distances", [[]])[0]

        for rank, (
            chunk_id,
            text,
            metadata,
            distance,
        ) in enumerate(
            zip(
                ids,
                documents,
                metadatas,
                distances,
            ),
            start=1,
        ):

            search_results.append(
                SearchResult(
                    chunk_id=chunk_id,
                    text=text,
                    metadata=ChunkMetadata(**metadata),
                    score=1 - distance,
                    rank=rank,
                )
            )

        logger.info(
            "Retrieved %d chunks.",
            len(search_results),
        )

        return SearchResponse(
            query=query,
            total_results=len(search_results),
            results=search_results,
        )