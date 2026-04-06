"""Pydantic schemas for request validation and structured LLM output."""

from __future__ import annotations

from pydantic import BaseModel, Field


# ── Request ──────────────────────────────────────────────────────────

class TripRequest(BaseModel):
    """What the client sends to /api/v1/trip."""

    destination: str = Field(
        ...,
        min_length=1,
        examples=["Tokyo, Japan"],
        description="City / region / country to visit.",
    )
    days: int = Field(
        ...,
        ge=1,
        le=30,
        examples=[3],
        description="Trip duration in days (1-30).",
    )
    interests: list[str] = Field(
        default_factory=list,
        examples=[["food", "temples", "anime"]],
        description="Traveller interests to shape the itinerary.",
    )
    budget: str = Field(
        default="medium",
        examples=["low", "medium", "high"],
        description="Budget level: low / medium / high.",
    )
    temperature: float | None = Field(
        default=None,
        ge=0.0,
        le=2.0,
        description="LLM sampling temperature override (0.0–2.0).",
    )


# ── Structured LLM output ───────────────────────────────────────────

class Place(BaseModel):
    """A single place/activity inside a day."""

    name: str = Field(..., description="Name of the place or activity.")
    description: str = Field(..., description="What to do / why it's worth visiting.")
    estimated_cost_usd: float | None = Field(
        None, description="Rough cost in USD (null if free)."
    )
    tip: str = Field(default="", description="Insider tip for this place.")


class DayPlan(BaseModel):
    """One day of the itinerary."""

    day: int = Field(..., description="Day number starting from 1.")
    title: str = Field(..., description="Short catchy title for the day.")
    places: list[Place] = Field(..., min_length=1, description="Ordered list of places/activities.")


class TripResponse(BaseModel):
    """Top-level structured response returned to the client."""

    destination: str
    days: int
    budget: str
    total_estimated_cost_usd: float = Field(
        ..., description="Sum of all estimated costs."
    )
    itinerary: list[DayPlan] = Field(
        ..., min_length=1, description="Day-by-day plan."
    )
    packing_tips: list[str] = Field(
        default_factory=list, description="What to pack."
    )
    general_advice: list[str] = Field(
        default_factory=list, description="General travel advice for the destination."
    )
