# Panduan pengguna

## Membuat akun

Buka aplikasi, tekan **Belum punya akun? Daftar**, lalu isi nama dan kata sandi minimal 10 huruf. Bila
tombol itu tidak ada, pendaftaran sedang ditutup. Hubungi admin.

## Mengirim job

1. Buka menu **Job**.
2. Pilih pekerjaan, ukuran, dan memori GPU. Pilih memori terkecil yang cukup, karena permintaan besar
   menunggu lebih lama.
3. Tekan **Masukkan ke antrean**. Log muncul di bawah dan bertambah selama job berjalan.

<img src="assets/job.png" width="100%" alt="Halaman job" />

| Status | Arti |
|---|---|
| Menunggu | Belum ada tempat, atau jatah berjalan Anda sudah penuh. Perkiraan mulainya tertulis di bawah nama job. |
| Berjalan | Sedang memakai GPU. |
| Selesai | Hasilnya ada di log. |
| Gagal | Ada kesalahan. Coba lagi atau hubungi admin. |
| Dibatalkan | Dihentikan oleh Anda atau admin. |

## Batas pemakaian

**Dasbor** menampilkan jatah Anda hari ini. Jatah kembali penuh pukul 00.00 UTC (08.00 WITA). Waktu
menunggu tidak dihitung, hanya waktu berjalan.

## Laporan

Menu **Laporan** menampilkan pemakaian Anda 7, 14, atau 30 hari terakhir. Admin melihat semua orang dan
bisa mengunduhnya sebagai CSV.

## Untuk admin

Menu **Admin** berisi tiga hal:

- **Batas pemakaian** untuk semua orang, langsung berlaku setelah disimpan.
- **Pengguna:** mengubah peran atau menonaktifkan akun. Akun yang dinonaktifkan langsung keluar dari
  semua perangkat, tetapi job yang sudah masuk antrean tetap berjalan sampai dibatalkan.
- **Catatan audit:** siapa melakukan apa, termasuk percobaan masuk yang gagal.

Admin dibuat lewat terminal:

```bash
docker compose exec computehub python -m app.cli buat-admin NAMA_PENGGUNA "Nama Lengkap"
```

## Bila ada masalah

| Pesan atau masalah | Yang bisa dilakukan |
|---|---|
| "Terlalu banyak percobaan" | Tunggu 15 menit, lalu coba lagi. |
| "Antrean Anda penuh" | Tunggu job sebelumnya mulai, atau batalkan salah satunya. |
| "Jatah GPU hari ini habis" | Tunggu besok, atau minta admin menaikkan batas. |
| "Invalid host header" | Buka lewat alamat yang terdaftar di `ALLOWED_HOSTS`. |
| Lupa kata sandi | Edisi ini belum punya pemulihan kata sandi. |
