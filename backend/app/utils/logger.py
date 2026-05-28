"""
Structured logging utility for the RAG Pipeline.
Provides consistent JSON-formatted log output for observability.
"""

import logging
import json
from datetime import datetime


# Configure root logger
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger("rag-pipeline")


def log_event(event_name: str, data: dict) -> None:
    """
    Log a structured event with consistent formatting.

    Args:
        event_name: Name/type of the event (e.g., 'chat_request', 'retrieval_complete')
        data: Dictionary of event-specific data to log
    """
    log_data = {
        "event": event_name,
        "timestamp": datetime.utcnow().isoformat(),
        **data,
    }
    logger.info(json.dumps(log_data))


def log_error(event_name: str, error: Exception, data: dict = None) -> None:
    """
    Log an error event with exception details.

    Args:
        event_name: Name/type of the error event
        error: The exception that occurred
        data: Optional additional context
    """
    log_data = {
        "event": event_name,
        "error": str(error),
        "error_type": type(error).__name__,
        "timestamp": datetime.utcnow().isoformat(),
        **(data or {}),
    }
    logger.error(json.dumps(log_data))
