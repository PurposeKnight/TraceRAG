"""
Embeddings handler using sentence-transformers.
Generates vector embeddings for text to enable semantic similarity search.
"""

from typing import Any, List
from app.config import settings
from app.utils.logger import logger, log_event


class EmbeddingsHandler:
    """Manages embedding model loading and text-to-vector conversion."""

    def __init__(self):
        self._model = None

    @property
    def model(self) -> Any:
        """Lazy-load the embedding model on first use."""
        if self._model is None:
            # Keep the heavyweight native dependency out of app startup and
            # tests that do not execute retrieval.
            from sentence_transformers import SentenceTransformer

            logger.info(f"Loading embedding model: {settings.EMBEDDING_MODEL}")
            self._model = SentenceTransformer(settings.EMBEDDING_MODEL)
            log_event("embedding_model_loaded", {
                "model": settings.EMBEDDING_MODEL,
                "dimension": settings.EMBEDDING_DIMENSION,
            })
        return self._model

    def embed_text(self, text: str) -> List[float]:
        """
        Generate embedding vector for a single text string.

        Args:
            text: Input text to embed

        Returns:
            List of floats representing the embedding vector
        """
        embedding = self.model.encode(text, convert_to_tensor=False)
        return embedding.tolist()

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for a batch of text strings.

        Args:
            texts: List of input texts

        Returns:
            List of embedding vectors
        """
        embeddings = self.model.encode(texts, convert_to_tensor=False)
        return [emb.tolist() for emb in embeddings]

    def get_dimension(self) -> int:
        """Return the embedding dimension for the loaded model."""
        return settings.EMBEDDING_DIMENSION


# Global singleton instance
embeddings_handler = EmbeddingsHandler()
