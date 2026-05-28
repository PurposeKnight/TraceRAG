"""
LLM handler for generating responses using OpenAI API.
Abstracts the LLM provider to support future multi-provider support.
"""

from openai import OpenAI
from typing import Dict, Tuple
from app.config import settings
from app.utils.logger import logger, log_event, log_error
import time


class LLMHandler:
    """Manages LLM API interactions and response generation."""

    def __init__(self):
        self._client = None
        self.model = settings.OPENAI_MODEL

    @property
    def client(self) -> OpenAI:
        """Lazy-initialize OpenAI client."""
        if self._client is None:
            if not settings.OPENAI_API_KEY:
                logger.warning("OPENAI_API_KEY not set. LLM calls will fail.")
            self._client = OpenAI(api_key=settings.OPENAI_API_KEY)
        return self._client

    def generate_response(
        self,
        prompt: str,
        system_prompt: str = "You are a helpful assistant that answers questions based on the provided context. Always cite your sources when possible.",
        temperature: float = 0.7,
        max_tokens: int = 500,
    ) -> Tuple[str, Dict[str, int]]:
        """
        Generate an LLM response for the given prompt.

        Args:
            prompt: The user prompt with context
            system_prompt: System-level instruction
            temperature: Response randomness (0-1)
            max_tokens: Maximum response length

        Returns:
            Tuple of (response_text, token_usage_dict)

        Raises:
            Exception: If the API call fails
        """
        start_time = time.time()

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt},
                ],
                temperature=temperature,
                max_tokens=max_tokens,
            )

            elapsed_ms = (time.time() - start_time) * 1000

            token_usage = {
                "input_tokens": response.usage.prompt_tokens,
                "output_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens,
            }

            log_event("llm_response_generated", {
                "model": self.model,
                "latency_ms": round(elapsed_ms, 2),
                "tokens": token_usage,
            })

            return response.choices[0].message.content, token_usage

        except Exception as e:
            log_error("llm_generation_failed", e, {"model": self.model})
            raise


# Global singleton instance
llm_handler = LLMHandler()
