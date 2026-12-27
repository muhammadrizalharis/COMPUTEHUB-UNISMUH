# Pengaturan

Semuanya opsional dan dibaca dari variabel lingkungan saat aplikasi mulai. Angka di luar batas membuat
aplikasi berhenti dengan pesan yang menyebut nama pengaturannya.

```bash
GPU_COUNT=4 ALLOW_REGISTRATION=false docker compose up --detach
```

## Aplikasi

| Nama | Bawaan | Boleh diisi | Arti |
|---|---|---|---|
| `GPU_COUNT` | `2` | 1–16 | Jumlah GPU simulasi |
| `GPU_MEMORY_MB` | `8192` | 1024–131072 | Memori tiap GPU |
| `STEP_SECONDS` | `1` | 0–60 | Jeda tiap langkah job, supaya antrean sempat terlihat |
| `SESSION_HOURS` | `12` | 1–168 | Lama sesi masuk berlaku |
| `ALLOW_REGISTRATION` | `true` | `true`, `false` | Orang boleh mendaftar sendiri |
| `COOKIE_SECURE` | `false` | `true`, `false` | Cookie hanya dikirim lewat HTTPS |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1` | Dipisah koma | Alamat yang boleh dipakai membuka aplikasi |
| `FORWARDED_ALLOW_IPS` | `127.0.0.1` | Alamat IP | Proksi yang dipercaya menyebut alamat pengunjung |
| `DATABASE_URL` | `sqlite:///computehub.db` | SQLite | Letak basis data; di Docker sudah diatur ke volume `data` |

## Docker

| Nama | Bawaan | Arti |
|---|---|---|
| `PORT` | `8000` | Port di komputer Anda |

## Yang diatur dari halaman Admin

Batas job menunggu, job berjalan, dan menit GPU per hari disimpan di basis data. Perubahannya langsung
berlaku tanpa menyalakan ulang aplikasi.
