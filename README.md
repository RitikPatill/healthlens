# HealthLens


> **Video walkthrough:** https://youtu.be/5fkFBSHtipU
> **60-second overview:** https://youtu.be/v8JjrjnBd54

> Upload your Apple Health / Garmin export and get LLM-powered insights on sleep, activity, and anomalies — fully local.

<!-- TODO: replace with a 5-10 second demo gif. Record with ScreenToGif on
     Windows or peek on macOS. Save to assets/demo.gif and update path here. -->
![demo](assets/demo.gif)

## What it is

HealthLens is a privacy-first, self-hosted web app that turns raw wearable exports into actionable AI insights. Drop in an Apple Health `export.xml` or a Garmin/Fitbit CSV and within seconds see interactive Plotly charts alongside an LLM-generated plain-English summary of the last 30 days — sleep quality, step trends, resting HR drift, anomaly days, and weekly pattern changes.

Nothing sensitive leaves your machine. HealthLens parses and aggregates everything locally; only weekly summary statistics and anomaly flags (no raw records, no timestamps) are sent to the Claude API. You can disable AI analysis entirely and use the charts without an API key.

> **Medical disclaimer:** HealthLens is not a medical device and does not provide medical advice. AI-generated summaries are for informational purposes only and are not a substitute for professional medical advice, diagnosis, or treatment.

## Quickstart

```bash
git clone https://github.com/RitikPatill/healthlens.git
cd healthlens
cp .env.example .env          # add your ANTHROPIC_API_KEY
pip install -r requirements.txt
cd src
uvicorn healthlens.main:app --reload
```

Open http://localhost:8000. Upload `tests/fixtures/sample_export.csv` to try it without real health data.

## Usage

1. Open the UI at http://localhost:8000.
2. Drag and drop an `export.xml` (Apple Health) or a CSV with columns `date, steps, sleep_hours, resting_hr, active_kcal` (Garmin/Fitbit).
3. Charts render immediately — step counts, sleep hours, resting HR, and active calories, each with anomaly markers for days that fall more than 2 standard deviations outside your personal baseline.
4. The AI panel streams a plain-English summary: trend narrative, flagged anomaly days, and weekly highlights.

To use charts without an API key, simply omit `ANTHROPIC_API_KEY` from `.env`.

## Architecture

```
Browser
  │  drag-and-drop export file
  ▼
POST /upload  ──► parser.py ──► stats.py ──► summary dict
                                                  │
                                    POST /analyze ▼
                                          insights.py
                                              │  structured prompt (<400 tokens)
                                              ▼
                                       Claude API (claude-haiku-4-5)
                                              │  streamed Markdown
                                              ▼
                                   SSE → Browser (AI panel)
```

## Project structure

```
healthlens/
├── src/healthlens/
│   ├── main.py         # FastAPI app — /upload, /analyze, / routes
│   ├── config.py       # Env-based settings via pydantic-settings
│   ├── parser.py       # Apple Health XML + flat CSV ingestion
│   ├── stats.py        # Weekly aggregates, z-score anomaly detection
│   ├── insights.py     # Prompt construction + Claude SSE streaming
│   └── static/
│       └── index.html  # Single-page UI: Plotly charts + AI panel
├── tests/
│   ├── fixtures/       # Minimal XML and CSV fixtures (no real data)
│   └── test_*.py       # Endpoint and unit tests (pytest)
├── exports/            # Drop your export files here (git-ignored)
├── assets/             # Demo GIF
├── .env.example
├── requirements.txt
└── pyproject.toml
```

## Roadmap

- [ ] PDF export of the AI summary and charts
- [ ] HRV and blood oxygen support for Apple Health exports
- [ ] Trend comparison across two date ranges
- [ ] Optional local model support via Ollama (zero API calls)
- [ ] Docker Compose setup for one-command start

## License

MIT — see [LICENSE](LICENSE).

---

Built autonomously by [autodev](https://github.com/RitikPatill/autodev),
a multi-agent orchestrator I designed. Each commit in this repo was
authored by me; the implementation work was performed by Sonnet under
the orchestrator's control. Read the orchestrator's README to see how.
