"""FastAPI application exposing the news credibility scorer prototype."""
from __future__ import annotations

import logging
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from . import utils
from .schemas import ScoreRequest, ScoreResponse, ScoreComponent

LOGGER = logging.getLogger(__name__)

app = FastAPI(title="News Credibility Scorer", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.post("/score", response_model=ScoreResponse)
def score_article(payload: ScoreRequest) -> ScoreResponse:
    """Score an article given either a URL or raw text."""

    text: Optional[str]
    source_domain: Optional[str] = None

    if payload.url:
        try:
            text, source_domain = utils.extract_from_url(str(payload.url))
        except Exception as exc:  # noqa: BLE001 - conversion to HTTP error is desired
            LOGGER.exception("Failed to extract article from %s", payload.url)
            raise HTTPException(status_code=502, detail=str(exc)) from exc
    else:
        text = payload.text

    if not text:
        raise HTTPException(status_code=422, detail="Unable to extract text from the request")

    _, components = utils.score_text(text)
    preview = utils.preview_text(text)

    return ScoreResponse(
        source_reliability=ScoreComponent(**components["source_reliability"]),
        factual_accuracy=ScoreComponent(**components["factual_accuracy"]),
        bias=ScoreComponent(**components["bias"]),
        sensationalism=ScoreComponent(**components["sensationalism"]),
        content_preview=preview,
        source_domain=source_domain,
    )


@app.get("/health")
def healthcheck() -> dict:
    """Simple healthcheck endpoint for Docker orchestration."""

    return {"status": "ok"}

