"""Carbon-aware: pick best device + best time within flexibility."""
from typing import List

from app.models import Device, Job, GridCarbon, ScheduledJob, ScheduleResult
from app.carbon import calculate_total_carbon
from app.explain import generate_optimized_explanation


def run_optimized(
    devices: List,
    jobs: List,
    grid_carbon: List,
    current_hour: int = 0,
):
    """Assign each job to device and time that minimizes total carbon."""
    grid_by_hour = {g.hour: g.carbon_intensity for g in grid_carbon}
    schedule = []
    used_hours = {}  # device_id -> next free hour

    for job in jobs:
        # Max delay hours based on flexibility (0-12 hours)
        max_delay = int(job.flexibility * 12)
        deadline = job.deadline

        best_carbon = float("inf")
        best_device = None
        best_start = current_hour

        for device in devices:
            device_free_at = used_hours.get(device.id, current_hour)
            # Try starting at device_free_at, device_free_at+1, ... up to max_delay
            for delay in range(max_delay + 1):
                start_time = (device_free_at + delay) % 24
                if deadline is not None and start_time > deadline:
                    continue
                carbon = calculate_total_carbon(job, device, start_time, grid_by_hour)
                if carbon < best_carbon:
                    best_carbon = carbon
                    best_device = device
                    best_start = start_time

        if not best_device:
            # Fallback: use lowest-carbon device at earliest available time
            best_device = min(
                devices,
                key=lambda d: calculate_total_carbon(
                    job, d, used_hours.get(d.id, current_hour), grid_by_hour
                ),
            )
            best_start = used_hours.get(best_device.id, current_hour)
            best_carbon = calculate_total_carbon(
                job, best_device, best_start, grid_by_hour
            )

        explanation = generate_optimized_explanation(
            job, best_device, best_start, grid_by_hour
        )
        schedule.append(
            ScheduledJob(
                job=job,
                device_id=best_device.id,
                start_time=best_start,
                total_carbon_kg=best_carbon,
                explanation=explanation,
            )
        )
        runtime = job.compute_units / best_device.performance_score
        used_hours[best_device.id] = int(best_start + runtime)

    total = sum(s.total_carbon_kg for s in schedule)
    return ScheduleResult(schedule=schedule, total_carbon_kg=total)
