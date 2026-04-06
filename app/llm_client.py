"""Async LLM client — works with any OpenAI-compatible endpoint."""

from __future__ import annotations

import json
import logging

from openai import AsyncOpenAI

from .config import settings
from .models import TripRequest, TripResponse
from .prompts import SYSTEM_PROMPT, USER_PROMPT

logger = logging.getLogger(__name__)

# Single reusable async client (created once at module level)
_client = AsyncOpenAI(
    base_url=settings.llm_api_base,
    api_key=settings.llm_api_key or "ollama",  # Ollama doesn't need a real key
)


async def generate_trip(request: TripRequest) -> TripResponse:
    """Call the LLM and return a validated TripResponse.

    The function uses two strategies for getting valid JSON:
    1. **response_format** (preferred) — asks the model to return JSON
       matching TripResponse schema natively (OpenAI / vLLM support this).
    2. **Fallback** — if the provider ignores response_format, we parse
       the raw text and validate it through Pydantic anyway.
    """

    temperature = (
        request.temperature
        if request.temperature is not None
        else settings.llm_default_temperature
    )

    schema_json = TripResponse.model_json_schema()

    system_msg = SYSTEM_PROMPT.format(schema=json.dumps(schema_json, indent=2))
    user_msg = USER_PROMPT.format(
        days=request.days,
        destination=request.destination,
        budget=request.budget,
        interests=", ".join(request.interests) if request.interests else "general sightseeing",
    )

    logger.info(
        "LLM request: model=%s temperature=%.2f destination=%s days=%d",
        settings.llm_model,
        temperature,
        request.destination,
        request.days,
    )

    # --- Try with structured output (response_format) first -----------
    try:
        response = await _client.chat.completions.create(
            model=settings.llm_model,
            temperature=temperature,
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": user_msg},
            ],
            response_format={"type": "json_object"},
        )
    except Exception:
        # Some providers don't support response_format — fall back
        logger.warning("response_format not supported, falling back to plain completion")
        response = await _client.chat.completions.create(
            model=settings.llm_model,
            temperature=temperature,
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": user_msg},
            ],
        )

    raw = response.choices[0].message.content
    logger.debug("Raw LLM output (first 500 chars): %s", raw[:500])

    # --- Parse & validate through Pydantic ----------------------------
    # Strip possible markdown fences the model might add
    text = raw.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1]  # drop opening fence
    if text.endswith("```"):
        text = text.rsplit("```", 1)[0]

    data = json.loads(text)
    trip = TripResponse.model_validate(data)

    logger.info("Trip generated successfully for %s (%d days)", trip.destination, trip.days)
    return trip
