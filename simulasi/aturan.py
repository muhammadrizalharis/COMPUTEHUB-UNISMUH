"""Aturan antrean yang dibandingkan.

Tiap aturan menerima antrean, sisa memori GPU, dan jumlah job berjalan per pemilik, lalu
mengembalikan pasangan (job, GPU) yang mulai sekarang. Bentuknya sama dengan penjadwal aplikasi,
sehingga aturan yang menang di sini bisa langsung dipasang di backend/app/services/scheduler.py.
"""
from collections import Counter
from collections.abc import Callable, Mapping, Sequence

from app.services.scheduler import Request, place

Aturan = Callable[[Sequence[Request], Mapping[int, int], Mapping[int, int]], list[tuple[int, int]]]
JATAH = 2


def aplikasi(antrean, sisa, berjalan):
    """Aturan yang dipakai aplikasi: urut kedatangan, dengan jatah berjalan per orang."""
    return place(antrean, sisa, berjalan, max_running=JATAH, slots=len(antrean))


def tanpa_jatah(antrean, sisa, berjalan):
    """Urut kedatangan tanpa batas per orang. Satu orang bisa memenuhi semua GPU."""
    return place(antrean, sisa, berjalan, max_running=len(antrean) + sum(berjalan.values()), slots=len(antrean))


def _isi_celah(antrean, sisa):
    bebas, hasil = dict(sisa), []
    for job in antrean:
        gpu = max(bebas, key=lambda i: (bebas[i], -i))
        if bebas[gpu] >= job.memory_mb:
            bebas[gpu] -= job.memory_mb
            hasil.append((job.job_id, gpu))
    return hasil


def isi_celah(antrean, sisa, berjalan):
    """Job yang muat boleh menyalip. GPU jarang menganggur, tetapi job besar bisa menunggu lama."""
    return _isi_celah(antrean, sisa)


def tersingkat_dulu(antrean, sisa, berjalan):
    """Job tercepat didahulukan. Rata-rata tunggu paling kecil, tetapi job panjang terus tergeser."""
    return _isi_celah(sorted(antrean, key=lambda job: (job.seconds, job.job_id)), sisa)


def bergiliran(antrean, sisa, berjalan):
    """Orang yang paling sedikit memakai GPU saat ini didahulukan."""
    giliran, urutan = Counter(berjalan), []
    for job in antrean:
        urutan.append((giliran[job.owner_id], job.job_id, job))
        giliran[job.owner_id] += 1
    return _isi_celah([job for _, _, job in sorted(urutan)], sisa)


ATURAN: dict[str, Aturan] = {
    "aplikasi": aplikasi,
    "tanpa-jatah": tanpa_jatah,
    "isi-celah": isi_celah,
    "tersingkat": tersingkat_dulu,
    "bergiliran": bergiliran,
}
