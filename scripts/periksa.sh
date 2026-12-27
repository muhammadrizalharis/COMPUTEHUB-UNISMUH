#!/usr/bin/env bash
# Jalankan semua pemeriksaan yang juga dijalankan CI. Pakai sebelum mengirim perubahan.
set -euo pipefail
cd "$(dirname "$0")/.."

python="${PYTHON:-backend/.venv/bin/python}"
[ -x "$python" ] || python=python3
python="$(command -v "$python")"
case "$python" in /*) ;; *) python="$PWD/$python" ;; esac

echo "==> Server"
(cd backend && "$python" -m pytest --quiet)

echo "==> Dokumentasi API sesuai kode"
PYTHONPATH=backend "$python" scripts/tulis_api.py --periksa

echo "==> Tampilan"
npm --prefix frontend run build --silent

echo "==> Skrip"
for berkas in scripts/*.sh; do bash -n "$berkas"; done

echo "Semua pemeriksaan lulus."
