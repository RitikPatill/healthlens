import pathlib

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from healthlens.config import settings
from healthlens.parser import parse_apple_health, parse_csv
from healthlens.stats import compute_summary

STATIC_DIR = pathlib.Path(__file__).parent / "static"

app = FastAPI(title="HealthLens", version="0.1.0")


@app.get("/")
def serve_ui() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok"}


@app.post("/upload")
async def upload_file(file: UploadFile = File(...)) -> dict:
    data = await file.read()
    try:
        if file.filename and file.filename.lower().endswith(".xml"):
            df = parse_apple_health(data)
        else:
            df = parse_csv(data)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

    summary = compute_summary(df, z_threshold=settings.anomaly_z_threshold)
    df["date"] = df["date"].astype(str)
    return {"records": df.to_dict(orient="records"), "count": len(df), "summary": summary}


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
