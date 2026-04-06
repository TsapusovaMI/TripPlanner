"""TripPlanner API — FastAPI entry point."""

from __future__ import annotations

import logging

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse

from .config import settings
from .llm_client import generate_trip
from .models import TripRequest, TripResponse

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s — %(message)s",
)

app = FastAPI(
    title="TripPlanner API",
    description=(
        "AI-powered travel itinerary generator. "
        "Send a destination, duration and preferences — "
        "get back a structured JSON trip plan."
    ),
    version="0.1.0",
)


# ── Health check ─────────────────────────────────────────────────────

@app.get("/health", tags=["system"])
async def health() -> dict:
    """Liveness probe."""
    return {
        "status": "ok",
        "model": settings.llm_model,
        "provider": settings.llm_api_base,
    }


# ── Main endpoint ───────────────────────────────────────────────────

@app.post(
    "/api/v1/trip",
    response_model=TripResponse,
    tags=["trip"],
    summary="Generate a travel itinerary",
)
async def create_trip(request: TripRequest) -> TripResponse:
    """Generate a day-by-day travel plan using an LLM.

    Accepts destination, number of days, interests, budget level
    and an optional temperature override. Returns a structured
    JSON itinerary validated against `TripResponse` schema.
    """
    try:
        trip = await generate_trip(request)
    except Exception as exc:
        logging.getLogger(__name__).exception("Trip generation failed")
        raise HTTPException(
            status_code=502,
            detail=f"LLM request failed: {exc}",
        ) from exc

    return trip
