from app.services.embedder import EmbeddingService
from app.services.vector_store import VectorStore
from app.services.retriever import Retriever
from app.services.prompt_builder import PromptBuilder
from app.services.llm import LLMService
from app.services.pdf_loader import PDFLoader
from app.services.chunker import TextChunker
from app.services.ingestion_service import IngestionService
from app.services.rag_pipeline import RAGPipeline


# ----------------------------------------------------
# Shared Service Instances
# Created once when the application starts.
# ----------------------------------------------------

pdf_loader = PDFLoader()

chunker = TextChunker()

embedder =EmbeddingService()

vector_store = VectorStore()

retriever = Retriever(
    embedding_service=embedder,
    vector_store=vector_store,
)

prompt_builder = PromptBuilder()

llm_service = LLMService()


# ----------------------------------------------------
# Business Services
# ----------------------------------------------------

ingestion_service = IngestionService(
    pdf_loader=pdf_loader,
    chunker=chunker,
    embedding_service=embedder,
    vector_store=vector_store,
)

rag_pipeline = RAGPipeline(
    embeddingService=embedder,
    retriever=retriever,
    prompt_builder=prompt_builder,
    llm_service=llm_service,
)