from pathlib import Path

import pytest

from healthlens.parser import CANONICAL_COLUMNS, parse_apple_health, parse_csv

FIXTURES = Path(__file__).parent / "fixtures"


def _xml_bytes() -> bytes:
    return (FIXTURES / "sample_export.xml").read_bytes()


def _csv_bytes() -> bytes:
    return (FIXTURES / "sample_export.csv").read_bytes()


def test_parse_xml_returns_dataframe():
    df = parse_apple_health(_xml_bytes())
    assert list(df.columns) == CANONICAL_COLUMNS


def test_parse_xml_step_count():
    df = parse_apple_health(_xml_bytes())
    row = df[df["date"].astype(str) == "2024-01-01"].iloc[0]
    assert row["steps"] == 3500.0


def test_parse_xml_sleep_hours():
    df = parse_apple_health(_xml_bytes())
    # Sleep: 2024-01-01 23:00 → 2024-01-02 06:30 = 7.5 hours, attributed to start date 2024-01-01
    row = df[df["date"].astype(str) == "2024-01-01"].iloc[0]
    assert abs(row["sleep_hours"] - 7.5) < 0.01


def test_parse_xml_resting_hr():
    df = parse_apple_health(_xml_bytes())
    row = df[df["date"].astype(str) == "2024-01-01"].iloc[0]
    assert row["resting_hr"] == 58.0


def test_parse_xml_active_kcal():
    df = parse_apple_health(_xml_bytes())
    row = df[df["date"].astype(str) == "2024-01-01"].iloc[0]
    assert row["active_kcal"] == 420.5


def test_parse_csv_happy_path():
    df = parse_csv(_csv_bytes())
    assert len(df) == 2
    assert list(df.columns) == CANONICAL_COLUMNS
    assert df["steps"].dtype in ("float64", "int64", "float32")


def test_parse_csv_missing_column():
    bad_csv = b"date,steps,sleep_hours\n2024-01-01,8000,7.0\n"
    with pytest.raises(ValueError, match="resting_hr"):
        parse_csv(bad_csv)
