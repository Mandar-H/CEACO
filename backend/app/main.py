"""CEACO FastAPI - Carbon-aware compute orchestration API."""
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.models import Device, Job, GridCarbon, ScheduleResult
from app.data_loader import load_devices, load_jobs, load_grid_carbon
from app.baseline_scheduler import run_baseline
from app.optimized_scheduler import run_optimized

app = FastAPI(
    title="CEACO",
    description="Carbon- & Embodied-Aware Compute Orchestrator",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory store (replace with SQLite for persistence)
_devices = []
_jobs = []
_grid_carbon = []
_last_baseline: Optional[ScheduleResult] = None
_last_optimized: Optional[ScheduleResult] = None


@app.on_event("startup")
def startup():
    global _devices, _jobs, _grid_carbon
    _devices = load_devices()
    _jobs = load_jobs()
    _grid_carbon = load_grid_carbon()


@app.get("/devices")
def list_devices():
    """List all devices."""
    return _devices


@app.post("/devices")
def add_device(device: Device):
    """Add a new device."""
    _devices.append(device)
    return {"status": "added", "device": device}


@app.get("/grid_carbon")
def list_grid_carbon():
    """List grid carbon intensity by hour."""
    return _grid_carbon


@app.get("/jobs")
def list_jobs():
    """List all jobs."""
    return _jobs


@app.post("/jobs")
def add_job(job: Job):
    """Add a new job."""
    _jobs.append(job)
    return {"status": "added", "job": job}


@app.post("/schedule/baseline")
def schedule_baseline():
    """Run baseline scheduler (ASAP, fastest device)."""
    global _last_baseline
    _last_baseline = run_baseline(_devices, _jobs, _grid_carbon)
    return _last_baseline


@app.post("/schedule/optimized")
def schedule_optimized():
    """Run carbon-aware optimized scheduler."""
    global _last_optimized
    baseline = run_baseline(_devices, _jobs, _grid_carbon)
    optimized = run_optimized(_devices, _jobs, _grid_carbon)
    _last_optimized = ScheduleResult(
        schedule=optimized.schedule,
        total_carbon_kg=optimized.total_carbon_kg,
        baseline_total_kg=baseline.total_carbon_kg,
    )
    return _last_optimized


@app.get("/results")
def get_results():
    """Get latest schedule results."""
    if _last_optimized:
        return _last_optimized
    if _last_baseline:
        return _last_baseline
    raise HTTPException(
        status_code=404,
        detail="No results yet. Run POST /schedule/baseline or POST /schedule/optimized first.",
    )
