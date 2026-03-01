#!/bin/bash
cd "$(dirname "$0")/backend"
../venv/Scripts/python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
