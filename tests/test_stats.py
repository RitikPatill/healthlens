import datetime

import numpy as np
import pandas as pd
import pytest

from healthlens.stats import compute_summary

WEEKDAY_NAMES = {"Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"}


def _make_df(n: int = 60, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    base_date = datetime.date(2024, 1, 1)
    dates = [base_date + datetime.timedelta(days=i) for i in range(n)]

    steps = rng.normal(8000, 2000, n).clip(0).astype(int).astype(float)
    sleep_hours = rng.normal(7.0, 1.0, n).clip(3, 12)
    resting_hr = rng.normal(60, 5, n).clip(40, 100)
    active_kcal = rng.normal(500, 100, n).clip(0)

    # Inject deliberate anomalies at index 10 and 45 (steps >> mean + 2σ)
    steps[10] = 50_000.0
    steps[45] = 50_000.0

    return pd.DataFrame(
        {
            "date": dates,
            "steps": steps,
            "sleep_hours": sleep_hours,
            "resting_hr": resting_hr,
            "active_kcal": active_kcal,
        }
    )


DF = _make_df()
SUMMARY = compute_summary(DF)


def test_summary_keys():
    assert set(SUMMARY.keys()) == {"period_days", "means", "anomaly_dates", "dow_patterns", "highlights"}


def test_period_days():
    assert SUMMARY["period_days"] == 60


def test_rolling_means_non_null():
    means = SUMMARY["means"]
    for key, val in means.items():
        assert isinstance(val, float), f"{key} should be a float, got {val!r}"


def test_anomaly_dates_steps():
    anomaly_steps = SUMMARY["anomaly_dates"]["steps"]
    injected_dates = {
        (datetime.date(2024, 1, 1) + datetime.timedelta(days=10)).isoformat(),
        (datetime.date(2024, 1, 1) + datetime.timedelta(days=45)).isoformat(),
    }
    for d in injected_dates:
        assert d in anomaly_steps, f"Expected {d} in anomaly_dates['steps']"


def test_anomaly_dates_no_false_positives():
    anomaly_steps = set(SUMMARY["anomaly_dates"]["steps"])
    injected = {
        (datetime.date(2024, 1, 1) + datetime.timedelta(days=10)).isoformat(),
        (datetime.date(2024, 1, 1) + datetime.timedelta(days=45)).isoformat(),
    }
    # All flagged dates should be from the injected set (normal data should not exceed z=2)
    non_injected = anomaly_steps - injected
    assert len(non_injected) == 0, f"Unexpected anomaly dates: {non_injected}"


def test_dow_patterns_keys():
    dow = SUMMARY["dow_patterns"]["steps"]
    assert set(dow.keys()) == WEEKDAY_NAMES


def test_highlights_worst_step_day_valid_date():
    worst = SUMMARY["highlights"]["worst_step_day"]
    assert worst is not None
    # Should be a valid ISO date string
    parsed = datetime.date.fromisoformat(worst)
    assert isinstance(parsed, datetime.date)


def test_z_threshold_respected():
    summary_high = compute_summary(DF, z_threshold=100.0)
    for metric, dates in summary_high["anomaly_dates"].items():
        assert dates == [], f"Expected no anomalies with z_threshold=100, got {dates} for {metric}"


def test_highlights_best_sleep_week_valid_date():
    best = SUMMARY["highlights"]["best_sleep_week_start"]
    assert best is not None
    parsed = datetime.date.fromisoformat(best)
    assert isinstance(parsed, datetime.date)


def test_empty_dataframe_does_not_raise():
    empty_df = pd.DataFrame(columns=["date", "steps", "sleep_hours", "resting_hr", "active_kcal"])
    result = compute_summary(empty_df)
    assert result["period_days"] == 0
    for metric_dates in result["anomaly_dates"].values():
        assert metric_dates == []
