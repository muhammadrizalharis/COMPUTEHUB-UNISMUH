# API

> Berkas ini dibuat otomatis oleh `scripts/tulis_api.py`. Jangan disunting langsung.

- Semua jalur selain bertanda 🔓 butuh cookie sesi dari `POST /api/auth/login`.
- Permintaan selain `GET` wajib menyertakan header `X-Requested-With: computehub`.
- Kesalahan dikirim sebagai `{"detail": "pesan"}`. Bentuk lengkapnya tersedia di `/api/openapi.json`.
- Contoh pemakaian dari Python ada di `contoh/klien.py`.

## Sistem

### `GET /api/health` 🔓

### `GET /api/overview`

## Akun

### `GET /api/auth/config` 🔓

### `POST /api/auth/register` 🔓

| Isian | Bentuk | Wajib |
|---|---|---|
| `username` | teks | ya |
| `name` | teks | ya |
| `password` | teks (128 huruf) | ya |

### `POST /api/auth/login` 🔓

| Isian | Bentuk | Wajib |
|---|---|---|
| `username` | teks | ya |
| `password` | teks (128 huruf) | ya |

### `POST /api/auth/logout`

### `GET /api/auth/me`

### `POST /api/auth/password`

| Isian | Bentuk | Wajib |
|---|---|---|
| `old` | teks (128 huruf) | ya |
| `new` | teks (128 huruf) | ya |

## Job

### `GET /api/tasks`

### `GET /api/jobs`

| Isian | Bentuk | Wajib |
|---|---|---|
| `status` | Status atau kosong | tidak |
| `before` | bilangan (≥ 1) atau kosong | tidak |
| `limit` | bilangan (≥ 1, ≤ 100) | tidak |

### `POST /api/jobs`

| Isian | Bentuk | Wajib |
|---|---|---|
| `task` | `primes`, `monte-carlo`, `regression`, `kmeans`, `life` | ya |
| `size` | bilangan (≥ 1.0, ≤ 10.0) | tidak |
| `memory_mb` | bilangan (≥ 512.0, ≤ 131072.0) | tidak |

### `GET /api/jobs/{job_id}`

| Isian | Bentuk | Wajib |
|---|---|---|
| `job_id` | bilangan | ya |

### `POST /api/jobs/{job_id}/cancel`

| Isian | Bentuk | Wajib |
|---|---|---|
| `job_id` | bilangan | ya |

## Laporan

### `GET /api/reports/usage`

| Isian | Bentuk | Wajib |
|---|---|---|
| `days` | bilangan (≥ 1, ≤ 90) | tidak |

### `GET /api/reports/usage.csv`

| Isian | Bentuk | Wajib |
|---|---|---|
| `days` | bilangan (≥ 1, ≤ 90) | tidak |

## Admin

### `GET /api/manage/users`

### `PUT /api/manage/users/{user_id}`

| Isian | Bentuk | Wajib |
|---|---|---|
| `user_id` | bilangan | ya |
| `role` | Role | ya |
| `active` | ya/tidak | ya |

### `GET /api/manage/policy`

### `PUT /api/manage/policy`

| Isian | Bentuk | Wajib |
|---|---|---|
| `max_waiting` | bilangan (≥ 1.0, ≤ 100.0) | ya |
| `max_running` | bilangan (≥ 1.0, ≤ 32.0) | ya |
| `daily_gpu_minutes` | bilangan (≥ 1.0, ≤ 1440.0) | ya |

### `GET /api/manage/audit`

| Isian | Bentuk | Wajib |
|---|---|---|
| `limit` | bilangan (≥ 1, ≤ 500) | tidak |
