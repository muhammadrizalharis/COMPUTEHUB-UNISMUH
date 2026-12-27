import random
from collections.abc import Iterator

from .base import Task

RATE = 0.1


def run(size: int) -> Iterator[str]:
    rng = random.Random(7)
    points = [(i / 100, 2 * i / 100 + 1 + rng.gauss(0, 0.1)) for i in range(200)]
    slope = intercept = 0.0
    for epoch in range(1, size + 1):
        for _ in range(100):
            errors = [(slope * x + intercept - y, x) for x, y in points]
            slope -= RATE * sum(e * x for e, x in errors) / len(points)
            intercept -= RATE * sum(e for e, _ in errors) / len(points)
        loss = sum((slope * x + intercept - y) ** 2 for x, y in points) / len(points)
        yield f"epoch {epoch}/{size}: loss {loss:.5f}"
    yield f"Hasil: y = {slope:.2f}x + {intercept:.2f}"


TASK = Task("regression", "Latih regresi linear", "Mencari garis terbaik dengan gradient descent.",
            lambda size: size + 1, run)
