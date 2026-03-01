"""Load JSON data into Pydantic models."""
import json
from pathlib import Path
from app.models import Device, Job, GridCarbon

DATA_DIR = Path(__file__).parent.parent / "data"


def load_devices():
    with open(DATA_DIR / "devices.json") as f:
        return [Device(**d) for d in json.load(f)]


def load_jobs():
    with open(DATA_DIR / "jobs.json") as f:
        return [Job(**j) for j in json.load(f)]


def load_grid_carbon():
    with open(DATA_DIR / "grid_carbon.json") as f:
        return [GridCarbon(**g) for g in json.load(f)]
