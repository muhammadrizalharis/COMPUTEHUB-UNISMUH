"""Bandingkan aturan antrean: PYTHONPATH=backend python -m simulasi --job 300 --gpu 2"""
import argparse
from statistics import mean

from .aturan import ATURAN
from .mesin import buat_beban, jalankan
from .ukuran import Nilai, nilai

KOLOM = [
    ("rata_tunggu", "rata tunggu", "{:.0f} dtk"),
    ("tunggu_terlama", "terlama", "{:.0f} dtk"),
    ("tunggu_job_besar", "job besar", "{:.0f} dtk"),
    ("pemakaian", "GPU terpakai", "{:.0%}"),
    ("keadilan", "keadilan", "{:.2f}"),
]


def bandingkan(job: int, orang: int, jeda: float, gpu: int, memori: int, ulang: int) -> dict[str, Nilai]:
    """Rata-rata dari beberapa beban acak, supaya hasilnya tidak bergantung pada satu kebetulan."""
    hasil = {}
    for nama, aturan in ATURAN.items():
        semua = [
            nilai(jalankan(buat_beban(job, orang, jeda, memori, benih), aturan, gpu, memori), gpu, memori)
            for benih in range(1, ulang + 1)
        ]
        hasil[nama] = Nilai(**{k: mean(getattr(n, k) for n in semua) for k, _, _ in KOLOM})
    return hasil


def tabel(hasil: dict[str, Nilai]) -> str:
    baris = [["aturan", *(judul for _, judul, _ in KOLOM)]]
    baris += [[nama, *(bentuk.format(getattr(n, k)) for k, _, bentuk in KOLOM)] for nama, n in hasil.items()]
    lebar = [max(len(b[i]) for b in baris) for i in range(len(baris[0]))]
    return "\n".join("  ".join(sel.ljust(w) for sel, w in zip(b, lebar)).rstrip() for b in baris)


def main() -> None:
    p = argparse.ArgumentParser(description="Bandingkan aturan antrean GPU")
    p.add_argument("--job", type=int, default=200, help="jumlah job per beban")
    p.add_argument("--orang", type=int, default=8, help="jumlah pengguna")
    p.add_argument("--jeda", type=float, default=45, help="jeda rata-rata antar job, detik")
    p.add_argument("--gpu", type=int, default=2)
    p.add_argument("--memori", type=int, default=8192, help="memori per GPU, MB")
    p.add_argument("--ulang", type=int, default=20, help="jumlah beban acak")
    a = p.parse_args()
    print(tabel(bandingkan(a.job, a.orang, a.jeda, a.gpu, a.memori, a.ulang)))


if __name__ == "__main__":
    main()
