import random
from collections.abc import Iterator
from math import dist

from .base import Task

CENTERS = [(0, 0), (6, 6), (0, 6)]


def run(size: int) -> Iterator[str]:
    rng = random.Random(3)
    points = [(rng.gauss(cx, 1), rng.gauss(cy, 1)) for cx, cy in CENTERS for _ in range(300)]
    centroids = rng.sample(points, len(CENTERS))
    for step in range(1, size + 1):
        groups: list[list[tuple[float, float]]] = [[] for _ in centroids]
        for point in points:
            groups[min(range(len(centroids)), key=lambda i: dist(point, centroids[i]))].append(point)
        centroids = [
            (sum(x for x, _ in g) / len(g), sum(y for _, y in g) / len(g)) if g else old
            for g, old in zip(groups, centroids)
        ]
        yield f"putaran {step}/{size}: isi kelompok {sorted(map(len, groups))}"


TASK = Task("kmeans", "Kelompokkan data", "K-means untuk 900 titik dalam tiga kelompok.", lambda size: size, run)
