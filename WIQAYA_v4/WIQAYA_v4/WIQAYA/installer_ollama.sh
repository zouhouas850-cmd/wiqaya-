#!/bin/sh
# Linux / macOS. Installer d'abord Ollama : https://ollama.com/download
set -e
cd "$(dirname "$0")"
ollama pull qwen3.5:4b
[ -f .env ] || cp ollama.env .env
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/streamlit run app.py
