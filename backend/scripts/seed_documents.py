"""
Database seeding script for Phase 1 development.
Inserts sample documents with embeddings into MongoDB for testing the RAG pipeline.

Usage:
    cd backend
    python -m scripts.seed_documents
"""

import sys
import os

# Add the backend directory to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.mongodb_client import mongodb_client
from app.core.embeddings import embeddings_handler
from datetime import datetime

# Sample documents covering various topics for testing
SAMPLE_DOCUMENTS = [
    {
        "title": "Introduction to RAG",
        "content": (
            "RAG (Retrieval-Augmented Generation) combines retrieval systems with "
            "language models to provide accurate, grounded answers with citations. "
            "It reduces hallucinations by anchoring LLM responses in factual documents. "
            "RAG is ideal for knowledge-intensive applications like customer support, "
            "legal research, and technical documentation search."
        ),
        "source": "RAG Fundamentals",
    },
    {
        "title": "Building RAG Systems",
        "content": (
            "A RAG system consists of three main components: a retriever (vector search), "
            "a reader (LLM), and an optional reranker. The retriever uses embeddings to "
            "find semantically similar documents. The reader generates natural language "
            "answers using the retrieved context. Vector databases like MongoDB Atlas, "
            "Pinecone, and Weaviate enable fast similarity search at scale."
        ),
        "source": "RAG Architecture Guide",
    },
    {
        "title": "Vector Embeddings Explained",
        "content": (
            "Vector embeddings are numerical representations of text that capture semantic "
            "meaning. Similar texts have embeddings that are close together in vector space. "
            "Embeddings are created using transformer models like BERT, GPT, or specialized "
            "models like sentence-transformers. The embedding dimension (e.g., 384, 768, 1536) "
            "affects both quality and performance."
        ),
        "source": "ML Embeddings Tutorial",
    },
    {
        "title": "FastAPI Best Practices",
        "content": (
            "FastAPI is a modern, high-performance Python web framework. Best practices include: "
            "use Pydantic models for request/response validation, leverage async/await for I/O-bound "
            "operations, implement dependency injection for clean architecture, add proper error "
            "handling with HTTPException, and document APIs with OpenAPI metadata."
        ),
        "source": "FastAPI Documentation",
    },
    {
        "title": "MongoDB Vector Search",
        "content": (
            "MongoDB Atlas Vector Search enables semantic search over embeddings stored in "
            "MongoDB collections. It supports approximate nearest neighbor (ANN) search "
            "using the HNSW algorithm. To use it, create a vector search index on your "
            "embedding field, then query using the $vectorSearch aggregation stage. "
            "It integrates seamlessly with existing MongoDB queries and filters."
        ),
        "source": "MongoDB Atlas Guide",
    },
    {
        "title": "LangChain Framework Overview",
        "content": (
            "LangChain is a framework for developing applications powered by language models. "
            "It provides abstractions for chains, agents, memory, and callbacks. Key components "
            "include: LLM wrappers for multiple providers, document loaders for various formats, "
            "text splitters for chunking, vector stores for retrieval, and prompt templates "
            "for structured LLM interactions."
        ),
        "source": "LangChain Documentation",
    },
    {
        "title": "Evaluation with RAGAS",
        "content": (
            "RAGAS (Retrieval Augmented Generation Assessment) is a framework for evaluating "
            "RAG pipelines. Key metrics include: Faithfulness (how grounded the answer is in "
            "context), Answer Relevance (how relevant the answer is to the question), Context "
            "Precision (how relevant the retrieved contexts are), and Context Recall (coverage "
            "of ground truth by retrieved context)."
        ),
        "source": "RAGAS Evaluation Guide",
    },
    {
        "title": "Prompt Engineering for RAG",
        "content": (
            "Effective prompt engineering for RAG systems involves: structuring context before "
            "the question, instructing the model to cite sources, handling cases where context "
            "is insufficient, using chain-of-thought reasoning for complex queries, and "
            "setting appropriate temperature values. A well-crafted system prompt significantly "
            "improves answer quality and reduces hallucination."
        ),
        "source": "Prompt Engineering Guide",
    },
]


def seed_documents():
    """Insert sample documents with embeddings into MongoDB."""
    print("🚀 Starting document seeding...")
    print(f"   Database: {mongodb_client.db.name}")
    print(f"   Collection: documents")
    print(f"   Documents to seed: {len(SAMPLE_DOCUMENTS)}")
    print()

    collection = mongodb_client.get_collection("documents")

    # Clear existing documents
    deleted = collection.delete_many({})
    print(f"🗑️  Cleared {deleted.deleted_count} existing documents")

    # Generate embeddings and insert
    print("📊 Generating embeddings...")
    for i, doc in enumerate(SAMPLE_DOCUMENTS, 1):
        embedding = embeddings_handler.embed_text(doc["content"])

        document = {
            **doc,
            "embedding": embedding,
            "created_at": datetime.utcnow(),
            "score": 0.0,
        }

        result = mongodb_client.insert_document("documents", document)
        print(f"   ✓ [{i}/{len(SAMPLE_DOCUMENTS)}] {doc['title']} (ID: {result[:12]}...)")

    # Create index
    print("\n📑 Creating vector index...")
    mongodb_client.create_vector_index("documents", "embedding")

    # Verify
    count = mongodb_client.count_documents("documents")
    print(f"\n✅ Successfully seeded {count} documents!")
    print("   Run the backend server to start querying.")


if __name__ == "__main__":
    seed_documents()
