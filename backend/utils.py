"""Utility helpers for fetching and extracting article text."""
from __future__ import annotations

import logging
from hashlib import md5
from typing import Optional, Tuple
from urllib.parse import urlparse

import requests
from newspaper import Article
from lxml import html
from readability import Document

LOGGER = logging.getLogger(__name__)


class ExtractionError(RuntimeError):
    """Raised when content extraction fails."""


USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36"
)


def extract_from_url(url: str, timeout: int = 10) -> Tuple[str, Optional[str]]:
    """Fetches the article text for the provided URL.

    Returns a tuple of (text, domain).
    """

    domain = urlparse(url).netloc or None

    try:
        article = Article(url)
        article.download()
        article.parse()
        if not article.text:
            raise ValueError("Empty article text from newspaper3k")
        return article.text, domain
    except Exception as exc:  # noqa: BLE001 - fallback path is intentional
        LOGGER.debug("newspaper3k extraction failed: %s", exc)

    # Fallback using requests + readability
    response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=timeout)
    response.raise_for_status()

    doc = Document(response.text)
    summary_html = doc.summary(html_partial=True)
    tree = html.fromstring(summary_html)
    text = tree.text_content()
    stripped = " ".join(text.split())
    if not stripped:
        raise ExtractionError("Failed to extract article text from URL")
    return stripped, domain


def preview_text(text: str, max_chars: int = 240) -> str:
    """Return a preview snippet from the text."""

    return text[:max_chars].strip()


def deterministic_scores(text: str) -> dict:
    """Generate deterministic fake scores based on a hash of the text."""

    digest = md5(text.encode("utf-8")).hexdigest()
    buckets = [int(digest[i : i + 8], 16) % 101 for i in range(0, 32, 8)]
    return {
        "source_reliability": buckets[0],
        "factual_accuracy": buckets[1],
        "bias": buckets[2],
        "sensationalism": buckets[3],
    }


EXPLANATIONS = {
    "source_reliability": "Assessed via historical reporting consistency and expert ratings.",
    "factual_accuracy": "Estimated from fact-check alignment and corroborating sources.",
    "bias": "Derived from language sentiment and partisan framing analysis.",
    "sensationalism": "Scored from clickbait phrasing and emotional tone detection.",
}


def score_text(text: str) -> Tuple[dict, dict]:
    """Return both scores and explanations for the provided text."""

    scores = deterministic_scores(text)
    components = {
        name: {"score": value, "explanation": EXPLANATIONS[name]}
        for name, value in scores.items()
    }
    return scores, components

