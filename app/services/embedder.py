from sentence_transformers import SentenceTransformer

from app.core.config import settings
from app.core.logger import logger


class EmbeddingService:
    """
    Service responsible for generating text embeddings.
    """

    def __init__(self) -> None:
        """
        Load the embedding model once during application startup.
        """

        logger.info(
            "Loading embedding model '%s'...",
            settings.EMBEDDING_MODEL,
        )

        try:
            self.model = SentenceTransformer(
                settings.EMBEDDING_MODEL
            )

            self.batch_size = settings.BATCH_SIZE

            logger.info(
                "Embedding model loaded successfully."
            )

        except Exception:
            logger.exception(
                "Failed to load embedding model."
            )
            raise

    def embed(self, text: str) -> list[float]:
        """
        Generate an embedding for a single text.
        """

        if not text.strip():
            raise ValueError("Text cannot be empty.")

        return self.embed_documents([text])[0]

    def embed_documents(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        """
        Generate embeddings for multiple texts.
        """

        if not texts:
            return []

        cleaned_texts = [
            text.strip()
            for text in texts
            if text.strip()
        ]

        if not cleaned_texts:
            raise ValueError(
                "No valid text found for embedding."
            )

        logger.debug(
            "Generating embeddings for %d chunks.",
            len(cleaned_texts),
        )

        try:

            embeddings = self.model.encode(
                cleaned_texts,
                batch_size=self.batch_size,
                convert_to_numpy=True,
                normalize_embeddings=True,
                #only direction not magnitude
                show_progress_bar=False,
                #jupiter do not show progress bar ui
            )

            logger.debug(
                "Generated %d embeddings.",
                len(cleaned_texts),
            )

            return embeddings.tolist()

        except Exception:
            logger.exception(
                "Embedding generation failed."
            )
            raise