"""Pydantic schemas for the credibility scoring API."""
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field, HttpUrl, root_validator


class ScoreRequest(BaseModel):
    """Request payload for the /score endpoint."""

    url: Optional[HttpUrl] = Field(None, description="URL to an article to score")
    text: Optional[str] = Field(None, description="Raw article or post text")

    @root_validator
    def validate_payload(cls, values: dict) -> dict:
        url, text = values.get("url"), values.get("text")
        if (url is None and text is None) or (url is not None and text is not None):
            raise ValueError("Provide either 'url' or 'text', but not both.")
        if text is not None and not text.strip():
            raise ValueError("Text payload must not be empty.")
        return values


class ScoreComponent(BaseModel):
    """Represents an individual score and its explanation."""

    score: int = Field(..., ge=0, le=100)
    explanation: str


class ScoreResponse(BaseModel):
    """Response from the /score endpoint."""

    source_reliability: ScoreComponent
    factual_accuracy: ScoreComponent
    bias: ScoreComponent
    sensationalism: ScoreComponent
    content_preview: str
    source_domain: Optional[str]

