#!/usr/bin/env bash
# Start the FastAPI server for n8n → Browser Use. Run from repo root: ./scripts/run-api.sh
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [[ ! -d .venv ]]; then
  echo "No .venv found. Run: uv venv && uv pip install -r requirements.txt" >&2
  exit 1
fi

if [[ -f .env ]]; then
  set -a
  # shellcheck source=/dev/null
  source .env
  set +a
fi

echo "Starting API on http://0.0.0.0:8000  (health: http://127.0.0.1:8000/health)"
exec uv run uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
