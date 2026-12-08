from pathlib import Path
from typing import Optional
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from jobfeed.feed import load, search

app = FastAPI(title="Fresher Job Feed API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

JOBS = load("data/jobs.json")


@app.get("/jobs")
def get_jobs(
    city: Optional[str] = Query(default=None),
    q: Optional[str] = Query(default=None),
    fresher_only: bool = Query(default=True),
):
    return search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)


@app.get("/")
def home():
    index_file = Path("index.html")
    if index_file.exists():
        return FileResponse(index_file)
    return {"status": "ok", "endpoint": "/jobs?city=Pune&q=analyst"}