from collections import Counter
from collections.abc import Iterator

from .base import Task

GLIDER = {(1, 0), (2, 1), (0, 2), (1, 2), (2, 2)}
GRID = 12


def run(size: int) -> Iterator[str]:
    alive = set(GLIDER)
    for step in range(1, size + 1):
        neighbours = Counter(
            (x + dx, y + dy) for x, y in alive for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy
        )
        alive = {cell for cell, n in neighbours.items() if n == 3 or (n == 2 and cell in alive)}
        board = "\n".join("".join("■" if (x, y) in alive else "·" for x in range(GRID)) for y in range(GRID // 2))
        yield f"generasi {step}/{size}\n{board}"


TASK = Task("life", "Game of Life", "Simulasi sel karya John Conway.", lambda size: size, run)
