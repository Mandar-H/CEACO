"""
CEACO - Carbon- & Embodied-Aware Compute Orchestrator
Core data models (Pydantic)
"""
from typing import List, Optional
from pydantic import BaseModel, Field


# ============ A. Device Model ============
class Device(BaseModel):
    """Hardware + lifecycle encoding."""

    id: str
    name: str
    performance_score: float = Field(gt=0, description="Compute units per hour")
    power_kw: float = Field(gt=0, description="Power consumption in kW")
    embodied_carbon_kg: float = Field(ge=0, description="Lifecycle embodied carbon in kg CO2")
    expected_lifetime_jobs: int = Field(gt=0, description="Expected jobs over device lifetime")


# ============ B. Job Model ============
class Job(BaseModel):
    """Work unit decoupled from hardware. Allows delay decisions."""

    id: str
    compute_units: float = Field(gt=0, description="Amount of compute required")
    deadline: Optional[int] = Field(None, description="Latest hour to complete (optional)")
    flexibility: float = Field(ge=0, le=1, default=1.0, description="0=urgent, 1=fully flexible")


# ============ C. Grid Carbon Model ============
class GridCarbon(BaseModel):
    """Predictive signal for carbon intensity by hour."""

    hour: int = Field(ge=0, le=23)
    carbon_intensity: float = Field(ge=0, description="kg CO2 per kWh")


# ============ Schedule Result Models ============
class ScheduledJob(BaseModel):
    """A job with its schedule assignment."""

    job: Job
    device_id: str
    start_time: int  # hour (0-23)
    total_carbon_kg: float
    explanation: str


class ScheduleResult(BaseModel):
    """Full schedule output."""

    schedule: List[ScheduledJob]
    total_carbon_kg: float
    baseline_total_kg: Optional[float] = None  # for comparison when running optimized
