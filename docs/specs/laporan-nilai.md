# Spesifikasi: tombol "Laporkan nilai salah"

> Status: selesai — 2026-12-07. Induk: [web-mvp.md](web-mvp.md). Keputusan menyimpan file: [ADR 0007](../adr/0007-file-jawaban-disimpan-hanya-saat-dilaporkan.md).

## Tujuan

Penilai baru diuji dengan file dari Excel desktop 365. Excel for the web, versi Excel lain, dan cara menjawab yang tidak terduga bisa membuat jawaban benar ditolak. Tombol ini memberi pengguna jalan untuk memberi tahu kami, dan memberi tim file yang bisa diperiksa. Fitur ini melengkapi pemantauan per aplikasi di `/admin/metrik`.

## Desain

**Di halaman pelajaran**
- Tautan **"Nilainya terasa salah? Laporkan"** muncul di bawah hasil penilaian. Tautan ini juga muncul saat file ditolak.
- Mengklik tautan membuka formulir (`<details>`, jadi tetap jalan tanpa JavaScript). Isinya:
  - **Apa yang salah?** (teks, maks. 1.000 karakter);
  - **Lampirkan file jawabanmu** (opsional, .xlsx, maks. 5 MB). Pengguna memilih lagi file yang sama, karena file unggahan sebelumnya tidak disimpan. Di dekatnya ada penjelasan apa yang terjadi dengan file itu (lihat Privasi);
  - **Email** (opsional, hanya untuk yang belum masuk) bila ingin dikabari;
  - ringkasan hasil tadi (tersembunyi), misalnya `Soal1:lulus Soal2:isi_beda` atau `ditolak`.
- Minimal salah satu dari komentar atau file harus diisi.
- Setelah dikirim, halaman pelajaran tampil lagi dengan pesan "Terima kasih, laporanmu sudah kami terima."

**Rute**

| Rute | Isi |
| --- | --- |
| `POST /belajar/{modul}/{slug}/laporan` | Simpan laporan. Memakai CSRF; dibatasi 5 laporan per IP per jam |
| `GET /admin/laporan` | Daftar 100 laporan terbaru (hanya `ADMIN_EMAILS`) |
| `GET /admin/laporan/{id}/jawaban.xlsx` | Unduh file yang dilampirkan (hanya `ADMIN_EMAILS`) |

**Penyimpanan:** tabel `laporan` berisi `id`, `pengguna_id`, `email`, `pelajaran`, `komentar`, `ringkasan`, `hasil`, `aplikasi`, `file`, dan `waktu`.
- File hanya disimpan bila lolos `periksa_file()` penilai (ukuran, zip yang sah, tanpa makro, benar-benar xlsx).
- File yang dilampirkan **dinilai ulang di server**. Hasil itu yang disimpan di `hasil`, sedangkan `ringkasan` dari halaman hanya pelengkap karena datang dari browser.
- Disimpan sebagai BLOB di SQLite, sehingga ikut tercadang oleh `scripts/cadangkan_db.py`.

**Analitik:** peristiwa `laporan_nilai` dengan `pelajaran` dan `ada_file`.

## Privasi

- File hanya disimpan bila pengguna sendiri melampirkannya di formulir laporan.
- Sebelum disimpan, isian berikut dihapus dari file:
  - nama penyusun dan pengubah terakhir (`docProps/core.xml`);
  - folder tempat file disimpan (`x15ac:absPath`, berisi nama pengguna Windows).

  Isi sel tidak diubah, karena itulah yang perlu diperiksa.
- File dihapus otomatis 90 hari setelah laporan masuk. Teks laporannya tetap disimpan.
- Teks di formulir menjelaskan semua ini sebelum pengguna mengirim.

## Tes

`tests/test_web.py`:
- laporan dengan file tersimpan, metadata pribadi terhapus, dan hasilnya dinilai ulang;
- laporan tanpa komentar dan tanpa file ditolak;
- file bukan xlsx ditolak dan tidak disimpan;
- batas laju (laporan ke-6 dalam satu jam mendapat 429);
- `/admin/laporan` dan unduhannya hanya untuk admin;
- file yang lebih tua dari 90 hari dihapus;
- tautan laporan muncul di bawah hasil penilaian.

## Kriteria selesai

- [x] Pengguna bisa melaporkan dari halaman hasil, dengan atau tanpa file.
- [x] Admin bisa membaca laporan dan mengunduh filenya.
- [x] File dibersihkan dari metadata pribadi dan dihapus setelah 90 hari.

## Di luar cakupan

- Membalas pengguna dari aplikasi; email dikirim manual.
- Status laporan (baru/selesai).
- Notifikasi email ke admin saat ada laporan baru.
