#!/usr/bin/env bash
# Salin basis data tanpa menghentikan aplikasi. Pakai: ./scripts/cadangkan.sh [FOLDER]
set -euo pipefail
cd "$(dirname "$0")/.."

folder="${1:-cadangan}"
berkas="$folder/computehub-$(date +%Y%m%d-%H%M%S).db"
umask 077
mkdir -p "$folder"

# Fitur backup SQLite menghasilkan salinan yang utuh walau ada yang sedang menulis.
docker compose exec -T computehub python - >"$berkas.sementara" <<'PY'
import os, sqlite3, sys, tempfile
sumber = sqlite3.connect("file:/data/computehub.db?mode=ro", uri=True)
with tempfile.NamedTemporaryFile(dir="/data", suffix=".salinan") as f:
    with sqlite3.connect(f.name) as salinan:
        sumber.backup(salinan)
    if salinan.execute("PRAGMA integrity_check").fetchone() != ("ok",):
        sys.exit("salinan rusak")
    salinan.close()
    sys.stdout.buffer.write(open(f.name, "rb").read())
PY
mv "$berkas.sementara" "$berkas"
echo "Tersimpan: $berkas ($(du -h "$berkas" | cut -f1))"
