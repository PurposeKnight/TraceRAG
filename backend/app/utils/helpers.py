"""
Miscellaneous helper functions used across the application.
"""

import uuid
from datetime import datetime


def generate_request_id() -> str:
    """Generate a unique request ID."""
    return str(uuid.uuid4())


def get_utc_now() -> datetime:
    """Get the current UTC timestamp."""
    return datetime.utcnow()


def truncate_text(text: str, max_length: int = 200) -> str:
    """
    Truncate text to a maximum length, adding ellipsis if needed.

    Args:
        text: The text to truncate
        max_length: Maximum character length

    Returns:
        Truncated text with '...' suffix if it was shortened
    """
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."
