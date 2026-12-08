# Spesifikasi: Web MVP

> Status: selesai (belum deploy; persiapan deploy di [deploy.md](deploy.md)) — 2026-12-05. Induk: [mvp.md](mvp.md). Keputusan stack: [ADR 0004](../adr/0004-web-fastapi-jinja-sqlite.md).

## Tujuan

Membungkus pelajaran, file soal, dan penilai menjadi situs yang bisa dipakai calon pengguna: membaca pelajaran, mengunduh soal, mengunggah jawaban, melihat nilai, dan menyimpan progres.

## Halaman dan rute

> Sejak i18n fase 1 (2026-12-08), semua rute halaman berbahasa Inggris dan ber-awalan bahasa, misalnya `/id/learn/{modul}/{pelajaran}`. URL di tabel ini adalah bentuk lama yang kini dialihkan 301. Lihat [i18n.md](i18n.md).

| Rute | Isi |
| --- | --- |
| `GET /` | Beranda: nilai jual, gambaran kurikulum, ajakan mulai |
| `GET /belajar` | Kurikulum dari `content/kurikulum.yaml`, dengan status per pelajaran (tersedia/segera, progres) |
| `GET /belajar/{modul}/{pelajaran}` | Materi (Markdown + lembar mini interaktif), unduh soal, unggah jawaban |
| `GET /belajar/{modul}/{pelajaran}/soal.xlsx` | Unduh file soal. `kunci.yaml` **tidak pernah** disajikan |
| `POST /belajar/{modul}/{pelajaran}/nilai` | Unggah dan nilai jawaban; hasil tampil di halaman pelajaran |
| `GET/POST /masuk`, `GET /masuk/verifikasi`, `POST /keluar` | Login magic link (hanya bila `AKUN_EMAIL=1`, lihat [progres-anonim.md](progres-anonim.md)) |
| `GET /progres` | Progres pengguna per pelajaran (anonim per browser sejak ADR 0010) |
| `GET /referensi`, `GET /referensi/{fungsi}` | Referensi fungsi Excel 365 (publik, untuk SEO) |
| `GET/POST /pro` | Penjelasan paket Pro + daftar tunggu |
| `GET /admin/metrik` | Jumlah peristiwa analitik dan unggahan per aplikasi pembuat file (hanya email di `ADMIN_EMAILS`) |
| `POST /belajar/{modul}/{slug}/laporan`, `GET /admin/laporan`, `GET /admin/laporan/{id}/jawaban.xlsx` | Laporan nilai salah; lihat [laporan-nilai.md](laporan-nilai.md) |
| `GET /sitemap.xml`, `GET /robots.txt` | SEO |

## Desain

- **Konten:** `content/kurikulum.yaml` mendaftar modul dan pelajaran. Pelajaran dianggap tersedia bila foldernya berisi `kartu.yaml`, `soal.xlsx`, dan `kunci.yaml`. (Semula `pelajaran.md`; diganti format kartu, lihat [format-kartu.md](format-kartu.md) dan ADR 0005.) Referensi fungsi ada di `content/referensi/fungsi.yaml`. (Sejak i18n fase 2 berkas ini ada per bahasa: `<folder pelajaran>/<bahasa>/` dan `content/referensi/<bahasa>/fungsi.yaml`; lihat [i18n.md](i18n.md).)
- **Akun:** email → token bertanda tangan (itsdangerous) berlaku 15 menit dan hanya sekali pakai (`token_terpakai`) → cookie sesi bertanda tangan, httponly, SameSite=Lax, berlaku 30 hari. Parameter `next` hanya menerima path lokal.
- **Keamanan formulir:** token CSRF double-submit (cookie `csrf` + field tersembunyi) di semua POST.
- **Penilaian:** unggahan dibaca dalam memori (maks. 5 MB + 1 byte), dinilai oleh `grader`, lalu tidak disimpan. Sejak ADR 0010, unggahan yang berhasil dinilai dari pengunjung tanpa sesi membuat pengguna anonim, sehingga progresnya tersimpan di browser itu.
- **Data (SQLite):** `pengguna`, `token_terpakai`, `percobaan`, `soal_lulus`, `daftar_tunggu`, `peristiwa`, `laporan`.
- **Analitik (`peristiwa`):** `daftar`, `latihan_dikirim`, `latihan_lulus`, `modul_selesai`, `klik_pro`, `daftar_tunggu`, `laporan_nilai`. `latihan_dikirim` menyimpan `pelajaran`, `skor`, `lulus_semua`, dan `aplikasi` (aplikasi pembuat file, mis. `Microsoft Excel 16.0300`). Isian lain dari `docProps/app.xml` seperti Company dan Manager tidak dibaca karena bisa berisi data pribadi.
- **Konfigurasi (env):** `APP_SECRET` (tanpa ini berarti mode pengembangan), `APP_BASE_URL`, `APP_DB`, `SMTP_HOST`/`SMTP_PORT`/`SMTP_USER`/`SMTP_PASSWORD`/`SMTP_FROM`, `ADMIN_EMAILS`.
- **Merek:** footer menyatakan situs tidak berafiliasi dengan Microsoft; tidak memakai logo atau tampilan Microsoft.

## Tes

`tests/test_web.py` (FastAPI TestClient):
- Halaman publik tampil; pelajaran yang belum tersedia mengembalikan 404; `kunci.yaml` tidak bisa diunduh.
- Unggah tanpa CSRF ditolak; unggah jawaban benar mendapat 4/4.
- Alur login: tautan dev, cookie sesi, token tidak bisa dipakai dua kali, `next` eksternal diabaikan.
- Setelah login, hasil unggahan tersimpan dan muncul di `/progres`.
- Daftar tunggu menyimpan email; referensi dan sitemap lengkap; admin tertutup untuk non-admin.

## Kriteria selesai

- [x] Semua rute di atas berjalan dan lolos tes (`tests/test_web.py`).
- [x] Pelajaran FILTER bisa dikerjakan ujung ke ujung di browser: baca, unduh, unggah, lihat nilai, progres tersimpan.
- [x] Referensi ±30 fungsi terbit (37 fungsi di `content/referensi/fungsi.yaml`).
- [x] Cara menjalankan tercatat di README.

## Di luar cakupan

Pembayaran, login Google, kirim email sungguhan saat dev, latihan cepat di browser per pelajaran (prototipe tetap terpisah), dan deploy produksi.
