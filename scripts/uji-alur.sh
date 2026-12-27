#!/usr/bin/env bash
# Uji alur lewat peramban di container sementara. Data ComputeHub yang sedang dipakai tidak tersentuh.
# Butuh: pip install -r e2e/requirements.txt && playwright install chromium
set -euo pipefail
cd "$(dirname "$0")/.."

export COMPOSE_PROJECT_NAME=computehub-uji PORT="${PORT_UJI:-18000}" STEP_SECONDS=1
export ALAMAT="http://localhost:$PORT" ADMIN=uji-admin SANDI
SANDI="$(head -c 18 /dev/urandom | base64 | tr '+/' '-_')"
trap 'docker compose down --volumes --timeout 2 >/dev/null 2>&1' EXIT

docker compose up --build --detach --wait
docker compose exec -T computehub python -m app.cli buat-admin "$ADMIN" "Admin Uji" <<<"$SANDI"
python3 -m pytest e2e "$@"
