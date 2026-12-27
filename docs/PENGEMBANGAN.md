# Pengembangan

Butuh Python 3.12, Node.js 22, dan Docker (hanya untuk uji alur).

```bash
./scripts/kembangkan.sh   # API di port 8000, tampilan di http://localhost:5173
./scripts/periksa.sh      # pemeriksaan sebelum mengirim perubahan
./scripts/uji-alur.sh     # alur lengkap lewat peramban, di container sementara
```

Uji alur butuh Playwright:

```bash
pip install -r e2e/requirements.txt && playwright install chromium
```

## Letak perubahan

| Ingin mengubah | Mulai dari |
|---|---|
| Aturan antrean | `backend/app/services/scheduler.py`, lalu bandingkan dengan `simulasi/` |
| Pekerjaan bawaan | `backend/app/tasks/` |
| Isian atau batas API | `backend/app/schemas/` |
| Jalur API | `backend/app/api/` |
| Halaman | `frontend/src/pages/`, lalu daftarkan di `App.tsx` dan `Layout.tsx` |

## Kebiasaan di kode ini

- `api/` memeriksa hak dan membentuk jawaban. Aturan yang rumit ada di `services/`.
- Semua jalur API baru wajib masuk. Pengujian gagal bila ada jalur terbuka yang tidak terdaftar.
- Pesan kesalahan untuk pengguna ditulis dalam bahasa Indonesia.
- Setelah mengubah API, perbarui dokumentasinya: `PYTHONPATH=backend python scripts/tulis_api.py`.

## Mengubah tabel

Edisi ini belum memakai migrasi. Tabel baru dibuat otomatis, tetapi perubahan pada tabel yang sudah ada
tidak. Saat mengembangkan, hapus `backend/computehub.db` agar dibuat ulang. Bila datanya sudah dipakai
orang, tambahkan Alembic lebih dulu.

## Mencadangkan dan memulihkan

```bash
./scripts/cadangkan.sh                              # ke folder cadangan/
./scripts/pulihkan.sh cadangan/computehub-....db    # data sekarang dicadangkan dulu
```

Jangan meng-commit folder `cadangan/`. Isinya data pengguna.
