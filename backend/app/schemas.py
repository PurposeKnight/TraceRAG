"""
Pydantic schemas defining API request/response contracts.
These models enforce validation and provide OpenAPI documentation.
"""

from pydantic import BaseModel, Field, field_validator, model_validator
from typing import List, Optional
from datetime import datetime


class Citation(BaseModel):
    """Citation from a retrieved document."""
    source: str
    content: str
    score: float  # Relevance score (0-1)


class ChatRequest(BaseModel):
    """User chat request payload."""
    query: str = Field(..., min_length=1, max_length=1000)
    session_id: Optional[str] = None
    top_k: int = Field(default=5, ge=1, le=20)

    @field_validator("query")
    @classmethod
    def query_must_contain_text(cls, value: str) -> str:
        """Reject whitespace-only queries while preserving the user's text."""
        if not value.strip():
            raise ValueError("query must contain non-whitespace characters")
        return value.strip()


class TokenUsage(BaseModel):
    """Token usage breakdown for an API call."""
    input_tokens: int
    output_tokens: int
    total_tokens: int


class ChatResponse(BaseModel):
    """Chat response with answer, citations, and performance metrics."""
    id: str
    query: str
    answer: str
    citations: List[Citation]
    latency_ms: float
    tokens_used: TokenUsage
    timestamp: datetime


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    timestamp: datetime


# Phase 2: Evaluation schemas
class EvaluationRequest(BaseModel):
    """Batch evaluation request for RAGAS."""
    questions: List[str]
    ground_truth_answers: List[str]
    generated_answers: List[str]
    contexts: Optional[List[List[str]]] = None
    batch_name: str

    @model_validator(mode="after")
    @classmethod
    def batch_lengths_must_match(cls, model):
        expected = len(model.questions)
        if len(model.ground_truth_answers) != expected or len(model.generated_answers) != expected:
            raise ValueError(
                "questions, ground_truth_answers, and generated_answers must have the same length"
            )
        if model.contexts is not None and len(model.contexts) != expected:
            raise ValueError("contexts must have one entry per question")
        return model


class EvaluationMetrics(BaseModel):
    """RAGAS evaluation metrics."""
    faithfulness: float
    answer_relevance: float
    context_precision: float
    context_recall: Optional[float] = None


class EvaluationResponse(BaseModel):
    """Evaluation response with metrics and raw results."""
    batch_id: str
    timestamp: datetime
    metrics: EvaluationMetrics
    raw_results: dict
