import json
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def test_score_with_text():
    response = client.post("/score", json={"text": "This is a test article."})
    assert response.status_code == 200
    payload = response.json()
    assert payload["source_reliability"]["score"] in range(0, 101)
    assert payload["content_preview"]
    assert payload["source_domain"] is None


def test_score_with_url():
    fake_text = "Example article content for scoring."
    with patch("backend.utils.extract_from_url", return_value=(fake_text, "example.com")):
        response = client.post("/score", json={"url": "https://example.com/story"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["source_domain"] == "example.com"
    assert payload["content_preview"].startswith("Example article")


def test_bad_request_when_both_provided():
    response = client.post("/score", json={"url": "https://example.com", "text": "oops"})
    assert response.status_code == 422


def test_bad_request_when_missing_fields():
    response = client.post("/score", data=json.dumps({}), headers={"Content-Type": "application/json"})
    assert response.status_code == 422

