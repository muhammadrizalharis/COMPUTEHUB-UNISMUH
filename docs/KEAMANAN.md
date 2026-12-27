# Keamanan

Cara melaporkan celah ada di [`SECURITY.md`](../SECURITY.md). Halaman ini menjelaskan apa yang sudah
dilindungi, bagaimana caranya, dan apa yang belum.

## Yang dilindungi

Letak ditulis relatif terhadap `backend/app/`.

| Ancaman | Perlindungan | Letak |
|---|---|---|
| Menjalankan program berbahaya | Pengguna hanya memilih dari daftar pekerjaan bawaan. Tidak ada jalur untuk mengirim kode. | `tasks/` |
| Melihat job orang lain | Tiap pencarian disaring menurut pemilik. "Milik orang lain" dan "tidak ada" dijawab sama. | `api/jobs.py` |
| Mengangkat diri menjadi admin | Peran tidak bisa dikirim saat mendaftar. Hanya admin yang bisa mengubahnya, dan tercatat. | `api/admin.py` |
| Kebocoran basis data | Kata sandi disimpan sebagai hash scrypt bergaram, token sesi sebagai sidik SHA-256. | `core/security.py` |
| Menebak kata sandi | Dibatasi 5 kali gagal per akun dan 50 kali per alamat dalam 15 menit. | `api/auth.py` |
| Mencari nama akun yang ada | Jawabannya sama untuk akun yang ada dan yang tidak ada, dan hash tetap dihitung supaya lamanya mirip. | `services/accounts.py` |
| Permintaan dari situs lain (CSRF) | Cookie `SameSite=Strict`, ditambah header wajib yang tidak bisa dipasang situs lain. | `core/middleware.py` |
| Skrip yang disisipkan (XSS) | React menampilkan teks apa adanya, CSP hanya mengizinkan skrip milik aplikasi, dan cookie tidak terbaca skrip. | `core/middleware.py` |
| Domain palsu ke komputer lokal (DNS rebinding) | Hanya nama di `ALLOWED_HOSTS` yang dilayani. | `core/middleware.py` |
| Rumus berbahaya di Excel | Sel CSV yang diawali tanda rumus dinetralkan. | `services/usage.py` |
| Menghabiskan server | Batas ukuran permintaan, jumlah antrean, kuota harian, memori, dan jumlah proses. | `core/middleware.py`, `compose.yaml` |

Container berjalan sebagai pengguna biasa, tanpa hak istimewa, dan berkas aplikasinya hanya bisa dibaca.
Pengujiannya ada di `backend/tests/`, terutama `test_auth.py`, `test_admin.py`, dan `test_middleware.py`.

## Yang belum dilindungi

- **Tidak ada verifikasi email atau dua langkah.** Tutup pendaftaran dengan `ALLOW_REGISTRATION=false`
  bila tidak ingin orang mendaftar sendiri.
- **Saat mendaftar, nama yang sudah dipakai akan ditolak,** jadi keberadaan sebuah nama bisa dicoba
  dari sana. Pendaftaran dibatasi 10 kali per jam per alamat.
- **Orang lain bisa mengunci akun Anda selama 15 menit** dengan sengaja salah sandi lima kali. Sesi
  yang sudah terbuka tidak terpengaruh.
- **Hitungan percobaan disimpan di memori,** jadi kembali nol saat aplikasi dinyalakan ulang.
- **Basis data tidak dienkripsi.** Siapa pun yang bisa membaca berkasnya bisa membaca isinya, kecuali
  kata sandi dan token.
- **Catatan audit bisa diubah** oleh orang yang punya akses langsung ke berkas basis data.

## Bila ingin dibuka ke jaringan

Bawaannya hanya bisa dibuka dari komputer yang menjalankannya. Sebelum mengubah itu:

1. Pasang proksi HTTPS di depan aplikasi, misalnya Caddy atau Nginx. Jangan membuka port aplikasi
   langsung ke jaringan.
2. Isi `COOKIE_SECURE=true` dan `ALLOWED_HOSTS` dengan domain Anda.
3. Isi `FORWARDED_ALLOW_IPS` dengan alamat proksi seperti yang terlihat oleh aplikasi. Tanpa ini, semua
   orang terhitung dari satu alamat. Jangan diisi `*`, karena alamat pengirim jadi bisa dipalsukan.
4. Pertimbangkan `ALLOW_REGISTRATION=false`.
5. Jadwalkan `scripts/cadangkan.sh`, lalu coba pulihkan sekali.
