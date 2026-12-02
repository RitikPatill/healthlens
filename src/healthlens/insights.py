import json
from typing import AsyncIterator

import anthropic


def build_prompt(summary: dict) -> str:
    """Render summary dict into a <400-token plain-English prompt."""
    lines = ["Here is a structured summary of the user's health data for the past 30 days:"]

    period = summary.get("period", {})
    if period:
        lines.append(f"- Period: {period.get('start')} to {period.get('end')} ({period.get('days')} days)")

    totals = summary.get("totals", {})
    if totals:
        lines.append(f"- Total days with data: {totals.get('days_with_data')}")
        lines.append(f"- Total steps: {totals.get('total_steps')}")
        lines.append(f"- Total active energy: {totals.get('total_active_kcal')} kcal")

    means_7d = summary.get("means_7d", {})
    means_30d = summary.get("means_30d", {})
    if means_7d or means_30d:
        lines.append("- 7-day averages:")
        if means_7d.get("steps") is not None:
            lines.append(f"  - Steps: {means_7d.get('steps'):.0f}/day")
        if means_7d.get("sleep_hours") is not None:
            lines.append(f"  - Sleep: {means_7d.get('sleep_hours'):.1f} hrs/night")
        if means_7d.get("resting_hr") is not None:
            lines.append(f"  - Resting HR: {means_7d.get('resting_hr'):.0f} bpm")
        if means_7d.get("active_kcal") is not None:
            lines.append(f"  - Active energy: {means_7d.get('active_kcal'):.0f} kcal/day")
        lines.append("- 30-day averages:")
        if means_30d.get("steps") is not None:
            lines.append(f"  - Steps: {means_30d.get('steps'):.0f}/day")
        if means_30d.get("sleep_hours") is not None:
            lines.append(f"  - Sleep: {means_30d.get('sleep_hours'):.1f} hrs/night")
        if means_30d.get("resting_hr") is not None:
            lines.append(f"  - Resting HR: {means_30d.get('resting_hr'):.0f} bpm")
        if means_30d.get("active_kcal") is not None:
            lines.append(f"  - Active energy: {means_30d.get('active_kcal'):.0f} kcal/day")

    anomaly_dates = summary.get("anomaly_dates", {})
    if anomaly_dates:
        lines.append("- Anomaly dates (z-score > 2 from mean):")
        for metric, dates in anomaly_dates.items():
            if dates:
                lines.append(f"  - {metric}: {', '.join(dates[:5])}")

    highlights = summary.get("highlights", {})
    if highlights:
        lines.append("- Notable days:")
        for key, val in highlights.items():
            if val:
                label = key.replace("_", " ")
                lines.append(f"  - {label}: {val}")

    user_message = "\n".join(lines)
    return user_message


async def stream_insights(summary: dict, api_key: str) -> AsyncIterator[str]:
    """
    Call claude-haiku-4-5 with streaming=True.
    Yields raw text deltas (str) as they arrive.
    """
    client = anthropic.AsyncAnthropic(api_key=api_key)
    system_message = (
        "You are a personal health data analyst — not a doctor. "
        "Your role is to give a friendly, plain-English narrative of the user's wearable data trends. "
        "Be concise (under 300 words). Highlight notable patterns, anomaly days, and actionable observations. "
        "Do not provide medical diagnoses or treatment advice. "
        "Format your response with brief sections: Trends, Anomalies, Highlights."
    )
    prompt = build_prompt(summary)

    try:
        async with client.messages.stream(
            model="claude-haiku-4-5",
            max_tokens=1024,
            system=system_message,
            messages=[{"role": "user", "content": prompt}],
        ) as stream:
            async for text in stream.text_stream:
                yield text
    except anthropic.APIStatusError as e:
        yield f"[Error: {e.message}]"
