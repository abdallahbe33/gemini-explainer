"""Asynchronous client for explaining text with Gemini."""

import asyncio
import logging
import os

from google import genai
from google.genai import errors

from explainer.config import (
    API_KEY_ENV_VAR,
    MAX_CONCURRENT_REQUESTS,
    MAX_RETRIES,
    MODEL_NAME,
    RATE_LIMIT_STATUS_CODE,
    REQUEST_TIMEOUT_SECONDS,
    RETRY_BASE_DELAY_SECONDS,
)

logger = logging.getLogger(__name__)


class GeminiClient:
    """Sends prompts to Gemini with a concurrency limit, a timeout and rate-limit retries."""

    def __init__(self) -> None:
        self._client = genai.Client(api_key=self._read_api_key())
        self._semaphore = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)

    async def explain(self, prompt: str) -> str:
        """Return Gemini's reply to the prompt.

        Retries when rate limited (HTTP 429). Raises asyncio.TimeoutError if a
        request takes too long, and errors.APIError for any other API error.
        """
        async with self._semaphore:
            for attempt in range(MAX_RETRIES):
                try:
                    return await self._generate(prompt)
                except errors.APIError as error:
                    if error.code != RATE_LIMIT_STATUS_CODE or attempt == MAX_RETRIES - 1:
                        raise
                    delay = RETRY_BASE_DELAY_SECONDS * 2**attempt
                    logger.warning(
                        "Rate limited (attempt %d/%d), retrying in %d seconds",
                        attempt + 1, MAX_RETRIES, delay,
                    )
                    await asyncio.sleep(delay)
        raise RuntimeError("Unreachable: retry loop ended without returning")

    async def _generate(self, prompt: str) -> str:
        """Send a single request to Gemini, limited by the request timeout."""
        response = await asyncio.wait_for(
            self._client.aio.models.generate_content(model=MODEL_NAME, contents=prompt),
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
        return response.text or ""

    @staticmethod
    def _read_api_key() -> str:
        """Read the Gemini API key from the environment."""
        api_key = os.getenv(API_KEY_ENV_VAR)
        if not api_key:
            raise RuntimeError(f"{API_KEY_ENV_VAR} environment variable is not set.")
        return api_key
