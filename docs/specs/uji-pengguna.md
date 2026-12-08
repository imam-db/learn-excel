# Spesifikasi: persiapan uji pengguna (umpan balik dan laporan pelajaran)

> Status: selesai — 2026-12-09. Keputusan data: [ADR 0014](../adr/0014-umpan-balik-sebagai-peristiwa.md).

## Tujuan

Sebelum uji bersama ≥ 20 pengguna (roadmap tahap 1), tim perlu bisa menjawab per pelajaran:

1. Seberapa jelas pelajaran ini menurut pengguna, dan apa yang membingungkan?
2. Di kartu mana pengguna berhenti?
3. Soal proyek mana yang paling sering gagal?

## Umpan balik di halaman pelajaran

- Bagian **"How clear was this lesson?"** (`#umpan-balik`) di akhir halaman pelajaran, setelah bagian proyek, selalu tampil (tidak menunggu kartu selesai). Kartu "All cards done" diberi tautan ke bagian itu.
- Isi: skala 1–5 (wajib; ujung skala diberi label "Confusing" dan "Very clear"), komentar opsional "What was confusing or missing?" (≤ 500 karakter), catatan singkat bahwa komentar dibaca tim dan jangan berisi data pribadi, tombol kirim.
- Formulir HTML biasa (berfungsi tanpa JavaScript), `POST /learn/{modul}/{slug}/feedback` dengan token CSRF, sama seperti laporan nilai. Setelah terkirim, halaman menampilkan ucapan terima kasih di tempat formulir. `GET` ke alamat itu dialihkan ke halaman pelajaran.
- Validasi: nilai harus bilangan bulat 1–5; selain itu formulir tampil lagi dengan pesan galat dan komentar yang sudah diketik tetap ada.
- Batas: 10 kiriman per IP per jam (`batasi`). Pengirim tanpa sesi dibuatkan pengguna anonim (`pastikan_pengguna`), sama seperti progres; bila pembuatan dibatasi, umpan balik tetap disimpan tanpa pengguna.
- Disimpan: `catat(c, "umpan_balik", uid, pelajaran=<id>, nilai=<1-5>, komentar=<teks>)`; `komentar` tidak ditulis bila kosong.

## Laporan di `/admin/metrik`

Halaman admin (bahasa Indonesia, tidak diterjemahkan). Tabel baru **"Per pelajaran"**, satu baris per pelajaran yang tersedia:

| Kolom | Sumber |
| --- | --- |
| Mulai kartu | `kartu_progres` dengan `sampai ≥ 1` |
| Selesai kartu | `sampai = jumlah kartu` |
| Paling sering berhenti | dari yang belum selesai, tiga nilai `sampai` terbanyak: "setelah kartu N (k orang)" |
| Mengunggah | pengguna berbeda di `percobaan` |
| Lulus semua | pengguna berbeda di `percobaan` dengan `lulus_semua = 1` |
| Soal paling sering gagal | dari `percobaan.detail` (500 percobaan terakhir per pelajaran): soal dengan persentase gagal tertinggi, mis. "Soal3 · 60% dari 10" |
| Kejelasan | rata-rata nilai `umpan_balik` (kiriman terakhir per pengguna) dan jumlahnya |

Di bawahnya **"Komentar terbaru"**: 50 umpan balik terakhir yang berkomentar (waktu, pelajaran, nilai, komentar).

Pelajaran diidentifikasi dengan ID progres (`<id modul>/<id pelajaran>`, ADR 0012/0013), ditampilkan dengan judul bahasa Indonesia. Perhitungan memakai Python atas baris mentah, karena `peristiwa.data` dan `percobaan.detail` berupa JSON dan D1 tidak dipakai untuk agregasi berat.

## Tes

- Kirim umpan balik: tersimpan sebagai peristiwa dengan nilai dan komentar; komentar dipotong 500 karakter; nilai di luar 1–5 atau kosong ditolak (400) tanpa tersimpan; tanpa CSRF ditolak (403); GET dialihkan.
- Halaman pelajaran menampilkan formulir; setelah kirim, ucapan terima kasih.
- `/admin/metrik`: dengan data progres, percobaan, dan umpan balik buatan, tabel per pelajaran menampilkan angka yang benar (berhenti, soal gagal, rata-rata kejelasan memakai kiriman terakhir) dan komentar tampil.
- Teks baru diterjemahkan (`tests/test_i18n.py`).

## Kriteria selesai

- [x] Formulir umpan balik tampil dan bisa dikirim di `/en/` dan `/id/`, dengan dan tanpa JavaScript.
- [x] `/admin/metrik` menampilkan tabel per pelajaran dan komentar terbaru.
- [x] Semua tes lulus; formulir dicek di browser (tabel admin dicek lewat tes).
