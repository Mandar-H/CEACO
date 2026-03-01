#!/bin/bash
cd "$(dirname "$0")"
./venv/Scripts/python -m streamlit run frontend/app.py --server.port 8501
