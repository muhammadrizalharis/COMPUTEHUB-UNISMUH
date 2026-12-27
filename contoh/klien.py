"""Contoh memakai API dari Python, tanpa pustaka tambahan.

    python contoh/klien.py ani kirim monte-carlo --ukuran 5
    python contoh/klien.py ani daftar
    python contoh/klien.py ani batal 3

Kata sandi ditanyakan saat dijalankan.
"""
import argparse
import getpass
import json
import sys
import time
from http.cookiejar import CookieJar
from urllib.error import HTTPError
from urllib.request import HTTPCookieProcessor, Request, build_opener

SELESAI = {"done", "failed", "cancelled"}


class GagalApi(Exception):
    pass


class Klien:
    def __init__(self, alamat: str = "http://localhost:8000"):
        self.alamat = alamat.rstrip("/")
        # Sesi disimpan di cookie, sama seperti peramban.
        self._buka = build_opener(HTTPCookieProcessor(CookieJar())).open

    def minta(self, metode: str, jalur: str, isi: dict | None = None):
        data = json.dumps(isi or {}).encode() if metode != "GET" else None
        permintaan = Request(
            f"{self.alamat}/api{jalur}", data, method=metode,
            headers={"Content-Type": "application/json", "X-Requested-With": "computehub"},
        )
        try:
            with self._buka(permintaan, timeout=15) as jawaban:
                return json.loads(jawaban.read() or "null")
        except HTTPError as galat:
            pesan = json.loads(galat.read() or "{}").get("detail")
            raise GagalApi(pesan if isinstance(pesan, str) else "Isian belum benar.") from None

    def masuk(self, pengguna: str, sandi: str) -> dict:
        return self.minta("POST", "/auth/login", {"username": pengguna, "password": sandi})

    def kirim(self, pekerjaan: str, ukuran: int, memori: int) -> dict:
        return self.minta("POST", "/jobs", {"task": pekerjaan, "size": ukuran, "memory_mb": memori})

    def daftar(self) -> list[dict]:
        return self.minta("GET", "/jobs")

    def batal(self, nomor: int) -> dict:
        return self.minta("POST", f"/jobs/{nomor}/cancel")

    def ikuti(self, nomor: int, jeda: float = 1):
        """Hasilkan potongan log baru sampai job selesai."""
        terbaca = 0
        while True:
            job = self.minta("GET", f"/jobs/{nomor}")
            if len(job["log"]) > terbaca:
                yield job["log"][terbaca:].strip("\n")
                terbaca = len(job["log"])
            if job["status"] in SELESAI:
                return
            time.sleep(jeda)


def main() -> int:
    p = argparse.ArgumentParser(description="Klien ComputeHub")
    p.add_argument("pengguna")
    p.add_argument("--alamat", default="http://localhost:8000")
    perintah = p.add_subparsers(dest="perintah", required=True)
    kirim = perintah.add_parser("kirim", help="kirim job dan ikuti log-nya")
    kirim.add_argument("pekerjaan")
    kirim.add_argument("--ukuran", type=int, default=3)
    kirim.add_argument("--memori", type=int, default=2048)
    perintah.add_parser("daftar", help="tampilkan job terbaru")
    perintah.add_parser("batal", help="batalkan job").add_argument("nomor", type=int)
    a = p.parse_args()

    klien = Klien(a.alamat)
    try:
        klien.masuk(a.pengguna, getpass.getpass("Kata sandi: "))
        if a.perintah == "kirim":
            job = klien.kirim(a.pekerjaan, a.ukuran, a.memori)
            print(f"Job #{job['id']} masuk antrean")
            for potongan in klien.ikuti(job["id"]):
                print(potongan)
        elif a.perintah == "daftar":
            for job in klien.daftar():
                print(f"#{job['id']:<5} {job['task']:<14} {job['status']}")
        else:
            print(f"Job #{klien.batal(a.nomor)['id']} dibatalkan")
    except (GagalApi, OSError) as galat:
        print(galat, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
