"""
LLM handler for generating responses using OpenAI API.
Abstracts the LLM provider to support future multi-provider support.
"""

from openai import OpenAI
from typing import Dict, Tuple
from app.config import settings
from app.utils.logger import logger, log_event, log_error
import time
import re


class LLMHandler:
    """Manages LLM API interactions and response generation."""

    def __init__(self):
        self._client = None
        self.model = settings.OPENAI_MODEL

    @property
    def client(self) -> OpenAI:
        """Lazy-initialize OpenAI client."""
        if self._client is None:
            if not settings.has_openai_key:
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
            if settings.LOCAL_MODE or settings.LLM_PROVIDER == "local" or not settings.has_openai_key:
                return self._generate_local_response(prompt)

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

    def _generate_local_response(self, prompt: str) -> Tuple[str, Dict[str, int]]:
        """Generate a deterministic extractive response without external APIs."""
        context = prompt.split("Context:\n", 1)[-1].split("\n\nQuestion:", 1)[0]
        source_lines = re.findall(r"\[Source \d+: ([^\]]+)\]", context)
        content = re.sub(r"\[Source \d+: [^\]]+\]\n", "", context).strip()
        sentence = re.split(r"(?<=[.!?])\s+", content)[0] if content else ""
        source_text = ", ".join(dict.fromkeys(source_lines)) or "the local knowledge base"
        answer = (
            f"Local mode answer: {sentence} "
            f"Source: {source_text}."
            if sentence
            else "I could not find a matching local document. Add documents or enable an external provider."
        )
        estimated_input = len(prompt.split())
        estimated_output = len(answer.split())
        return answer, {
            "input_tokens": estimated_input,
            "output_tokens": estimated_output,
            "total_tokens": estimated_input + estimated_output,
        }


# Global singleton instance
llm_handler = LLMHandler()
