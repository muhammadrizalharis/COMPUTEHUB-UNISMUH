#!/usr/bin/env bash
# Ganti basis data dengan sebuah cadangan. Data sekarang dicadangkan lebih dulu.
# Pakai: ./scripts/pulihkan.sh cadangan/computehub-....db
set -euo pipefail
cd "$(dirname "$0")/.."

berkas="${1:?Tulis berkas cadangannya}"
[ "$(head -c 15 "$berkas")" = "SQLite format 3" ] || { echo "Ini bukan basis data SQLite." >&2; exit 1; }
read -rp "Semua data sekarang akan diganti dengan $berkas. Lanjutkan? (ya/tidak) " jawab
[ "$jawab" = ya ] || exit 1

./scripts/cadangkan.sh
docker compose stop computehub
docker compose run --rm --no-deps -T computehub \
  sh -c 'cat >/data/baru.db && rm -f /data/computehub.db-wal /data/computehub.db-shm && mv /data/baru.db /data/computehub.db' \
  <"$berkas"
docker compose start computehub
echo "Selesai. Semua orang perlu masuk lagi bila sesinya tidak ada di cadangan."
