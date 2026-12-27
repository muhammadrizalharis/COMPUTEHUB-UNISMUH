"""Uji alur lengkap lewat peramban, terhadap aplikasi yang sedang berjalan.

ALAMAT, ADMIN, dan SANDI diisi oleh scripts/uji-alur.sh.
"""
import os
import re

import pytest
from playwright.sync_api import Page, expect

ALAMAT = os.environ["ALAMAT"]
ADMIN, SANDI = os.environ["ADMIN"], os.environ["SANDI"]


@pytest.fixture(autouse=True)
def tanpa_kesalahan(page: Page):
    """Tidak boleh ada kesalahan JavaScript atau pelanggaran CSP di halaman mana pun."""
    kesalahan = []
    page.on("pageerror", lambda e: kesalahan.append(str(e)))
    page.on("console", lambda m: "Content Security Policy" in m.text and kesalahan.append(m.text))
    yield
    assert kesalahan == []


def masuk(page: Page, pengguna: str, sandi: str) -> None:
    page.goto(ALAMAT)
    page.get_by_label("Nama pengguna").fill(pengguna)
    page.get_by_label("Kata sandi").fill(sandi)
    page.get_by_role("button", name="Masuk", exact=True).click()


def daftar(page: Page, pengguna: str) -> None:
    page.goto(ALAMAT)
    page.get_by_role("button", name="Belum punya akun").click()
    page.get_by_label("Nama pengguna").fill(pengguna)
    page.get_by_label("Nama lengkap").fill("Pengguna Uji")
    page.get_by_label("Kata sandi").fill("kata-sandi-uji")
    page.get_by_role("button", name="Daftar", exact=True).click()
    expect(page.get_by_role("link", name="Dasbor")).to_be_visible()


def buka(page: Page, menu: str) -> None:
    page.get_by_role("navigation").get_by_role("link", name=menu, exact=True).click()


def test_kirim_job_sampai_selesai(page: Page):
    daftar(page, "uji-kirim")
    expect(page.get_by_role("link", name="Admin")).to_have_count(0)
    buka(page, "Job")
    page.get_by_label("Pekerjaan").select_option("monte-carlo")
    page.get_by_label("Ukuran").fill("3")
    page.get_by_role("button", name="Masukkan ke antrean").click()
    expect(page.locator("pre")).to_contain_text("langkah 3/3", timeout=20_000)
    expect(page.get_by_role("listitem").first).to_contain_text("Selesai", timeout=10_000)
    buka(page, "Laporan")
    expect(page.get_by_role("cell", name="Pengguna Uji")).to_be_visible()


def test_batalkan_job(page: Page):
    daftar(page, "uji-batal")
    buka(page, "Job")
    page.get_by_label("Pekerjaan").select_option("kmeans")
    page.get_by_label("Ukuran").fill("10")
    page.get_by_role("button", name="Masukkan ke antrean").click()
    page.get_by_role("button", name=re.compile("Batalkan job")).click()
    expect(page.get_by_role("listitem").first).to_contain_text("Dibatalkan")


def test_admin_mengatur_batas_dan_menonaktifkan_akun(page: Page):
    daftar(page, "uji-nonaktif")
    page.get_by_role("button", name="Keluar").click()
    masuk(page, ADMIN, SANDI)
    buka(page, "Admin")
    page.get_by_label("Job menunggu per orang").fill("7")
    page.get_by_role("button", name="Simpan batas").click()
    expect(page.get_by_role("status")).to_contain_text("langsung berlaku")

    baris = page.get_by_role("listitem").filter(has_text="uji-nonaktif · sejak")
    baris.get_by_role("button", name="Nonaktifkan").click()
    expect(baris.get_by_role("button", name="Aktifkan", exact=True)).to_be_visible()
    page.get_by_role("button", name="Keluar").click()
    masuk(page, "uji-nonaktif", "kata-sandi-uji")
    expect(page.get_by_role("alert")).to_contain_text("salah")


@pytest.mark.parametrize("lebar", [360, 768, 1280])
def test_tidak_ada_yang_keluar_layar(page: Page, lebar: int):
    page.set_viewport_size({"width": lebar, "height": 800})
    masuk(page, ADMIN, SANDI)
    for menu in ("Dasbor", "Job", "Laporan", "Admin", "Akun", "Bantuan"):
        buka(page, menu)
        page.wait_for_timeout(300)
        assert page.evaluate("document.documentElement.scrollWidth - innerWidth") <= 0, menu
