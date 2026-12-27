"""
Unit tests for FastAPI API endpoints.
Tests health, info, chat (with mocking), and metrics endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from app.main import app
from app.schemas import ChatResponse, TokenUsage, Citation
from datetime import datetime

client = TestClient(app)


class TestHealthEndpoint:
    """Tests for the /health endpoint."""

    def test_health_check_returns_200(self):
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_check_status_is_healthy(self):
        response = client.get("/health")
        data = response.json()
        assert data["status"] == "healthy"

    def test_health_check_has_version(self):
        response = client.get("/health")
        data = response.json()
        assert "version" in data
        assert data["version"] == "0.1.0"

    def test_health_check_has_timestamp(self):
        response = client.get("/health")
        data = response.json()
        assert "timestamp" in data


class TestInfoEndpoint:
    """Tests for the /info endpoint."""

    def test_info_returns_200(self):
        response = client.get("/info")
        assert response.status_code == 200

    def test_info_has_required_fields(self):
        response = client.get("/info")
        data = response.json()
        assert "name" in data
        assert "version" in data
        assert "phase" in data
        assert "features" in data

    def test_info_features_include_chat(self):
        response = client.get("/info")
        data = response.json()
        assert "chat" in data["features"]
        assert "vector-search" in data["features"]


class TestChatEndpoint:
    """Tests for the /chat endpoint."""

    def test_chat_missing_query_returns_422(self):
        """Missing required field should return validation error."""
        response = client.post("/chat", json={})
        assert response.status_code == 422

    def test_chat_empty_query_returns_422(self):
        """Empty query string should fail validation."""
        response = client.post("/chat", json={"query": ""})
        assert response.status_code == 422

    def test_chat_invalid_top_k_returns_422(self):
        """top_k out of range should fail validation."""
        response = client.post("/chat", json={"query": "test", "top_k": 0})
        assert response.status_code == 422

        response = client.post("/chat", json={"query": "test", "top_k": 100})
        assert response.status_code == 422

    @patch("app.api.routes.get_rag_engine")
    def test_chat_success(self, mock_get_engine):
        """Successful chat with mocked RAG engine."""
        mock_engine = MagicMock()
        mock_engine.chat.return_value = ChatResponse(
            id="test-id-123",
            query="What is RAG?",
            answer="RAG stands for Retrieval-Augmented Generation.",
            citations=[
                Citation(
                    source="RAG Fundamentals",
                    content="RAG combines retrieval with generation...",
                    score=0.92,
                )
            ],
            latency_ms=150.5,
            tokens_used=TokenUsage(
                input_tokens=100,
                output_tokens=50,
                total_tokens=150,
            ),
            timestamp=datetime.utcnow(),
        )

        # Override the dependency
        async def override_engine():
            return mock_engine

        app.dependency_overrides[
            __import__("app.api.deps", fromlist=["get_rag_engine"]).get_rag_engine
        ] = override_engine

        response = client.post("/chat", json={"query": "What is RAG?"})

        # Clean up override
        app.dependency_overrides.clear()

        assert response.status_code == 200
        data = response.json()
        assert "answer" in data
        assert "citations" in data
        assert "latency_ms" in data


class TestMetricsEndpoint:
    """Tests for the /metrics endpoint."""

    def test_metrics_returns_200(self):
        response = client.get("/metrics")
        assert response.status_code == 200

    def test_metrics_has_required_fields(self):
        response = client.get("/metrics")
        data = response.json()
        assert "total_requests" in data
        assert "total_tokens" in data
        assert "average_latency_ms" in data

    def test_recent_metrics_returns_200(self):
        response = client.get("/metrics/recent?limit=5")
        assert response.status_code == 200

    def test_recent_metrics_rejects_invalid_limit(self):
        response = client.get("/metrics/recent?limit=0")
        assert response.status_code == 422


class TestEvaluationEndpoint:
    """Tests for the deterministic evaluation baseline."""

    def test_evaluation_returns_metrics(self):
        response = client.post(
            "/evaluation",
            json={
                "batch_name": "smoke",
                "questions": ["What is RAG?"],
                "ground_truth_answers": ["RAG retrieves context"],
                "generated_answers": ["RAG retrieves context"],
                "contexts": [["RAG retrieves context from documents"]],
            },
        )
        assert response.status_code == 200
        assert response.json()["metrics"]["answer_relevance"] == 1.0

    def test_evaluation_rejects_mismatched_batches(self):
        response = client.post(
            "/evaluation",
            json={
                "batch_name": "invalid",
                "questions": ["Q1"],
                "ground_truth_answers": ["A1"],
                "generated_answers": ["A1", "A2"],
            },
        )
        assert response.status_code == 422
