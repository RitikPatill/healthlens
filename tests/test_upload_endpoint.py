from pathlib import Path

from fastapi.testclient import TestClient

from healthlens.main import app

client = TestClient(app)
FIXTURES = Path(__file__).parent / "fixtures"


def test_upload_xml():
    xml_path = FIXTURES / "sample_export.xml"
    with xml_path.open("rb") as f:
        response = client.post(
            "/upload",
            files={"file": ("sample_export.xml", f, "application/xml")},
        )
    assert response.status_code == 200
    body = response.json()
    assert body["count"] >= 1
    assert "date" in body["records"][0]


def test_upload_csv():
    csv_path = FIXTURES / "sample_export.csv"
    with csv_path.open("rb") as f:
        response = client.post(
            "/upload",
            files={"file": ("sample_export.csv", f, "text/csv")},
        )
    assert response.status_code == 200
    body = response.json()
    assert body["count"] == 2


def test_upload_bad_csv():
    bad_csv = b"date,steps,sleep_hours\n2024-01-01,8000,7.0\n"
    response = client.post(
        "/upload",
        files={"file": ("bad.csv", bad_csv, "text/csv")},
    )
    assert response.status_code == 422
