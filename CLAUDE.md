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
- Tes: `python -m pytest`.
- Soal baru: buat skrip di `scripts/` yang menghasilkan `soal.xlsx` dan `kunci.yaml` sekaligus, lalu tambahkan `pelajaran.md` dan daftarkan di `content/kurikulum.yaml`.

## Prinsip konten

- Ajarkan cara Excel 365 (dynamic arrays, XLOOKUP, LET/LAMBDA, Power Query). Cara lama hanya di modul "Migrasi ke 365".
- Pakai kasus kerja Indonesia. Cantumkan prasyarat versi/kanal untuk fungsi baru.
- Jangan memakai logo atau tampilan Microsoft; produk tidak boleh terkesan resmi.
