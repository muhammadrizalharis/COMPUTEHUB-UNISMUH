"""Tulis docs/API.md dari kode, supaya dokumentasinya tidak pernah tertinggal.

    PYTHONPATH=backend python scripts/tulis_api.py            menulis
    PYTHONPATH=backend python scripts/tulis_api.py --periksa  gagal bila berkasnya sudah usang
"""
import sys
from pathlib import Path

from app.core.config import Settings
from app.main import create_app

BERKAS = Path(__file__).resolve().parents[1] / "docs" / "API.md"
PEMBUKA = """# API

> Berkas ini dibuat otomatis oleh `scripts/tulis_api.py`. Jangan disunting langsung.

- Semua jalur selain bertanda 🔓 butuh cookie sesi dari `POST /api/auth/login`.
- Permintaan selain `GET` wajib menyertakan header `X-Requested-With: computehub`.
- Kesalahan dikirim sebagai `{"detail": "pesan"}`. Bentuk lengkapnya tersedia di `/api/openapi.json`.
- Contoh pemakaian dari Python ada di `contoh/klien.py`.
"""
TERBUKA = {"/api/health", "/api/auth/config", "/api/auth/login", "/api/auth/register"}


def tipe(skema: dict) -> str:
    if "$ref" in skema:
        return skema["$ref"].rsplit("/", 1)[-1]
    if "anyOf" in skema:
        return " atau ".join(tipe(s) for s in skema["anyOf"])
    if "enum" in skema:
        return ", ".join(f"`{v}`" for v in skema["enum"])
    batas = [f"{tanda}{skema[k]}" for k, tanda in (("minimum", "≥ "), ("maximum", "≤ ")) if k in skema]
    batas += [f"{skema[k]} huruf" for k in ("maxLength",) if k in skema]
    nama = {"string": "teks", "integer": "bilangan", "number": "angka", "boolean": "ya/tidak", "null": "kosong"}
    dasar = nama.get(skema.get("type", ""), skema.get("type", "bebas"))
    return f"{dasar} ({', '.join(batas)})" if batas else dasar


def bagian(jalur: str, metode: str, op: dict, komponen: dict) -> str:
    gembok = " 🔓" if jalur in TERBUKA else ""
    baris = [f"### `{metode.upper()} {jalur}`{gembok}", ""]
    isian = [(p["name"], p["schema"], p.get("required", False)) for p in op.get("parameters", [])]
    if "requestBody" in op:
        skema = op["requestBody"]["content"]["application/json"]["schema"]
        skema = komponen[tipe(skema)]
        isian += [(n, s, n in skema.get("required", [])) for n, s in skema["properties"].items()]
    if isian:
        baris += ["| Isian | Bentuk | Wajib |", "|---|---|---|"]
        baris += [f"| `{n}` | {tipe(s)} | {'ya' if wajib else 'tidak'} |" for n, s, wajib in isian] + [""]
    return "\n".join(baris)


def susun() -> str:
    skema = create_app(Settings(database_url="sqlite://")).openapi()
    komponen, kelompok = skema["components"]["schemas"], {}
    for jalur, isi in skema["paths"].items():
        for metode, op in isi.items():
            kelompok.setdefault(op["tags"][0], []).append(bagian(jalur, metode, op, komponen))
    return "\n".join([PEMBUKA, *(f"## {nama.capitalize()}\n\n" + "\n".join(b) for nama, b in kelompok.items())])


def main() -> int:
    isi = susun()
    if "--periksa" in sys.argv:
        if BERKAS.read_text(encoding="utf-8") != isi:
            print("docs/API.md sudah usang. Jalankan scripts/tulis_api.py.", file=sys.stderr)
            return 1
        return 0
    BERKAS.write_text(isi, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
