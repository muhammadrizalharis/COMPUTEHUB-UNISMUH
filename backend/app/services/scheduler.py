"""Pembagian GPU: fungsi murni tanpa basis data, supaya mudah diuji dan dipelajari."""
from collections import Counter
from collections.abc import Mapping, Sequence
from typing import NamedTuple


class Request(NamedTuple):
    job_id: int
    owner_id: int
    memory_mb: int
    seconds: int = 0  # perkiraan lama kerja, hanya dipakai estimate_starts


class Running(NamedTuple):
    owner_id: int
    gpu: int
    memory_mb: int
    seconds_left: float


def place(
    queue: Sequence[Request],
    free_mb: Mapping[int, int],
    running: Mapping[int, int],
    max_running: int,
    slots: int,
) -> list[tuple[int, int]]:
    """Tentukan (job, GPU) yang bisa mulai sekarang.

    - Pemilik yang jatah berjalannya sudah penuh dilewati, tanpa menahan orang lain.
    - Selain itu urutan kedatangan dijaga: bila antrean terdepan belum muat, yang di belakangnya
      ikut menunggu. Dengan begitu job besar tidak terus-menerus disalip job kecil.
    - GPU yang paling lega dipilih lebih dulu agar beban merata.
    """
    free, active, placed = dict(free_mb), Counter(running), []
    for request in queue:
        if len(placed) >= slots:
            break
        if active[request.owner_id] >= max_running:
            continue
        gpu = max(free, key=lambda index: (free[index], -index))
        if free[gpu] < request.memory_mb:
            break
        free[gpu] -= request.memory_mb
        active[request.owner_id] += 1
        placed.append((request.job_id, gpu))
    return placed


def estimate_starts(
    queue: Sequence[Request],
    running: Sequence[Running],
    free_mb: Mapping[int, int],
    max_running: int,
    slots: int,
) -> dict[int, float]:
    """Perkirakan berapa detik lagi tiap job mulai, dengan memutar maju antrean di memori."""
    waiting, busy, free = list(queue), list(running), dict(free_mb)
    clock, starts = 0.0, {}
    while waiting:
        owners = Counter(item.owner_id for item in busy)
        placed = dict(place(waiting, free, owners, max_running, slots - len(busy)))
        for request in [r for r in waiting if r.job_id in placed]:
            gpu = placed[request.job_id]
            starts[request.job_id] = clock
            free[gpu] -= request.memory_mb
            busy.append(Running(request.owner_id, gpu, request.memory_mb, clock + request.seconds))
        waiting = [r for r in waiting if r.job_id not in placed]
        if not busy:
            break  # tidak ada yang akan selesai, jadi sisanya tidak pernah muat
        done = min(busy, key=lambda item: item.seconds_left)
        busy.remove(done)
        clock = max(clock, done.seconds_left)
        free[done.gpu] += done.memory_mb
    return starts
