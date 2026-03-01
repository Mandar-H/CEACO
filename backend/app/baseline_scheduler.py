"""Baseline: assign jobs ASAP, first-fit device (fastest first)."""
from typing import List

from app.models import Device, Job, GridCarbon, ScheduledJob, ScheduleResult
from app.carbon import calculate_total_carbon
from app.explain import generate_baseline_explanation


def run_baseline(
    devices: List,
    jobs: List,
    grid_carbon: List,
    current_hour: int = 0,
):
    """Assign each job to fastest device at earliest available time."""
    grid_by_hour = {g.hour: g.carbon_intensity for g in grid_carbon}
    schedule = []
    hour = current_hour

    for job in jobs:
        # Pick fastest device (highest performance_score)
        best_device = max(devices, key=lambda d: d.performance_score)
        carbon = calculate_total_carbon(job, best_device, hour, grid_by_hour)
        explanation = generate_baseline_explanation(job, best_device, hour)
        schedule.append(
            ScheduledJob(
                job=job,
                device_id=best_device.id,
                start_time=hour,
                total_carbon_kg=carbon,
                explanation=explanation,
            )
        )
        runtime = job.compute_units / best_device.performance_score
        hour = int(hour + runtime) % 24

    total = sum(s.total_carbon_kg for s in schedule)
    return ScheduleResult(schedule=schedule, total_carbon_kg=total)
