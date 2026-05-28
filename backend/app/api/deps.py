"""
Dependency injection for FastAPI endpoints.
Provides shared services to route handlers via Depends().
"""

from app.core.rag_engine import rag_engine, RAGEngine
from app.services.monitoring import monitoring_service, MonitoringService


async def get_rag_engine() -> RAGEngine:
    """Provide the RAG engine instance to route handlers."""
    return rag_engine


async def get_monitoring_service() -> MonitoringService:
    """Provide the monitoring service instance to route handlers."""
    return monitoring_service
