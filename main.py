"""CEACO - Carbon- & Embodied-Aware Compute Orchestrator (CLI)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "backend"))

from app.data_loader import load_devices, load_jobs, load_grid_carbon
from app.baseline_scheduler import run_baseline
from app.optimized_scheduler import run_optimized


def main():
    devices = load_devices()
    jobs = load_jobs()
    grid = load_grid_carbon()

    baseline = run_baseline(devices, jobs, grid)
    print("Baseline Schedule")
    print("-" * 40)
    for s in baseline.schedule:
        print(f"  {s.job.id} -> {s.device_id} @ hour {s.start_time}: {s.total_carbon_kg:.2f} kg CO2")
    print(f"Total: {baseline.total_carbon_kg:.2f} kg CO2\n")

    optimized = run_optimized(devices, jobs, grid)
    print("Carbon-Aware Schedule")
    print("-" * 40)
    for s in optimized.schedule:
        print(f"  {s.job.id} -> {s.device_id} @ hour {s.start_time}: {s.total_carbon_kg:.2f} kg CO2")
        print(f"    {s.explanation}")
    print(f"Total: {optimized.total_carbon_kg:.2f} kg CO2")

    if baseline.total_carbon_kg > 0:
        savings = (baseline.total_carbon_kg - optimized.total_carbon_kg) / baseline.total_carbon_kg * 100
        print(f"\nCarbon savings: {savings:.1f}%")


if __name__ == "__main__":
    main()
