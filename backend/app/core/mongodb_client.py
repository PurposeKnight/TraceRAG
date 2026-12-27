"""
MongoDB client for document storage and vector similarity search.
Handles connection management, CRUD operations, and vector search queries.
"""

from pymongo import MongoClient
from pymongo.collection import Collection
from app.config import settings
from app.utils.logger import logger, log_event, log_error
from typing import Optional, List, Dict, Any


class MongoDBClient:
    """MongoDB connection manager and operations handler."""

    def __init__(self):
        self.client: Optional[MongoClient] = None
        self.db = None
        self._connect()

    def _connect(self) -> None:
        """Establish MongoDB connection."""
        try:
            self.client = MongoClient(
                settings.MONGODB_URI,
                serverSelectionTimeoutMS=settings.MONGODB_CONNECT_TIMEOUT_MS,
            )
            self.db = self.client[settings.MONGODB_DB_NAME]
            log_event("mongodb_connected", {
                "database": settings.MONGODB_DB_NAME,
                "uri": settings.MONGODB_URI[:30] + "...",
                "connection": "lazy",
            })
        except Exception as e:
            log_error("mongodb_connection_failed", e)
            # Don't raise - allow app to start even without DB for dev
            logger.warning(f"MongoDB not available: {e}. Running in degraded mode.")

    def get_collection(self, collection_name: str) -> Collection:
        """Get a MongoDB collection by name."""
        if self.db is None:
            raise RuntimeError("MongoDB is unavailable")
        return self.db[collection_name]

    def create_vector_index(
        self, collection_name: str, vector_field: str = "embedding"
    ) -> None:
        """
        Create a vector search index on the specified collection.
        For local MongoDB, uses a basic index. For Atlas, configure via UI.
        """
        collection = self.get_collection(collection_name)
        try:
            collection.create_index([(vector_field, 1)])
            log_event("vector_index_created", {
                "collection": collection_name,
                "field": vector_field,
            })
        except Exception as e:
            log_error("vector_index_creation_failed", e, {
                "collection": collection_name,
            })

    def insert_document(
        self, collection_name: str, document: Dict[str, Any]
    ) -> str:
        """
        Insert a single document into the specified collection.

        Args:
            collection_name: Target collection
            document: Document dict (should include 'content', 'embedding', etc.)

        Returns:
            Inserted document ID as string
        """
        collection = self.get_collection(collection_name)
        result = collection.insert_one(document)
        return str(result.inserted_id)

    def insert_many_documents(
        self, collection_name: str, documents: List[Dict[str, Any]]
    ) -> List[str]:
        """Insert multiple documents at once."""
        collection = self.get_collection(collection_name)
        result = collection.insert_many(documents)
        return [str(doc_id) for doc_id in result.inserted_ids]

    def search_similar(
        self,
        collection_name: str,
        embedding: List[float],
        top_k: int = 5,
    ) -> List[Dict[str, Any]]:
        """
        Perform vector similarity search.

        For Phase 1 (local MongoDB), falls back to returning all documents.
        For Atlas, uses $vectorSearch aggregation pipeline.

        Args:
            collection_name: Collection to search
            embedding: Query embedding vector
            top_k: Number of results to return

        Returns:
            List of matching documents with scores
        """
        if self.db is None:
            logger.warning("Skipping vector search because MongoDB is unavailable")
            return []

        collection = self.get_collection(collection_name)

        # Try Atlas Vector Search first
        pipeline = [
            {
                "$search": {
                    "index": "vector_index",
                    "knnBeta": {
                        "vector": embedding,
                        "path": "embedding",
                        "k": top_k,
                    },
                }
            },
            {"$limit": top_k},
            {
                "$project": {
                    "content": 1,
                    "source": 1,
                    "title": 1,
                    "score": {"$meta": "searchScore"},
                }
            },
        ]

        try:
            results = list(collection.aggregate(pipeline))
            if results:
                return results
        except Exception:
            pass

        # Fallback: return all documents (Phase 1 local dev workaround)
        try:
            docs = list(collection.find(
                {},
                {"content": 1, "source": 1, "title": 1, "score": 1}
            ).limit(top_k))
            # Add default score for fallback results
            for doc in docs:
                doc["score"] = doc.get("score", 0.75)
                doc["_id"] = str(doc["_id"])
            return docs
        except Exception as e:
            log_error("search_failed", e)
            return []

    def count_documents(self, collection_name: str) -> int:
        """Get the total count of documents in a collection."""
        if self.db is None:
            return 0
        return self.get_collection(collection_name).count_documents({})

    def close(self) -> None:
        """Close MongoDB connection."""
        if self.client:
            self.client.close()
            log_event("mongodb_disconnected", {})


# Global singleton instance
mongodb_client = MongoDBClient()
