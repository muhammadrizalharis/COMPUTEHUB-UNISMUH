#!/usr/bin/env bash
# Jalankan API dan tampilan sekaligus untuk pengembangan. Ctrl+C menghentikan keduanya.
set -euo pipefail
cd "$(dirname "$0")/.."

if [ ! -d backend/.venv ]; then
  python3 -m venv backend/.venv
  backend/.venv/bin/pip install --quiet --requirement backend/requirements-dev.txt
fi
[ -d frontend/node_modules ] || npm --prefix frontend ci

trap 'kill 0' EXIT
(cd backend && .venv/bin/uvicorn app.main:create_app --factory --reload) &
npm --prefix frontend run dev
