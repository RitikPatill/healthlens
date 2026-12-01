import io
import xml.etree.ElementTree as ET
from datetime import datetime

import pandas as pd

CANONICAL_COLUMNS = ["date", "steps", "sleep_hours", "resting_hr", "active_kcal"]

_DATE_FMT = "%Y-%m-%d %H:%M:%S %z"


def parse_apple_health(xml_bytes: bytes) -> pd.DataFrame:
    root = ET.fromstring(xml_bytes)

    steps_rows = []
    hr_rows = []
    sleep_rows = []
    energy_rows = []

    for record in root.iter("Record"):
        rtype = record.get("type", "")
        start_str = record.get("startDate", "")
        end_str = record.get("endDate", "")
        value_str = record.get("value", "")

        try:
            start_dt = datetime.strptime(start_str, _DATE_FMT)
        except (ValueError, TypeError):
            continue

        date = start_dt.date()

        if rtype == "HKQuantityTypeIdentifierStepCount":
            try:
                steps_rows.append({"date": date, "steps": float(value_str)})
            except (ValueError, TypeError):
                pass

        elif rtype == "HKQuantityTypeIdentifierRestingHeartRate":
            try:
                hr_rows.append({"date": date, "resting_hr": float(value_str)})
            except (ValueError, TypeError):
                pass

        elif rtype == "HKQuantityTypeIdentifierActiveEnergyBurned":
            try:
                energy_rows.append({"date": date, "active_kcal": float(value_str)})
            except (ValueError, TypeError):
                pass

        elif rtype == "HKCategoryTypeIdentifierSleepAnalysis":
            if value_str != "HKCategoryValueSleepAnalysisAsleep":
                continue
            try:
                end_dt = datetime.strptime(end_str, _DATE_FMT)
            except (ValueError, TypeError):
                continue
            duration_hours = (end_dt - start_dt).total_seconds() / 3600.0
            sleep_rows.append({"date": date, "sleep_hours": duration_hours})

    # Build per-metric DataFrames
    steps_df = (
        pd.DataFrame(steps_rows).groupby("date", as_index=False)["steps"].sum()
        if steps_rows
        else pd.DataFrame(columns=["date", "steps"])
    )
    hr_df = (
        pd.DataFrame(hr_rows).groupby("date", as_index=False)["resting_hr"].mean()
        if hr_rows
        else pd.DataFrame(columns=["date", "resting_hr"])
    )
    sleep_df = (
        pd.DataFrame(sleep_rows).groupby("date", as_index=False)["sleep_hours"].sum()
        if sleep_rows
        else pd.DataFrame(columns=["date", "sleep_hours"])
    )
    energy_df = (
        pd.DataFrame(energy_rows).groupby("date", as_index=False)["active_kcal"].sum()
        if energy_rows
        else pd.DataFrame(columns=["date", "active_kcal"])
    )

    # Merge all metrics on date
    all_dates = set()
    for df in [steps_df, hr_df, sleep_df, energy_df]:
        all_dates.update(df["date"].tolist())

    if not all_dates:
        return pd.DataFrame(columns=CANONICAL_COLUMNS)

    base = pd.DataFrame({"date": sorted(all_dates)})

    for df in [steps_df, hr_df, sleep_df, energy_df]:
        if not df.empty:
            base = base.merge(df, on="date", how="left")

    return _normalise(base)


def parse_csv(csv_bytes: bytes) -> pd.DataFrame:
    df = pd.read_csv(io.BytesIO(csv_bytes))
    required = {"date", "steps", "sleep_hours", "resting_hr", "active_kcal"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"CSV is missing required columns: {', '.join(sorted(missing))}")
    return _normalise(df)


def _normalise(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Ensure all canonical columns exist
    for col in CANONICAL_COLUMNS:
        if col not in df.columns:
            df[col] = float("nan")

    # Cast date
    df["date"] = pd.to_datetime(df["date"]).dt.date

    # Fill steps and active_kcal with 0; leave resting_hr and sleep_hours as NaN
    df["steps"] = df["steps"].fillna(0.0)
    df["active_kcal"] = df["active_kcal"].fillna(0.0)

    df = df[CANONICAL_COLUMNS].sort_values("date").reset_index(drop=True)
    return df
