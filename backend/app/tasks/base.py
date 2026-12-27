from collections.abc import Callable, Iterator
from dataclasses import dataclass


@dataclass(frozen=True)
class Task:
    """Satu jenis pekerjaan. `run` menerima ukuran 1-10 dan menghasilkan satu baris log per langkah."""

    id: str
    title: str
    description: str
    steps: Callable[[int], int]
    run: Callable[[int], Iterator[str]]
