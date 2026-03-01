"""Pure carbon calculation - no side effects."""
from app.models import Job, Device


def calculate_total_carbon(
    job: Job,
    device: Device,
    start_time: int,
    grid_carbon_by_hour: dict,
) -> float:
    """
    Returns total carbon (kg CO2) for running job on device at start_time.

    Formula:
    - runtime = job.compute_units / device.performance_score
    - operational_carbon = runtime × device.power × grid_carbon
    - embodied_carbon_share = device.embodied_carbon / device.expected_lifetime_jobs
    - total_carbon = operational + embodied_share
    """
    runtime_hours = job.compute_units / device.performance_score
    carbon_at_hour = grid_carbon_by_hour.get(start_time % 24, 0.3)  # default fallback
    operational_carbon = runtime_hours * device.power_kw * carbon_at_hour
    embodied_share = device.embodied_carbon_kg / device.expected_lifetime_jobs
    return operational_carbon + embodied_share
