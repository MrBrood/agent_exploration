#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
exec uv run uvicorn factory_agent.api.app:create_app --factory \
  --host "${HOST:-127.0.0.1}" --port "${PORT:-8000}"
