# CLAUDE.md — learn-excel

Platform belajar **Excel 365** berbahasa Indonesia, berbasis latihan yang dinilai otomatis. Mulai dari [docs/README.md](docs/README.md).

## Aturan dokumentasi

- Setiap perubahan yang di-commit memperbarui `CHANGELOG.md` di commit/PR yang sama.
- Keputusan yang sulit diubah dicatat sebagai ADR baru di `docs/adr/` (pakai `templat.md`, perbarui `docs/adr/README.md`). ADR yang diterima tidak diubah; buat ADR pengganti.
- Fitur menengah ke atas punya spesifikasi di `docs/specs/` sebelum dikerjakan.
- Status fitur dijaga di `docs/roadmap.md`.
- Bahasa dokumen: Indonesia.

## Menjalankan

- Web: `python -m uvicorn app.main:app --reload` (konfigurasi `.claude/launch.json` bernama `web`).
- Tes: `python -m pytest` (pasang dulu `requirements-dev.txt`; `requirements.txt` hanya dependensi jalan untuk image produksi).
- Deploy: lihat `docs/specs/deploy.md` dan ADR 0006. Jangan deploy, membuat akun hosting/SMTP, atau mengubah DNS tanpa persetujuan pemilik.
- Pelajaran baru: buat skrip di `scripts/` (pakai `soal_umum.py`) yang menghasilkan `soal.xlsx` dan `kunci.yaml` sekaligus, tulis `kartu.yaml` (format di `docs/specs/format-kartu.md`, data harus sama dengan lembar Data), daftarkan di `content/kurikulum.yaml`, dan tambahkan rumus acuan proyek ke `RUMUS_PROYEK` di `tests/test_kartu.py`. Fungsi yang belum ada di `app/static/mesin-rumus.js` harus ditambahkan dulu.

## Tampilan

- Ikuti [DESIGN.md](DESIGN.md) (sistem "Peta Jalur Komuter", ADR 0008). Token warna dan komponen ada di `app/static/gaya.css`; jangan pakai glyph unicode atau emoji sebagai ikon.

## Prinsip konten

- Ajarkan cara Excel 365 (dynamic arrays, XLOOKUP, LET/LAMBDA, Power Query). Cara lama hanya di modul "Migrasi ke 365".
- Pakai kasus kerja Indonesia. Cantumkan prasyarat versi/kanal untuk fungsi baru.
- Jangan memakai logo atau tampilan Microsoft; produk tidak boleh terkesan resmi.
