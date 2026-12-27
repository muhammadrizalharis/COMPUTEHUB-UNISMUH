# Arsitektur

## Perjalanan sebuah job

1. Pengguna mengisi formulir. `schemas/job.py` memeriksa isiannya, lalu job disimpan dengan status `waiting`.
2. Dua kali per detik, `services/worker.py` membaca antrean dan menghitung sisa memori tiap GPU.
3. `services/scheduler.py` memutuskan job mana yang bisa mulai dan di GPU mana.
4. Job dijalankan di utas terpisah. Tiap baris keluarannya langsung disimpan sebagai log.
5. Status menjadi `done`, `failed`, atau `cancelled`, dan memori GPU kembali tersedia.

## Mengapa penjadwalnya fungsi murni

`place()` hanya menerima antrean, sisa memori, dan jumlah job yang berjalan per orang, lalu mengembalikan pasangan job dan GPU.
Fungsi ini tidak menyentuh basis data atau jam, sehingga setiap aturan bisa diuji dalam beberapa
baris. Lihat `backend/tests/test_scheduler.py`.

## Keputusan rancangan

| Keputusan | Alasan |
|---|---|
| Antrean terdepan menahan yang di belakangnya | Job besar tidak menunggu selamanya karena disalip job kecil. Akibatnya, GPU kadang menganggur sebentar. |
| Pekerjaan terbatas pada daftar bawaan | Menjalankan kode kiriman orang lain butuh isolasi khusus yang berada di luar cakupan edisi ini. |
| Pembatalan diperiksa setiap baris log | Sederhana dan aman, tetapi langkah yang panjang baru berhenti setelah barisnya selesai. |
| Satu proses, satu berkas SQLite | Cukup untuk belajar. Untuk banyak server dibutuhkan basis data dan antrean terpisah. |

## Menambah pekerjaan baru

Buat berkas baru di `backend/app/tasks/` yang berisi `TASK`, seperti `primes.py`, lalu daftarkan di
`backend/app/tasks/__init__.py`. Pilihannya otomatis muncul di formulir, dan pengujian otomatis ikut memeriksanya.
