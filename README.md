# CEACO

Carbon- & Embodied-Aware Compute Orchestrator — schedule jobs when the grid is greenest.

## Setup

```bash
./setup.sh
```

## Run

| Command | Purpose |
|---------|---------|
| `./run_all.sh` | API + Dashboard (http://localhost:8501) |
| `./run_api.sh` | API only (http://localhost:8000) |
| `./run_frontend.sh` | Dashboard only (API must be running) |
| `./run_cli.sh` | CLI output only |

## Structure

```
c.e.a.c.o/
├── backend/app/     # FastAPI, schedulers, carbon logic
├── backend/data/   # devices.json, jobs.json, grid_carbon.json
├── frontend/       # Streamlit dashboard
└── main.py         # CLI entry
```

## API

- `GET/POST /devices` — `GET/POST /jobs` — `GET /grid_carbon`
- `POST /schedule/baseline` — `POST /schedule/optimized` — `GET /results`

Docs: http://localhost:8000/docs
