from app.core.logger import logger
from app.services.embedder import EmbeddingService
from app.services.llm import LLMService
from app.services.prompt_builder import PromptBuilder
from app.services.retriever import Retriever
from app.models.query_response import QueryResponse

class RAGPipeline:
    """
    End-to-end Retrieval-Augmented Generation pipeline.

    Flow:
        User Query
            ↓
        Embed Query
            ↓
        Retrieve Relevant Chunks
            ↓
        Build Prompt
            ↓
        Generate Answer
    """

    def __init__(self,embeddingService:EmbeddingService,
        retriever:Retriever,
        prompt_builder:PromptBuilder,
        llm_service:LLMService) -> None:
        self.embedder = embeddingService
        self.retriever = retriever
        self.prompt_builder = prompt_builder
        self.llm = llm_service

    def ask(
        self,
        query: str,
    ) -> str:
        """
        Answer a user question using RAG.

        Args:
            query:
                User question.

        Returns:
            Generated answer.
        """

        if not query.strip():
            raise ValueError(
                "Query cannot be empty."
            )

        logger.info(
            "Starting RAG pipeline."
        )

        try:

            # -------------------------
            # Generate query embedding
            # -------------------------

            # -------------------------
            # Retrieve relevant chunks
            # -------------------------
            search_response = self.retriever.retrieve(
                query=query,
            )

            # -------------------------
            # Build prompt
            # -------------------------
            prompt = self.prompt_builder.build(
                query=query,
                search_response=search_response,
            )

            # -------------------------
            # Generate answer
            # -------------------------
            answer = self.llm.generate(
                prompt
            )
            

            logger.info(
                "RAG pipeline completed successfully."
            )

            return QueryResponse(answer=answer,sources=search_response.results)

        except Exception:
            logger.exception(
                "RAG pipeline failed."
            )
            raise