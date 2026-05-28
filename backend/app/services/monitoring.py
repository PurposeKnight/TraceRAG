"""
Monitoring service for tracking API metrics and performance.
Phase 1: Basic in-memory metrics
Phase 2: LangSmith integration
"""

from datetime import datetime
from typing import Dict, List, Any
from app.utils.logger import log_event
import threading


class MonitoringService:
    """
    Tracks request metrics, latency, and token usage.
    Thread-safe for concurrent request handling.
    """

    def __init__(self):
        self._lock = threading.Lock()
        self._metrics: List[Dict[str, Any]] = []
        self._request_count = 0
        self._total_tokens = 0
        self._total_latency_ms = 0.0

    def record_request(
        self,
        request_id: str,
        query: str,
        latency_ms: float,
        tokens_used: int,
        success: bool = True,
    ) -> None:
        """
        Record metrics for a single request.

        Args:
            request_id: Unique request identifier
            query: User query (truncated for privacy)
            latency_ms: Total request latency
            tokens_used: Total tokens consumed
            success: Whether the request succeeded
        """
        with self._lock:
            self._request_count += 1
            self._total_tokens += tokens_used
            self._total_latency_ms += latency_ms

            metric = {
                "request_id": request_id,
                "query_preview": query[:50],
                "latency_ms": latency_ms,
                "tokens_used": tokens_used,
                "success": success,
                "timestamp": datetime.utcnow().isoformat(),
            }
            self._metrics.append(metric)

            # Keep only last 1000 metrics in memory
            if len(self._metrics) > 1000:
                self._metrics = self._metrics[-1000:]

    def get_summary(self) -> Dict[str, Any]:
        """
        Get aggregated metrics summary.

        Returns:
            Dict with total requests, average latency, total tokens, etc.
        """
        with self._lock:
            avg_latency = (
                self._total_latency_ms / self._request_count
                if self._request_count > 0
                else 0
            )
            return {
                "total_requests": self._request_count,
                "total_tokens": self._total_tokens,
                "average_latency_ms": round(avg_latency, 2),
                "recent_requests": len(self._metrics),
            }

    def get_recent_metrics(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get the most recent request metrics."""
        with self._lock:
            return self._metrics[-limit:]


# Global singleton instance
monitoring_service = MonitoringService()
