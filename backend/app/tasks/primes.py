import math
from collections.abc import Iterator

from .base import Task


def run(size: int) -> Iterator[str]:
    limit = size * 20_000
    yield f"Mencari bilangan prima sampai {limit:,}"
    sieve = bytearray([1]) * (limit + 1)
    sieve[0:2] = b"\0\0"
    for n in range(2, math.isqrt(limit) + 1):
        if sieve[n]:
            sieve[n * n :: n] = bytes(len(range(n * n, limit + 1, n)))
    yield f"Ditemukan {sum(sieve):,} bilangan prima"


TASK = Task("primes", "Hitung bilangan prima", "Saringan Eratosthenes.", lambda size: 2, run)
