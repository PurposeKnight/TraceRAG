"""Evaluation service with dependency-free, deterministic RAG quality metrics.

The service intentionally has no model/API dependency, so it can run in CI and
be used as a reliable baseline before optional RAGAS model-based evaluation.
"""

from typing import List, Dict, Any, Optional
import re
from app.utils.logger import log_event


class EvaluationService:
    """
    Evaluation service using RAGAS framework.
    Computes lexical proxy metrics suitable for smoke tests and regression
    tracking. RAGAS can be layered on later without changing the API contract.
    """

    def __init__(self):
        self._results: List[Dict[str, Any]] = []

    def evaluate_batch(
        self,
        questions: List[str],
        ground_truth_answers: List[str],
        generated_answers: List[str],
        contexts: Optional[List[List[str]]] = None,
    ) -> Dict[str, Any]:
        """
        Run RAGAS evaluation on a batch of QA pairs.

        Args:
            questions: List of questions
            ground_truth_answers: Expected correct answers
            generated_answers: RAG-generated answers
            contexts: Retrieved contexts for each question

        Returns:
            Dict with evaluation metrics
        """
        if not (len(questions) == len(ground_truth_answers) == len(generated_answers)):
            raise ValueError(
                "questions, ground_truth_answers, and generated_answers must have the same length"
            )
        if contexts is not None and len(contexts) != len(questions):
            raise ValueError("contexts must have one entry per question")

        log_event("evaluation_started", {
            "batch_size": len(questions),
        })

        contexts = contexts or [[] for _ in questions]
        answer_relevance = self._average_overlap(questions, generated_answers)
        context_recall = self._average_overlap(
            ground_truth_answers,
            [" ".join(context) for context in contexts],
        )
        faithfulness = self._average_overlap(
            generated_answers,
            [" ".join(context) for context in contexts],
        )
        context_precision = self._average_context_precision(
            ground_truth_answers, contexts
        )

        metrics = {
            "faithfulness": faithfulness,
            "answer_relevance": answer_relevance,
            "context_precision": context_precision,
            "context_recall": context_recall,
            "batch_size": len(questions),
            "status": "heuristic",
        }

        self._results.append(metrics)
        return metrics

    @staticmethod
    def _tokens(value: str) -> set[str]:
        return set(re.findall(r"[a-z0-9]+", value.lower()))

    @classmethod
    def _overlap(cls, left: str, right: str) -> float:
        left_tokens = cls._tokens(left)
        right_tokens = cls._tokens(right)
        if not left_tokens:
            return 0.0
        return len(left_tokens & right_tokens) / len(left_tokens)

    @classmethod
    def _average_overlap(cls, left: List[str], right: List[str]) -> float:
        if not left:
            return 0.0
        return round(sum(cls._overlap(a, b) for a, b in zip(left, right)) / len(left), 4)

    @classmethod
    def _average_context_precision(
        cls, answers: List[str], contexts: List[List[str]]
    ) -> float:
        if not answers:
            return 0.0
        scores = []
        for answer, documents in zip(answers, contexts):
            if not documents:
                scores.append(0.0)
                continue
            scores.append(sum(cls._overlap(answer, document) for document in documents) / len(documents))
        return round(sum(scores) / len(scores), 4)

    def get_history(self) -> List[Dict[str, Any]]:
        """Get all historical evaluation results."""
        return self._results


# Global singleton instance
evaluation_service = EvaluationService()
