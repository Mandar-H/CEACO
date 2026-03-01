#!/bin/bash
cd "$(dirname "$0")"

echo "Starting CEACO API on http://localhost:8000 ..."
(cd backend && ../venv/Scripts/python -m uvicorn app.main:app --host 0.0.0.0 --port 8000) &
API_PID=$!

sleep 3

echo "Starting CEACO Frontend on http://localhost:8501 ..."
./venv/Scripts/python -m streamlit run frontend/app.py --server.port 8501

# When Streamlit exits, kill the API
kill $API_PID 2>/dev/null
