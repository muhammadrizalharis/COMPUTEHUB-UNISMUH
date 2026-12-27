"""Angka untuk menilai sebuah aturan antrean."""
from collections import defaultdict
from dataclasses import dataclass
from statistics import mean

from .mesin import Riwayat


@dataclass(frozen=True)
class Nilai:
    rata_tunggu: float
    tunggu_terlama: float
    tunggu_job_besar: float
    pemakaian: float
    keadilan: float


def indeks_jain(nilai: list[float]) -> float:
    """1 berarti semua diperlakukan sama; mendekati 0 berarti satu orang menanggung semuanya."""
    jumlah_kuadrat = sum(x * x for x in nilai)
    return sum(nilai) ** 2 / (len(nilai) * jumlah_kuadrat) if jumlah_kuadrat else 1.0


def nilai(riwayat: list[Riwayat], gpu: int, memori_gpu: int) -> Nilai:
    if not riwayat:
        raise ValueError("riwayat kosong")
    per_orang: dict[int, list[float]] = defaultdict(list)
    for r in riwayat:
        # Tunggu dibagi lama kerja: menunggu semenit terasa berat untuk job sepuluh detik.
        per_orang[r.job.owner_id].append(1 + r.tunggu / r.job.seconds)
    besar = [r.tunggu for r in riwayat if r.job.memory_mb == memori_gpu]
    rentang = max(r.selesai for r in riwayat) - min(r.datang for r in riwayat)
    terpakai = sum(r.job.memory_mb * r.job.seconds for r in riwayat)
    return Nilai(
        rata_tunggu=mean(r.tunggu for r in riwayat),
        tunggu_terlama=max(r.tunggu for r in riwayat),
        tunggu_job_besar=mean(besar) if besar else 0.0,
        pemakaian=terpakai / (rentang * gpu * memori_gpu),
        keadilan=indeks_jain([mean(x) for x in per_orang.values()]),
    )
