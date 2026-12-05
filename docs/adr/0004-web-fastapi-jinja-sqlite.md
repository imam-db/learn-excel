# 0004. Web MVP memakai FastAPI + Jinja2 + SQLite dalam satu layanan Python

- Status: Diterima
- Tanggal: 2026-12-05

## Konteks

Spesifikasi MVP awalnya mengusulkan Next.js untuk web, ditambah layanan penilai terpisah dan Postgres. Setelah ADR 0003, penilai sudah ditulis dengan Python. Tujuan MVP adalah validasi secepat dan semurah mungkin, dengan halaman konten yang ramah SEO.

## Keputusan

- Web MVP adalah **satu aplikasi Python**: **FastAPI** untuk rute, **Jinja2** untuk halaman yang dirender di server, dan modul `grader/` dipanggil langsung tanpa layanan terpisah.
- Data disimpan di **SQLite** (satu file) lewat `sqlite3` bawaan Python dengan SQL sederhana, tanpa ORM.
- Konten (pelajaran Markdown, kurikulum, referensi fungsi) berupa file di repo, sesuai spesifikasi MVP.
- Login memakai **magic link** lewat email. Di mode pengembangan, tautan langsung ditampilkan di halaman, tidak dikirim lewat email.
- Interaktivitas memakai JavaScript biasa (lembar mini dari prototipe), tanpa framework frontend.

## Pilihan lain yang ditimbang

- **Next.js + layanan penilai Python + Postgres**: frontend lebih kaya, tetapi ada dua bahasa, dua deploy, dan biaya lebih besar untuk tahap validasi.
- **Django**: lengkap (admin, auth), tetapi lebih berat dari kebutuhan MVP.
- **Login Google**: lebih praktis bagi sebagian pengguna, tetapi butuh pendaftaran OAuth. Ditunda.

## Akibat

- Satu proses yang mudah dijalankan dan di-deploy (satu container atau VPS kecil).
- Halaman dirender di server, sehingga referensi fungsi langsung terindeks mesin pencari.
- SQLite cukup untuk ratusan hingga ribuan pengguna. Bila perlu skala lebih besar, pindah ke Postgres (SQL-nya sederhana) lewat ADR baru.
- Produksi wajib mengisi `APP_SECRET`, `APP_BASE_URL`, dan konfigurasi SMTP. Tanpa `APP_SECRET`, aplikasi berjalan dalam mode pengembangan.
