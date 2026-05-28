"""
Tests for the RAG engine core logic.
Tests prompt building and document processing (no external deps required).
"""

import pytest
from app.schemas import Citation, TokenUsage, ChatResponse


class TestPromptBuilding:
    """Test RAG prompt construction logic."""

    def test_build_prompt_with_documents(self):
        """Prompt should include context from documents."""
        from app.core.rag_engine import RAGEngine
        engine = RAGEngine()

        documents = [
            {"source": "Doc1", "content": "RAG is Retrieval-Augmented Generation."},
            {"source": "Doc2", "content": "Vector search enables semantic matching."},
        ]

        prompt = engine.build_prompt("What is RAG?", documents)

        assert "What is RAG?" in prompt
        assert "RAG is Retrieval-Augmented Generation" in prompt
        assert "Vector search enables semantic matching" in prompt
        assert "Doc1" in prompt
        assert "Doc2" in prompt

    def test_build_prompt_with_empty_documents(self):
        """Prompt should handle empty document list gracefully."""
        from app.core.rag_engine import RAGEngine
        engine = RAGEngine()

        prompt = engine.build_prompt("What is RAG?", [])

        assert "What is RAG?" in prompt
        assert "No relevant documents" in prompt

    def test_build_prompt_with_missing_fields(self):
        """Prompt should handle documents with missing fields."""
        from app.core.rag_engine import RAGEngine
        engine = RAGEngine()

        documents = [
            {"content": "Some content"},  # Missing 'source'
            {"source": "Doc2"},  # Missing 'content'
        ]

        prompt = engine.build_prompt("test query", documents)
        assert "test query" in prompt
        assert "Unknown" in prompt  # Default source


class TestSchemaValidation:
    """Test Pydantic schema validation."""

    def test_citation_model(self):
        citation = Citation(source="test.pdf", content="test content", score=0.95)
        assert citation.source == "test.pdf"
        assert citation.score == 0.95

    def test_token_usage_model(self):
        usage = TokenUsage(input_tokens=100, output_tokens=50, total_tokens=150)
        assert usage.total_tokens == 150

    def test_chat_request_validation(self):
        from app.schemas import ChatRequest

        # Valid request
        req = ChatRequest(query="What is RAG?")
        assert req.query == "What is RAG?"
        assert req.top_k == 5  # Default

        # Custom top_k
        req = ChatRequest(query="test", top_k=10)
        assert req.top_k == 10

    def test_chat_request_invalid_top_k(self):
        from app.schemas import ChatRequest

        with pytest.raises(Exception):
            ChatRequest(query="test", top_k=0)

        with pytest.raises(Exception):
            ChatRequest(query="test", top_k=100)
