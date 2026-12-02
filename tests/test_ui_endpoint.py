from fastapi.testclient import TestClient

from healthlens.main import app

client = TestClient(app)


def test_root_returns_html():
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_root_contains_plotly():
    response = client.get("/")
    assert b"plotly" in response.content.lower()
