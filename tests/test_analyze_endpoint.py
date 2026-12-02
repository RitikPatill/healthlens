"""Tests for the /analyze SSE endpoint and build_prompt utility."""
import json
from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from healthlens.insights import build_prompt
from healthlens.main import app

MINIMAL_SUMMARY = {
    "period": {"start": "2024-01-01", "end": "2024-01-30", "days": 30},
    "totals": {"days_with_data": 28, "total_steps": 210000, "total_active_kcal": 14000.0},
    "means_7d": {"steps": 7500.0, "sleep_hours": 7.2, "resting_hr": 62.0, "active_kcal": 500.0},
    "means_30d": {"steps": 7000.0, "sleep_hours": 7.0, "resting_hr": 63.0, "active_kcal": 490.0},
    "anomaly_dates": {"steps": ["2024-01-10"], "resting_hr": []},
    "highlights": {"worst_step_day": "2024-01-10", "highest_hr_day": "2024-01-15"},
    "dow_patterns": {},
}


def test_analyze_missing_key(monkeypatch):
    """POST /analyze returns 503 when ANTHROPIC_API_KEY is not set."""
    from healthlens import main as main_mod
    monkeypatch.setattr(main_mod.settings, "anthropic_api_key", "")

    client = TestClient(app, raise_server_exceptions=False)
    resp = client.post("/analyze", json={"summary": MINIMAL_SUMMARY})
    assert resp.status_code == 503


def test_analyze_streams_sse(monkeypatch):
    """POST /analyze returns SSE events when stream_insights yields tokens."""
    from healthlens import main as main_mod
    monkeypatch.setattr(main_mod.settings, "anthropic_api_key", "sk-ant-fake")

    async def mock_stream(summary, api_key):
        for token in ["Hello", " world"]:
            yield token

    with patch("healthlens.main.stream_insights", side_effect=mock_stream):
        client = TestClient(app)
        resp = client.post("/analyze", json={"summary": MINIMAL_SUMMARY})
        assert resp.status_code == 200
        body = resp.text
        assert f'data: {json.dumps("Hello")}' in body
        assert f'data: {json.dumps(" world")}' in body


def test_build_prompt_under_400_tokens():
    """build_prompt produces a prompt under 400 words for a realistic summary."""
    prompt = build_prompt(MINIMAL_SUMMARY)
    word_count = len(prompt.split())
    assert word_count < 400, f"Prompt too long: {word_count} words"
