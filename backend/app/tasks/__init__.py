"""Pekerjaan bawaan yang boleh dijalankan.

Edisi terbuka sengaja TIDAK menerima kode dari pengguna. Menjalankan kode orang lain dengan aman
membutuhkan isolasi khusus, jadi di sini pilihannya terbatas pada daftar ini.
"""
from . import kmeans, life, monte_carlo, primes, regression
from .base import Task

TASKS: dict[str, Task] = {m.TASK.id: m.TASK for m in (primes, monte_carlo, regression, kmeans, life)}

__all__ = ["TASKS", "Task"]
