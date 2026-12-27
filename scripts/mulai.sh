#!/usr/bin/env bash
# Bangun dan jalankan ComputeHub dengan Docker, lalu buat admin pertama.
# Pakai: ./scripts/mulai.sh [NAMA_PENGGUNA_ADMIN]
set -euo pipefail
cd "$(dirname "$0")/.."

command -v docker >/dev/null || { echo "Docker belum terpasang." >&2; exit 1; }
docker compose up --build --detach

printf 'Menunggu aplikasi siap'
for _ in $(seq 60); do
  if [ "$(docker compose ps --format '{{.Health}}' computehub)" = healthy ]; then
    printf '\nSiap di http://localhost:%s\n' "${PORT:-8000}"
    if [ $# -gt 0 ]; then
      docker compose exec computehub python -m app.cli buat-admin "$1" "$1"
    else
      echo "Buat admin: ./scripts/mulai.sh NAMA_PENGGUNA"
    fi
    exit 0
  fi
  printf '.'
  sleep 1
done
printf '\nAplikasi belum siap setelah 60 detik. Lihat: docker compose logs\n' >&2
exit 1
