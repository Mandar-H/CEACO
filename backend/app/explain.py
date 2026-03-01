"""Generate human-readable explanations per job."""
from app.models import Job, Device


def generate_baseline_explanation(job: Job, device: Device, start_time: int) -> str:
    return (
        f"Baseline: Job {job.id} assigned to {device.name} at hour {start_time} "
        "(ASAP, no carbon optimization)."
    )


def generate_optimized_explanation(
    job: Job, device: Device, start_time: int, grid_by_hour: dict
) -> str:
    parts = []
    if start_time > 0:
        carbon = grid_by_hour.get(start_time, 0.3)
        parts.append(
            f"delayed to hour {start_time} to use cleaner electricity "
            f"({carbon:.2f} kg/kWh)"
        )
    if device.embodied_carbon_kg < 200:
        parts.append("assigned to an existing device with lower lifecycle carbon")
    else:
        parts.append("assigned to best available device")
    return f"This job was {' and '.join(parts)}."
