"""
Retrieval service for advanced vector search operations.
Extends the basic MongoDB search with filtering and reranking (Phase 2).
"""

from app.core.mongodb_client import mongodb_client
from app.core.embeddings import embeddings_handler
from app.utils.logger import log_event
from typing import List, Dict, Any, Optional


class RetrievalService:
    """
    Advanced retrieval service with filtering and result processing.
    Phase 1: Basic vector search
    Phase 2: Reranking, metadata filtering, hybrid search
    """

    def __init__(self):
        self.db_client = mongodb_client
        self.embedding_handler = embeddings_handler
        self.collection_name = "documents"

    def search(
        self,
        query: str,
        top_k: int = 5,
        source_filter: Optional[str] = None,
        min_score: float = 0.0,
    ) -> List[Dict[str, Any]]:
        """
        Search for documents matching the query.

        Args:
            query: Search query text
            top_k: Max results to return
            source_filter: Optional filter by source name
            min_score: Minimum relevance score threshold

        Returns:
            Filtered and scored document list
        """
        query_embedding = self.embedding_handler.embed_text(query)

        results = self.db_client.search_similar(
            self.collection_name,
            query_embedding,
            top_k=top_k * 2,  # Over-fetch for filtering
        )

        # Apply filters
        if source_filter:
            results = [
                r for r in results
                if r.get("source", "").lower() == source_filter.lower()
            ]

        if min_score > 0:
            results = [
                r for r in results
                if float(r.get("score", 0)) >= min_score
            ]

        # Trim to requested top_k
        results = results[:top_k]

        log_event("retrieval_search", {
            "query": query[:100],
            "top_k": top_k,
            "results_returned": len(results),
            "source_filter": source_filter,
        })

        return results

    def get_document_count(self) -> int:
        """Get total number of indexed documents."""
        return self.db_client.count_documents(self.collection_name)

    def get_available_sources(self) -> List[str]:
        """Get a list of all unique document sources."""
        collection = self.db_client.get_collection(self.collection_name)
        return collection.distinct("source")


# Global singleton instance
retrieval_service = RetrievalService()
