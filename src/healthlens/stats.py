from __future__ import annotations

import datetime
from typing import Optional

import pandas as pd


def compute_summary(df: pd.DataFrame, z_threshold: float = 2.0) -> dict:
    """Compute analytics summary from canonical health DataFrame."""
    df = df.sort_values("date").reset_index(drop=True)

    rolled = _rolling_means(df)

    def _latest(col: str) -> Optional[float]:
        if col not in rolled.columns:
            return None
        val = rolled[col].dropna()
        return float(val.iloc[-1]) if not val.empty else None

    means = {
        "steps_7d_latest": _latest("steps_7d"),
        "steps_30d_latest": _latest("steps_30d"),
        "sleep_7d_latest": _latest("sleep_hours_7d"),
        "sleep_30d_latest": _latest("sleep_hours_30d"),
        "resting_hr_7d_latest": _latest("resting_hr_7d"),
        "resting_hr_30d_latest": _latest("resting_hr_30d"),
        "active_kcal_7d_latest": _latest("active_kcal_7d"),
        "active_kcal_30d_latest": _latest("active_kcal_30d"),
    }

    anomaly_dates = {
        "steps": _zscore_flags(df, "steps", z_threshold),
        "sleep_hours": _zscore_flags(df, "sleep_hours", z_threshold),
        "resting_hr": _zscore_flags(df, "resting_hr", z_threshold),
        "active_kcal": _zscore_flags(df, "active_kcal", z_threshold),
    }

    dow_patterns = {
        "steps": _dow_averages(df, "steps"),
        "sleep_hours": _dow_averages(df, "sleep_hours"),
    }

    highlights = {
        "best_sleep_week_start": _best_sleep_week_start(rolled),
        "worst_step_day": _worst_step_day(df),
        "highest_hr_day": _highest_hr_day(df),
    }

    return {
        "period_days": len(df),
        "means": means,
        "anomaly_dates": anomaly_dates,
        "dow_patterns": dow_patterns,
        "highlights": highlights,
    }


def _rolling_means(df: pd.DataFrame, windows: tuple[int, ...] = (7, 30)) -> pd.DataFrame:
    df = df.copy()
    metrics = ["steps", "sleep_hours", "resting_hr", "active_kcal"]
    for metric in metrics:
        if metric not in df.columns:
            continue
        for w in windows:
            col_name = f"{metric}_{w}d"
            df[col_name] = df[metric].rolling(window=w, min_periods=1).mean()
    return df


def _zscore_flags(df: pd.DataFrame, metric: str, threshold: float) -> list[str]:
    if metric not in df.columns:
        return []
    series = df[metric].dropna()
    if series.empty:
        return []
    std = series.std()
    if std == 0:
        return []
    mean = series.mean()
    z_scores = (df[metric] - mean) / std
    mask = z_scores.abs() > threshold
    # Only flag rows where the metric is not NaN
    mask = mask & df[metric].notna()
    dates = df.loc[mask, "date"]
    return [d.isoformat() for d in dates]


def _dow_averages(df: pd.DataFrame, metric: str) -> dict[str, float]:
    if metric not in df.columns:
        return {}
    sub = df[["date", metric]].dropna(subset=[metric]).copy()
    if sub.empty:
        return {}
    sub["_dow"] = sub["date"].apply(lambda d: d.strftime("%A"))
    result = sub.groupby("_dow")[metric].mean().round(2).to_dict()
    return result


def _best_sleep_week_start(rolled: pd.DataFrame) -> Optional[str]:
    if "sleep_hours" not in rolled.columns or "sleep_hours_7d" not in rolled.columns:
        return None
    # Use min_periods=7 to only consider full windows
    full_window = rolled["sleep_hours"].rolling(window=7, min_periods=7).mean()
    full_window = full_window.dropna()
    if full_window.empty:
        return None
    best_idx = full_window.idxmax()
    # The rolling label is on the last day of the window; start is 6 days earlier
    start_date = rolled.loc[best_idx, "date"] - datetime.timedelta(days=6)
    return start_date.isoformat()


def _worst_step_day(df: pd.DataFrame) -> Optional[str]:
    if "steps" not in df.columns or df["steps"].sum() == 0:
        return None
    idx = df["steps"].idxmin()
    return df.loc[idx, "date"].isoformat()


def _highest_hr_day(df: pd.DataFrame) -> Optional[str]:
    if "resting_hr" not in df.columns:
        return None
    sub = df.dropna(subset=["resting_hr"])
    if sub.empty:
        return None
    idx = sub["resting_hr"].idxmax()
    return df.loc[idx, "date"].isoformat()
