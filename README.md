# HealthLens

![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue) ![License MIT](https://img.shields.io/badge/license-MIT-green) ![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen)

**Privacy-first, self-hosted wearable insights.** Drop in your Apple Health XML export (or a Garmin/Fitbit CSV), get interactive charts and an AI-generated plain-English summary of your last 30 days — sleep quality, step trends, resting HR drift, anomaly days, and weekly pattern changes. Everything runs locally; only aggregated stats leave your machine.

![Demo](assets/demo.gif)
> GIF coming in M6

---

## What works (M2 — data ingestion + parsing)

- `POST /upload` accepts an Apple Health `export.xml` or a Garmin/Fitbit `.csv` and returns normalised daily records as JSON
- `src/healthlens/parser.py` parses step count, resting HR (mean per day), sleep duration (asleep records only, attributed to start date), and active energy from Apple Health XML; validates required columns for CSV uploads
- Normalised DataFrame columns: `date, steps, sleep_hours, resting_hr, active_kcal`
- 11 unit + integration tests covering both parsers and the upload endpoint (all passing)

### Also in place (M1 — scaffold)

- `GET /health` returns `{"status": "ok"}`
- `config.py` loads settings from environment / `.env` via pydantic-settings
- MIT license, `.gitignore`, and `exports/` drop-folder scaffolded

Aggregation, LLM analysis, and the UI are planned for later milestones (see Roadmap).

---

## Quick-start

```bash
git clone https://github.com/your-handle/healthlens.git
cd healthlens
pip install -r requirements.txt
cd src
uvicorn healthlens.main:app --reload
```

Open http://localhost:8000/health — you should see `{"status": "ok"}`.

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
│   ├── aggregator.py  # (M3) daily/weekly roll-ups, z-score anomalies
│   └── analyst.py     # (M4) Claude API call, prompt construction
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
| M3 | Daily/weekly aggregation; z-score anomaly detection | planned |
| M4 | Claude API integration; prompt construction; summary response | planned |
| M5 | Interactive charts (<!-- TODO: pick charting library -->) | planned |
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
│       ├── main.py         # FastAPI app + /health + /upload routes
│       ├── config.py       # Env-based settings (pydantic-settings)
│       └── parser.py       # (M2) Apple Health XML + CSV ingestion
├── tests/
│   ├── fixtures/
│   │   ├── sample_export.xml   # Minimal Apple Health XML fixture
│   │   └── sample_export.csv   # Minimal CSV fixture
│   ├── test_health_endpoint.py
│   ├── test_parser.py
│   └── test_upload_endpoint.py
├── exports/              # Drop health export files here (git-ignored)
├── assets/               # Screenshots / demo GIF
├── requirements.txt
├── pyproject.toml
└── README.md
```

---

## License

MIT — see [LICENSE](LICENSE).
