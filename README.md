<div align="center">

<img src="docs/assets/readme-header.svg" width="100%" alt="UNISMUH ComputeHub — GPU Orchestration Platform" />

<br/>

<img src="docs/assets/teknik-merah.png" alt="Fakultas Teknik UNISMUH" width="88" />

<br/><br/>

<samp>Antrean GPU bersama dalam bentuk <b>paling sederhana</b>:
kirim job, lihat GPU terbagi, baca hasilnya.<br/>
Edisi terbuka untuk <b>belajar, mencoba, dan berkontribusi</b>.</samp>

<br/><br/>

![React](https://img.shields.io/badge/React-0d1117?style=for-the-badge&logo=react&logoColor=61DAFB)
![TypeScript](https://img.shields.io/badge/TypeScript-0d1117?style=for-the-badge&logo=typescript&logoColor=3178C6)
![Vite](https://img.shields.io/badge/Vite-0d1117?style=for-the-badge&logo=vite&logoColor=646CFF)
![FastAPI](https://img.shields.io/badge/FastAPI-0d1117?style=for-the-badge&logo=fastapi&logoColor=009688)
![Python](https://img.shields.io/badge/Python-0d1117?style=for-the-badge&logo=python&logoColor=3776AB)
![SQLite](https://img.shields.io/badge/SQLite-0d1117?style=for-the-badge&logo=sqlite&logoColor=74C0FC)
![Docker](https://img.shields.io/badge/Docker-0d1117?style=for-the-badge&logo=docker&logoColor=2496ED)

</div>

<br/>

## ✨ Tentang

Repositori ini adalah edisi terbuka dari **UNISMUH ComputeHub**, platform GPU yang dipakai di
Fakultas Teknik UNISMUH Makassar. Edisi ini ditulis terpisah dari awal agar konsep intinya mudah
dipelajari: bagaimana banyak orang berbagi beberapa GPU tanpa saling berebut.

> 🎓 Cocok untuk belajar FastAPI, React, dan penjadwalan pekerjaan. Tidak butuh GPU:
> GPU di sini **disimulasikan**.

### Bedanya dengan platform kampus

| | Edisi terbuka ini | Platform kampus |
|---|---|---|
| **Kode** | Terbuka, di repositori ini | Privat |
| **Pekerjaan** | Lima contoh bawaan | Kode dan notebook pengguna |
| **GPU** | Simulasi | NVIDIA sungguhan |
| **Masuk** | Akun sendiri, di komputer sendiri | Akun kampus |

## 🚀 Fitur Utama

<table>
<tr>
<td width="50%" valign="top">

### 🗓️ Antrean yang Adil
Yang datang lebih dulu dilayani lebih dulu. Job kecil tidak bisa terus menyalip job
besar yang sedang menunggu.

</td>
<td width="50%" valign="top">

### 🟩 Berbagi GPU
Beberapa job bisa memakai satu GPU selama memorinya cukup. GPU paling lega dipilih
lebih dulu.

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 📜 Log Langsung
Keluaran job muncul sambil berjalan, dan job bisa dibatalkan kapan saja.

</td>
<td width="50%" valign="top">

### ♻️ Tahan Mati Mendadak
Job yang terputus saat aplikasi berhenti otomatis kembali ke antrean.

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 👥 Akun & Kuota
Tiap orang hanya melihat job miliknya. Admin mengatur batas pemakaian, peran, dan
melihat catatan audit.

</td>
<td width="50%" valign="top">

### 🔬 Simulator Antrean
Bandingkan lima aturan antrean pada beban yang sama, lengkap dengan angka waktu
tunggu dan keadilannya.

</td>
</tr>
</table>

<img src="docs/assets/job.png" width="100%" alt="Halaman job: formulir, antrean, dan log" />

<table>
<tr>
<td width="50%"><img src="docs/assets/laporan.png" alt="Halaman laporan pemakaian GPU" /></td>
<td width="50%"><img src="docs/assets/admin.png" alt="Halaman admin: batas, pengguna, dan audit" /></td>
</tr>
</table>

## ⚡ Mulai Cepat

Cukup dengan Docker:

```bash
git clone https://github.com/muhammadrizalharis/COMPUTEHUB-UNISMUH.git
cd COMPUTEHUB-UNISMUH
./scripts/mulai.sh admin
```

Skrip itu membangun aplikasi, menunggu sampai siap, lalu meminta kata sandi untuk admin pertama.
Buka **http://localhost:8000**.

<details>
<summary>Ingin langsung berisi data contoh?</summary>

Jalankan skripnya tanpa nama admin, lalu isi datanya. Kata sandi semua akun demo ditampilkan di akhir.

```bash
./scripts/mulai.sh
docker compose exec -T computehub python - < contoh/isi_demo.py
```

</details>

<details>
<summary>Tanpa Docker (untuk mengembangkan)</summary>

Butuh Python 3.12 dan Node.js 22.

```bash
./scripts/kembangkan.sh
```

</details>

## 🧠 Arsitektur

```mermaid
flowchart LR
    U["👩‍💻 Pengguna"] --> FE["⚛️ React"]
    FE -->|"/api"| API["⚡ FastAPI"]
    API --> DB[("💾 SQLite")]
    W["🔁 Worker"] --> DB
    W --> S["🗓️ Penjadwal"]
    W --> T["📦 Pekerjaan bawaan"]

    style S fill:#14532d,stroke:#22c55e,color:#dcfce7
    style U fill:#0c4a6e,stroke:#38bdf8,color:#e0f2fe
```

## 📚 Dokumentasi

| Dokumen | Isi |
|---|---|
| [Panduan pengguna](docs/PANDUAN-PENGGUNA.md) | Mengirim job, kuota, dan tugas admin |
| [Arsitektur](docs/ARSITEKTUR.md) | Perjalanan sebuah job dan alasan rancangannya |
| [Penjadwalan](docs/PENJADWALAN.md) | Aturan antrean dan perbandingannya |
| [API](docs/API.md) | Semua jalur API |
| [Keamanan](docs/KEAMANAN.md) | Yang dilindungi dan yang belum |
| [Pengaturan](docs/PENGATURAN.md) | Semua variabel lingkungan |
| [Pengembangan](docs/PENGEMBANGAN.md) | Menjalankan, menguji, dan mengubah kode |

## 📁 Struktur Proyek

```text
backend/app/
  services/     penjadwal, pekerja, akun, dan laporan
  api/          jalur API
  core/         pengaturan, keamanan, dan basis data
  models/       tabel basis data
  tasks/        pekerjaan bawaan
backend/tests/  pengujian server
frontend/src/   tampilan React
simulasi/       pembanding aturan antrean
notebooks/      analisis aturan antrean
contoh/         klien API dan data contoh
e2e/            uji alur lewat peramban
scripts/        memasang, memeriksa, dan mencadangkan
docs/           penjelasan rancangan dan API
```

## 🧪 Pengujian

```bash
./scripts/periksa.sh    # semua pemeriksaan
./scripts/uji-alur.sh   # alur lengkap lewat peramban
```

## 🧩 Teknologi

| Lapisan | Teknologi |
|---|---|
| **Frontend** | React · TypeScript · Vite · Tailwind CSS |
| **Backend** | FastAPI · SQLAlchemy · Python |
| **Data** | SQLite |
| **Pemasangan** | Docker |

## 🤝 Berkontribusi

Laporan masalah dan perbaikan dipersilakan. Baca [`CONTRIBUTING.md`](CONTRIBUTING.md)
terlebih dahulu. Untuk celah keamanan, ikuti [`SECURITY.md`](SECURITY.md).

<br/>

## ⚖️ Hak Cipta & Lisensi

| | |
|---|---|
| 🔓 **Kode di repositori ini** | Lisensi [MIT](LICENSE), bebas dipakai dan diubah. |
| 🔒 **Platform kampus** | © 2026 Muhammad Rizal Haris & Fatahillah Furqan Ashshidiq Yusri. Bukan bagian dari repositori ini. |
| 🏛️ **Nama, banner & logo** | ComputeHub, UNISMUH Makassar, dan Fakultas Teknik tetap milik pemiliknya, tidak termasuk lisensi MIT. |

<br/>

<div align="center">

### ⟢ Engineered by

## Muhammad Rizal Haris & Fatahillah Furqan Ashshidiq Yusri

`{ AI Systems Architect · GPU Infrastructure · Full-Stack Engineer }`

<br/>

![Crafted with Intelligence](https://img.shields.io/badge/🧠-Crafted_with_Intelligence-8B5CF6?style=for-the-badge&labelColor=0d1117)
![Powered by GPU](https://img.shields.io/badge/⚡-Powered_by_GPU-76B900?style=for-the-badge&labelColor=0d1117)
![Makassar](https://img.shields.io/badge/📍-Makassar,_Indonesia-EF4444?style=for-the-badge&labelColor=0d1117)

<br/>

<samp>🏛️ Fakultas Teknik · 💻 Informatika · <b>UNISMUH Makassar</b></samp>

<sub>◆ © 2026 UNISMUH ComputeHub · Muhammad Rizal Haris & Fatahillah Furqan Ashshidiq Yusri · Semua hak dilindungi (UU 28/2014) · where human curiosity meets the GPU ◆</sub>

<img src="docs/assets/readme-footer.svg" width="100%" alt="" />

</div>
