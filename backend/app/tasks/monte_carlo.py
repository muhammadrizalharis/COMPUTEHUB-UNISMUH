import random
from collections.abc import Iterator

from .base import Task

POINTS = 50_000


def run(size: int) -> Iterator[str]:
    rng, inside = random.Random(42), 0
    for step in range(1, size + 1):
        inside += sum(rng.random() ** 2 + rng.random() ** 2 <= 1 for _ in range(POINTS))
        yield f"langkah {step}/{size}: pi kira-kira {4 * inside / (step * POINTS):.4f}"


TASK = Task("monte-carlo", "Perkiraan pi", "Menebar titik acak di dalam persegi.", lambda size: size, run)
