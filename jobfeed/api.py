"""HTTP API for the fresher job feed."""
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Query

from jobfeed.feed import load, search

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"

app = FastAPI(title="Beep Job Feed API")


@app.get("/jobs")
def get_jobs(
    city: Optional[str] = Query(default=None, description="Filter jobs by city"),
    q: Optional[str] = Query(default=None, description="Search job titles/roles"),
    fresher_only: bool = Query(default=True, description="Filter fresher-friendly jobs"),
):
    jobs = load(DATA_PATH)
    results = search(jobs, city=city, role_contains=q, fresher_only=fresher_only)
    results.sort(key=lambda j: j.get("posted_on") or "", reverse=True)
    return {"count": len(results), "jobs": results}
