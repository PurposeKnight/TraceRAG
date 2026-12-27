"""
FastAPI route handlers for the RAG Pipeline API.
Defines all HTTP endpoints: health, chat, info, and metrics.
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from app.api.deps import get_rag_engine, get_monitoring_service
from app.core.rag_engine import RAGEngine
from app.services.monitoring import MonitoringService
from app.schemas import (
    ChatRequest,
    ChatResponse,
    HealthResponse,
    EvaluationRequest,
    EvaluationResponse,
    EvaluationMetrics,
)
from app.services.evaluation import evaluation_service
from app.config import settings
from datetime import datetime
import logging

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/")
async def root():
    """Return a friendly landing response instead of a bare 404 at port 8000."""
    return {
        "name": "TraceRAG API",
        "status": "running",
        "mode": settings.LLM_PROVIDER,
        "frontend": "http://localhost:3000",
        "docs": "http://localhost:8000/docs",
        "health": "http://localhost:8000/health",
    }


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint.
    Returns API status, version, and current timestamp.
    """
    return HealthResponse(
        status="healthy",
        version=settings.API_VERSION,
        timestamp=datetime.utcnow(),
    )


@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(
    request: ChatRequest,
    rag_engine: RAGEngine = Depends(get_rag_engine),
    monitoring: MonitoringService = Depends(get_monitoring_service),
):
    """
    Main chat endpoint for RAG queries.

    Accepts a user query, retrieves relevant documents,
    generates an LLM response with citations, and returns
    the answer along with performance metrics.
    """
    try:
        response = rag_engine.chat(
            query=request.query,
            top_k=request.top_k,
        )

        # Record metrics
        monitoring.record_request(
            request_id=response.id,
            query=request.query,
            latency_ms=response.latency_ms,
            tokens_used=response.tokens_used.total_tokens,
            success=True,
        )

        return response

    except Exception as e:
        monitoring.record_request(
            request_id="failed",
            query=request.query,
            latency_ms=0,
            tokens_used=0,
            success=False,
        )
        logger.error(f"Chat error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process query: {str(e)}",
        )


@router.get("/info")
async def info():
    """
    API information endpoint.
    Returns metadata about the API including version and available features.
    """
    return {
        "name": settings.API_TITLE,
        "version": settings.API_VERSION,
        "phase": "1-MVP",
        "llm_provider": settings.LLM_PROVIDER,
        "llm_model": settings.OPENAI_MODEL,
        "embedding_model": settings.EMBEDDING_MODEL,
        "features": [
            "chat",
            "vector-search",
            "citations",
            "latency-tracking",
            "token-counting",
        ],
    }


@router.get("/metrics")
async def get_metrics(
    monitoring: MonitoringService = Depends(get_monitoring_service),
):
    """
    Get API usage metrics.
    Returns aggregated statistics about requests, latency, and token usage.
    """
    return monitoring.get_summary()


@router.get("/metrics/recent")
async def get_recent_metrics(
    limit: int = Query(default=10, ge=1, le=1000),
    monitoring: MonitoringService = Depends(get_monitoring_service),
):
    """
    Get recent request metrics.
    Returns the last N request metrics for debugging and monitoring.
    """
    return monitoring.get_recent_metrics(limit=limit)


@router.post("/evaluation", response_model=EvaluationResponse)
async def evaluate_batch(request: EvaluationRequest):
    """Evaluate generated answers using the dependency-free quality baseline."""
    result = evaluation_service.evaluate_batch(
        questions=request.questions,
        ground_truth_answers=request.ground_truth_answers,
        generated_answers=request.generated_answers,
        contexts=request.contexts,
    )
    return EvaluationResponse(
        batch_id=request.batch_name,
        timestamp=datetime.utcnow(),
        metrics=EvaluationMetrics(
            faithfulness=result["faithfulness"],
            answer_relevance=result["answer_relevance"],
            context_precision=result["context_precision"],
            context_recall=result["context_recall"],
        ),
        raw_results=result,
    )


@router.get("/evaluation/history")
async def evaluation_history():
    """Return evaluation batches recorded by this process."""
    return evaluation_service.get_history()
