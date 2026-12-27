"""
Tests for evaluation service (Phase 2 stub tests).
"""

import pytest
from app.services.evaluation import EvaluationService


class TestEvaluationService:
    """Test deterministic evaluation metrics."""

    def test_evaluate_batch_returns_metrics(self):
        service = EvaluationService()
        result = service.evaluate_batch(
            questions=["What is RAG?"],
            ground_truth_answers=["RAG is Retrieval-Augmented Generation"],
            generated_answers=["RAG stands for Retrieval-Augmented Generation"],
        )
        assert "faithfulness" in result
        assert "answer_relevance" in result
        assert "batch_size" in result
        assert result["batch_size"] == 1
        assert result["status"] == "heuristic"
        assert result["answer_relevance"] > 0

    def test_evaluate_batch_uses_contexts(self):
        service = EvaluationService()
        result = service.evaluate_batch(
            questions=["What is RAG?"],
            ground_truth_answers=["RAG retrieves context"],
            generated_answers=["RAG retrieves context"],
            contexts=[["RAG retrieves context from documents"]],
        )
        assert result["faithfulness"] > 0
        assert result["context_recall"] > 0

    def test_evaluate_batch_rejects_mismatched_lengths(self):
        service = EvaluationService()
        with pytest.raises(ValueError):
            service.evaluate_batch(["Q1"], ["A1"], ["A1", "A2"])

    def test_get_history_empty(self):
        service = EvaluationService()
        assert service.get_history() == []

    def test_get_history_after_evaluation(self):
        service = EvaluationService()
        service.evaluate_batch(
            questions=["Q1"],
            ground_truth_answers=["A1"],
            generated_answers=["A1"],
        )
        history = service.get_history()
        assert len(history) == 1
