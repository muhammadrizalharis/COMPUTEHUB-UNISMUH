# Penjadwalan

Satu pertanyaan yang dijawab penjadwal: *dari semua job yang menunggu, mana yang mulai sekarang dan
di GPU mana?* Jawabannya ada di fungsi `place()` di `backend/app/services/scheduler.py`.

## Aturan yang dipakai

1. **Urut kedatangan.** Antrean dibaca dari yang paling lama menunggu.
2. **Jatah per orang.** Orang yang job berjalannya sudah mencapai batas dilewati, tanpa menahan
   orang di belakangnya.
3. **Tidak ada yang menyalip.** Bila job terdepan belum muat, yang di belakangnya ikut menunggu.
4. **GPU paling lega dulu,** supaya beban merata.

Contoh dengan dua GPU 8 GB yang masing-masing tersisa 4 GB:

| Antrean | Minta | Hasil |
|---|---|---|
| #1 Ani | 8 GB | Menunggu, belum ada GPU yang muat |
| #2 Budi | 1 GB | Ikut menunggu, walau sebenarnya muat |

Aturan ketiga terlihat boros, dan memang begitu. Tanpa aturan itu, job kecil yang terus berdatangan
bisa membuat #1 menunggu sangat lama.

## Perkiraan waktu mulai

`estimate_starts()` memutar maju antrean di memori: job berjalan dianggap selesai sesuai perkiraan,
lalu `place()` dipanggil lagi. Karena memakai fungsi yang sama, perkiraannya sejalan dengan keputusan
yang sebenarnya, selama lama kerja tiap job sesuai perkiraan.

## Apakah ini aturan terbaik?

Tidak, bila yang dikejar hanya kecepatan. Folder `simulasi/` membandingkannya dengan empat aturan lain
pada 20 beban acak yang sama:

```text
aturan       rata tunggu  terlama   job besar  GPU terpakai  keadilan
aplikasi     2455 dtk     5694 dtk  2566 dtk   81%           0.90
tanpa-jatah  2010 dtk     4546 dtk  2014 dtk   88%           0.92
isi-celah    799 dtk      4010 dtk  2150 dtk   92%           0.88
tersingkat   428 dtk      9085 dtk  2383 dtk   88%           0.93
bergiliran   739 dtk      4809 dtk  2248 dtk   92%           0.85
```

| Kolom | Arti |
|---|---|
| rata tunggu | Waktu tunggu rata-rata |
| terlama | Waktu tunggu job yang paling sial, dirata-ratakan dari semua beban |
| job besar | Tunggu rata-rata job yang meminta satu GPU penuh |
| GPU terpakai | Bagian memori GPU yang benar-benar dipakai |
| keadilan | Indeks Jain atas perlambatan tiap orang; 1 berarti semua diperlakukan sama |

Yang bisa dibaca dari tabel itu:

- Aturan `aplikasi` paling lambat pada beban ini, karena aturan nomor 3 membuat GPU sering menunggu.
  Job besar pun tidak lebih cepat mulai. Yang dijamin aturan ini adalah urutan, bukan kecepatan.
- `tersingkat` paling cepat rata-ratanya, tetapi job yang paling sial menunggu paling lama.
- `isi-celah` dan `bergiliran` memakai GPU paling penuh.

Edisi ini tetap memakai urutan kedatangan karena paling mudah dijelaskan kepada pengguna dan hasilnya
mudah ditebak. Bila antrean Anda padat, `isi-celah` atau `bergiliran` lebih cocok.

> Angka di atas berasal dari beban buatan: sebagian besar job kecil, sekitar 15% meminta satu GPU
> penuh, dan satu orang mengirim jauh lebih banyak daripada yang lain. Beban di tempat Anda bisa
> memberi urutan yang berbeda.

## Mencoba sendiri

```bash
PYTHONPATH=backend python -m simulasi                       # tabel di atas
PYTHONPATH=backend python -m simulasi --gpu 4 --jeda 20     # beban lain
```

Untuk menambah aturan, tulis fungsinya di `simulasi/aturan.py` lalu daftarkan di `ATURAN`. Pengujian
otomatis memastikan aturan itu tidak pernah melebihi memori GPU dan tidak meninggalkan job.
