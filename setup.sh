#!/bin/bash
cd "$(dirname "$0")"
echo "Creating virtual environment..."
python -m venv venv
# Use venv pip directly (works in Git Bash on Windows)
./venv/Scripts/pip install -r backend/requirements.txt
echo ""
echo "Setup complete!"
echo "  ./run_cli.sh     - CLI only"
echo "  ./run_api.sh     - API only (http://localhost:8000)"
echo "  ./run_frontend.sh - Frontend only (requires API running)"
echo "  ./run_all.sh     - API + Dashboard"
