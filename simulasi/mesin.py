"""Mesin simulasi: memutar waktu dari satu kejadian ke kejadian berikutnya tanpa menunggu sungguhan."""
import heapq
import random
from collections import Counter
from dataclasses import dataclass

from app.services.scheduler import Request

from .aturan import Aturan


@dataclass(frozen=True)
class Kiriman:
    """Satu job beserta waktu kedatangannya, dalam detik sejak simulasi dimulai."""

    datang: float
    job: Request


@dataclass(frozen=True)
class Riwayat:
    job: Request
    datang: float
    mulai: float
    selesai: float
    gpu: int

    @property
    def tunggu(self) -> float:
        return self.mulai - self.datang


def buat_beban(jumlah: int, orang: int, jeda: float, memori_gpu: int, benih: int = 1) -> list[Kiriman]:
    """Beban acak yang bisa diulang.

    Meniru pemakaian nyata: sebagian besar job kecil dan singkat, sedikit yang besar dan lama, dan
    orang pertama mengirim jauh lebih banyak daripada yang lain.
    """
    acak, waktu, hasil = random.Random(benih), 0.0, []
    bobot = [orang, *([1] * (orang - 1))]
    for nomor in range(1, jumlah + 1):
        waktu += acak.expovariate(1 / jeda)
        besar = acak.random() < 0.15
        memori = memori_gpu if besar else acak.choice([memori_gpu // 8, memori_gpu // 4, memori_gpu // 2])
        lama = acak.randint(300, 900) if besar else acak.randint(20, 240)
        pemilik = acak.choices(range(1, orang + 1), bobot)[0]
        hasil.append(Kiriman(waktu, Request(nomor, pemilik, memori, lama)))
    return hasil


def jalankan(beban: list[Kiriman], aturan: Aturan, gpu: int, memori_gpu: int) -> list[Riwayat]:
    """Jalankan seluruh beban dan kembalikan riwayat tiap job, urut nomor."""
    for kiriman in beban:
        if kiriman.job.memory_mb > memori_gpu:
            raise ValueError(f"job {kiriman.job.job_id} tidak akan pernah muat")
    datang = sorted(beban, key=lambda k: k.datang)
    waktu_datang = {k.job.job_id: k.datang for k in datang}
    sisa = {i: memori_gpu for i in range(gpu)}
    antrean: list[Request] = []
    berjalan: list[tuple[float, int, int, Request]] = []  # (selesai, nomor job, GPU, job)
    hasil: list[Riwayat] = []
    berikut = 0

    while berikut < len(datang) or berjalan:
        waktu = min(
            datang[berikut].datang if berikut < len(datang) else float("inf"),
            berjalan[0][0] if berjalan else float("inf"),
        )
        while berjalan and berjalan[0][0] <= waktu:
            _, _, nomor_gpu, job = heapq.heappop(berjalan)
            sisa[nomor_gpu] += job.memory_mb
        while berikut < len(datang) and datang[berikut].datang <= waktu:
            antrean.append(datang[berikut].job)
            berikut += 1

        pemilik = Counter(job.owner_id for *_, job in berjalan)
        mulai = dict(aturan(antrean, sisa, pemilik))
        for job in [j for j in antrean if j.job_id in mulai]:
            nomor_gpu = mulai[job.job_id]
            sisa[nomor_gpu] -= job.memory_mb
            if sisa[nomor_gpu] < 0:
                raise RuntimeError(f"aturan menaruh job {job.job_id} di GPU yang penuh")
            heapq.heappush(berjalan, (waktu + job.seconds, job.job_id, nomor_gpu, job))
            hasil.append(Riwayat(job, waktu_datang[job.job_id], waktu, waktu + job.seconds, nomor_gpu))
        antrean = [job for job in antrean if job.job_id not in mulai]

    if antrean:
        raise RuntimeError("aturan tidak pernah menjalankan sebagian job")
    return sorted(hasil, key=lambda r: r.job.job_id)
