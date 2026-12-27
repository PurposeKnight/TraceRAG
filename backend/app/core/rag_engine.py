"""
Core RAG (Retrieval-Augmented Generation) engine.
Orchestrates the full pipeline: query → embed → retrieve → prompt → LLM → response.
"""

from app.core.mongodb_client import mongodb_client
from app.core.embeddings import embeddings_handler
from app.core.llm import llm_handler
from app.schemas import Citation, TokenUsage, ChatResponse
from app.utils.logger import logger, log_event, log_error
from app.utils.helpers import generate_request_id, get_utc_now, truncate_text
from app.config import settings
from app.core.local_knowledge import search as local_search
from typing import List, Dict, Any
import time


class RAGEngine:
    """
    Main RAG orchestration engine.
    Combines retrieval, prompt construction, and LLM generation
    into a single chat interface.
    """

    def __init__(self):
        self.embedding_handler = embeddings_handler
        self.llm_handler = llm_handler
        self.db_client = mongodb_client
        self.collection_name = "documents"

    def retrieve_documents(
        self, query: str, top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant documents using vector similarity search.

        Args:
            query: User's search query
            top_k: Maximum number of documents to retrieve

        Returns:
            List of document dicts with content, source, and score
        """
        log_event("retrieval_started", {"query": query[:100], "top_k": top_k})

        if settings.LOCAL_MODE or settings.LLM_PROVIDER == "local" or not settings.has_openai_key:
            results = local_search(query, top_k=top_k)
            log_event("local_retrieval_completed", {
                "query": query[:100],
                "num_results": len(results),
            })
            return results

        query_embedding = self.embedding_handler.embed_text(query)
        results = self.db_client.search_similar(
            self.collection_name,
            query_embedding,
            top_k=top_k,
        )

        log_event("retrieval_completed", {
            "query": query[:100],
            "num_results": len(results),
        })

        return results

    def build_prompt(
        self, query: str, documents: List[Dict[str, Any]]
    ) -> str:
        """
        Construct the LLM prompt by combining retrieved context with the user query.

        Args:
            query: User's original question
            documents: Retrieved relevant documents

        Returns:
            Formatted prompt string
        """
        if not documents:
            context = "No relevant documents were found."
        else:
            context_parts = []
            for i, doc in enumerate(documents, 1):
                source = doc.get("source", "Unknown")
                content = doc.get("content", "")
                context_parts.append(f"[Source {i}: {source}]\n{content}")
            context = "\n\n".join(context_parts)

        prompt = f"""Based on the following context, answer the question accurately and concisely.
If the context doesn't contain enough information to answer, say so honestly.
Always reference which source(s) you used.

Context:
{context}

Question: {query}

Answer:"""

        return prompt

    def chat(self, query: str, top_k: int = 5) -> ChatResponse:
        """
        Execute the full RAG pipeline for a user query.

        Pipeline steps:
        1. Embed the query
        2. Retrieve relevant documents
        3. Build context-enriched prompt
        4. Generate LLM response
        5. Package response with citations and metrics

        Args:
            query: User's question
            top_k: Number of documents to retrieve

        Returns:
            ChatResponse with answer, citations, latency, and token usage
        """
        request_id = generate_request_id()
        start_time = time.time()

        log_event("chat_started", {
            "request_id": request_id,
            "query": query[:100],
        })

        try:
            # Step 1: Retrieve relevant documents
            retrieved_docs = self.retrieve_documents(query, top_k)

            # Step 2: Build prompt with context
            prompt = self.build_prompt(query, retrieved_docs)

            # Step 3: Generate LLM response
            answer, token_usage = self.llm_handler.generate_response(prompt)

            # Step 4: Create citations from retrieved docs
            citations = [
                Citation(
                    source=doc.get("source", "Unknown"),
                    content=truncate_text(doc.get("content", ""), 200),
                    score=round(float(doc.get("score", 0.0)), 4),
                )
                for doc in retrieved_docs[:3]  # Top 3 citations
            ]

            latency_ms = (time.time() - start_time) * 1000

            response = ChatResponse(
                id=request_id,
                query=query,
                answer=answer,
                citations=citations,
                latency_ms=round(latency_ms, 2),
                tokens_used=TokenUsage(**token_usage),
                timestamp=get_utc_now(),
            )

            log_event("chat_completed", {
                "request_id": request_id,
                "latency_ms": round(latency_ms, 2),
                "num_citations": len(citations),
                "tokens": token_usage,
            })

            return response

        except Exception as e:
            log_error("chat_failed", e, {"request_id": request_id})
            raise


# Global singleton instance
rag_engine = RAGEngine()
