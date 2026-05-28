"""
Tests for evaluation service (Phase 2 stub tests).
"""

import pytest
from app.services.evaluation import EvaluationService


class TestEvaluationService:
    """Test the evaluation service stub."""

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
