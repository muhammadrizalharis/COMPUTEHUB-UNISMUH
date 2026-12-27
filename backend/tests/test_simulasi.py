from pathlib import Path

import pytest
from simulasi.__main__ import bandingkan, tabel
from simulasi.aturan import ATURAN
from simulasi.mesin import Kiriman, buat_beban, jalankan
from simulasi.ukuran import indeks_jain, nilai

from app.services.scheduler import Request

GPU, MEMORI = 2, 8192


@pytest.mark.parametrize("nama", ATURAN)
@pytest.mark.parametrize("benih", range(5))
def test_every_rule_runs_every_job_within_memory(nama, benih):
    beban = buat_beban(120, 6, 30, MEMORI, benih)
    riwayat = jalankan(beban, ATURAN[nama], GPU, MEMORI)
    assert [r.job for r in riwayat] == [k.job for k in beban]
    assert all(r.mulai >= r.datang and r.selesai == r.mulai + r.job.seconds for r in riwayat)
    for saat in {r.mulai for r in riwayat}:
        for gpu in range(GPU):
            terpakai = sum(r.job.memory_mb for r in riwayat if r.gpu == gpu and r.mulai <= saat < r.selesai)
            assert terpakai <= MEMORI


def test_small_example_by_hand():
    beban = [Kiriman(0, Request(1, 1, 8192, 100)), Kiriman(10, Request(2, 2, 8192, 50)),
             Kiriman(20, Request(3, 3, 1024, 5))]
    ketat = jalankan(beban, ATURAN["aplikasi"], 1, MEMORI)
    assert [r.mulai for r in ketat] == [0, 100, 150]
    singkat = jalankan(beban, ATURAN["tersingkat"], 1, MEMORI)
    assert [r.mulai for r in singkat] == [0, 105, 100]


def test_shortest_first_lowers_the_average_but_delays_big_jobs():
    hasil = bandingkan(job=150, orang=6, jeda=30, gpu=GPU, memori=MEMORI, ulang=8)
    assert hasil["tersingkat"].rata_tunggu < hasil["tanpa-jatah"].rata_tunggu
    assert hasil["tersingkat"].tunggu_job_besar > hasil["tersingkat"].rata_tunggu
    assert len(tabel(hasil).splitlines()) == len(ATURAN) + 1


def test_table_in_the_docs_is_current():
    dokumen = Path(__file__).resolve().parents[2] / "docs" / "PENJADWALAN.md"
    hasil = tabel(bandingkan(job=200, orang=8, jeda=45, gpu=2, memori=8192, ulang=20))
    assert hasil in dokumen.read_text(encoding="utf-8")


def test_workload_is_repeatable():
    assert buat_beban(50, 4, 10, MEMORI, 3) == buat_beban(50, 4, 10, MEMORI, 3)
    assert buat_beban(50, 4, 10, MEMORI, 3) != buat_beban(50, 4, 10, MEMORI, 4)


def test_fairness_index():
    assert indeks_jain([2, 2, 2]) == 1
    assert indeks_jain([1, 0, 0, 0]) == 0.25
    assert indeks_jain([0, 0]) == 1


def test_mistakes_are_reported():
    with pytest.raises(ValueError, match="tidak akan pernah muat"):
        jalankan([Kiriman(0, Request(1, 1, 9000, 1))], ATURAN["aplikasi"], 1, MEMORI)
    with pytest.raises(RuntimeError, match="tidak pernah menjalankan"):
        jalankan([Kiriman(0, Request(1, 1, 1024, 1))], lambda *_: [], 1, MEMORI)
    with pytest.raises(RuntimeError, match="penuh"):
        jalankan([Kiriman(0, Request(1, 1, 8192, 9)), Kiriman(1, Request(2, 1, 8192, 9))],
                 lambda antrean, *_: [(j.job_id, 0) for j in antrean], 1, MEMORI)
    with pytest.raises(ValueError, match="kosong"):
        nilai([], 1, MEMORI)
