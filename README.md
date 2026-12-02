# HealthLens

![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue) ![License MIT](https://img.shields.io/badge/license-MIT-green) ![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen)

**Privacy-first, self-hosted wearable insights.** Drop in your Apple Health XML export (or a Garmin/Fitbit CSV), get interactive charts and an AI-generated plain-English summary of your last 30 days — sleep quality, step trends, resting HR drift, anomaly days, and weekly pattern changes. Everything runs locally; only aggregated stats leave your machine.

![Demo](assets/demo.gif)
> GIF coming in M6

---

## What works (M5 — LLM insight layer)

- `POST /analyze` accepts the `summary` dict (from `/upload`) and returns a Server-Sent Events stream of Markdown tokens from Claude (`claude-haiku-4-5`)
- `src/healthlens/insights.py` builds a compact (<400-token) structured prompt from the summary dict and streams responses via `anthropic.AsyncAnthropic`
- UI gains an **AI Health Summary** panel below the charts; tokens stream in as they arrive (non-blocking — charts appear immediately)
- Set `ANTHROPIC_API_KEY` in your environment or `.env` file to enable (see `.env.example`)
- Errors (missing key, API failures) surface gracefully in the UI panel rather than crashing
- 3 new tests in `tests/test_analyze_endpoint.py` (all passing)

### Also in place (M4 — interactive charts UI)

- `GET /` serves a single-page HTML UI (`src/healthlens/static/index.html`) via FastAPI `StaticFiles`
- Drag-and-drop or click-to-browse file upload; no page reload required
- On upload, four interactive Plotly.js time-series charts render client-side: Steps, Sleep Hours, Resting HR, Active Energy
- Anomaly dates returned by `/upload` are highlighted as red scatter markers on each chart
- Prominent medical disclaimer banner fixed to the top of the page
- 2 new tests in `tests/test_ui_endpoint.py` (all passing)

### Also in place (M3 — analytics + anomaly detection)

- `src/healthlens/stats.py` computes 7-day and 30-day rolling means for all four metrics, flags anomaly dates per metric via configurable z-score threshold (`ANOMALY_Z_THRESHOLD` env var, default 2.0), and returns a structured summary dict from `compute_summary`
- Summary includes day-of-week patterns, highlights (`best_sleep_week_start`, `worst_step_day`, `highest_hr_day`), and rolling mean snapshots
- `POST /upload` now returns a `summary` field alongside records, powered by `compute_summary`
- 10 unit tests in `tests/test_stats.py` with a deterministic 60-day synthetic fixture (all passing)

### Also in place (M2 — data ingestion + parsing)

- `POST /upload` accepts an Apple Health `export.xml` or a Garmin/Fitbit `.csv` and returns normalised daily records as JSON
- `src/healthlens/parser.py` parses step count, resting HR (mean per day), sleep duration (asleep records only, attributed to start date), and active energy from Apple Health XML; validates required columns for CSV uploads
- Normalised DataFrame columns: `date, steps, sleep_hours, resting_hr, active_kcal`
- 11 unit + integration tests covering both parsers and the upload endpoint (all passing)

### Also in place (M1 — scaffold)

- `GET /health` returns `{"status": "ok"}`
- `config.py` loads settings from environment / `.env` via pydantic-settings
- MIT license, `.gitignore`, and `exports/` drop-folder scaffolded

LLM analysis (M5) is now complete — see above.

---

## Quick-start

```bash
git clone https://github.com/your-handle/healthlens.git
cd healthlens
pip install -r requirements.txt
cd src
uvicorn healthlens.main:app --reload
```

Open http://localhost:8000 — the HealthLens UI loads. Upload an `export.xml` or `.csv` to see interactive charts with anomaly markers.

To use the AI summary feature, set your Anthropic API key:

```bash
export ANTHROPIC_API_KEY=sk-ant-...
```

Or create a `.env` file in the project root:

```
ANTHROPIC_API_KEY=sk-ant-...
```

---

## Architecture

```
healthlens/
├── src/healthlens/
│   ├── main.py        # FastAPI app + route registration
│   ├── config.py      # pydantic-settings; reads .env
│   ├── parser.py      # (M2) Apple Health XML / Garmin CSV ingestion
│   ├── stats.py       # (M3) rolling means, z-score anomalies, highlights
│   ├── static/        # (M4) single-page UI (index.html, Plotly CDN)
│   └── insights.py    # (M5) Claude API call, prompt construction, SSE streaming
├── tests/
├── exports/           # Drop health export files here (git-ignored)
├── assets/            # Screenshots / demo GIF
├── requirements.txt
├── pyproject.toml
└── README.md
```

Data flow (target state):

```
export file  →  parser  →  aggregator  →  analyst (Claude API)  →  JSON response
                                      →  chart data endpoint
```

Only the aggregated weekly summaries and anomaly flags reach the Claude API; raw records stay on disk.

---

## Roadmap

| Milestone | Description | Status |
|-----------|-------------|--------|
| M1 | Scaffold: repo layout, FastAPI skeleton, config, pinned deps | done |
| M2 | File upload endpoint; Apple Health XML + Garmin CSV parser | done |
| M3 | Daily/weekly aggregation; z-score anomaly detection | done |
| M4 | Interactive charts UI: Plotly.js, drag-and-drop upload, anomaly markers | done |
| M5 | Claude API integration; prompt construction; SSE streaming summary | done |
| M6 | Demo GIF, UI polish, deployment guide | planned |

---

## Privacy note

> **Nothing leaves your machine except aggregated stats sent to the Claude API.**
> Raw health records (step counts, heart rate readings, sleep intervals) are parsed and aggregated locally. Only weekly summaries and anomaly flags — no timestamps, no raw values — are included in the prompt sent to Anthropic.

---

## Medical disclaimer

> **HealthLens is not a medical device and does not provide medical advice.** The AI-generated summaries are for informational and educational purposes only. They are not a substitute for professional medical advice, diagnosis, or treatment. Always seek the advice of a qualified health provider with any questions you may have regarding a medical condition. Never disregard professional medical advice or delay seeking it because of something you read in a HealthLens summary.

---

## Project structure

```
healthlens/
├── src/
│   └── healthlens/
│       ├── __init__.py
│       ├── main.py         # FastAPI app + /health + /upload + / routes
│       ├── config.py       # Env-based settings (pydantic-settings)
│       ├── parser.py       # (M2) Apple Health XML + CSV ingestion
│       ├── stats.py        # (M3) rolling means, z-score anomalies, highlights
│       ├── insights.py     # (M5) build_prompt, stream_insights (Claude SSE)
│       └── static/
│           └── index.html  # (M4) single-page UI with Plotly.js charts + AI panel
├── tests/
│   ├── fixtures/
│   │   ├── sample_export.xml   # Minimal Apple Health XML fixture
│   │   └── sample_export.csv   # Minimal CSV fixture
│   ├── test_health_endpoint.py
│   ├── test_parser.py
│   ├── test_stats.py
│   ├── test_upload_endpoint.py
│   ├── test_ui_endpoint.py
│   └── test_analyze_endpoint.py
├── exports/              # Drop health export files here (git-ignored)
├── assets/               # Screenshots / demo GIF
├── requirements.txt
├── pyproject.toml
└── README.md
```

---

## License

MIT — see [LICENSE](LICENSE).
