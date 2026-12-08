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
- Deploy: Cloudflare Containers + D1 + R2, lihat `docs/specs/cloudflare.md` dan ADR 0009 (VPS di `deploy.md` hanya cadangan). Jangan deploy, membuat akun/resource hosting, atau mengubah DNS tanpa persetujuan pemilik.
- Worker (`cloudflare/`, `cloudflare.config.ts`): pakai CLI `cf`, bukan Wrangler (kecuali perintah yang belum didukung `cf`). Cek tipe: `npm run cek`.
- Database: semua kode lewat `app.db.db()`; tiap pernyataan langsung tersimpan (D1 tanpa transaksi). Perubahan skema = berkas baru `migrations/000N_*.sql`.
- Bahasa: rute halaman ber-awalan `/en/` atau `/id/` (`app/i18n.py`). Teks baru ditulis dalam bahasa Inggris lewat `_()` (template/Python) atau `tr()` (JS), lalu katalog diperbarui dan diterjemahkan sesuai `docs/terjemahan.md`; `tests/test_i18n.py` gagal bila ada teks tanpa terjemahan.
- Login email mati secara bawaan (`AKUN_EMAIL`, ADR 0010); progres anonim per browser.
- Pelajaran baru: konten ada per bahasa di `content/<modul>/<pelajaran>/<en|id>/`. Buat skrip di `scripts/` yang memanggil `jalankan(...)` dari `soal_umum.py` (isi per bahasa, opsi `--bahasa`) untuk menghasilkan `soal.xlsx` dan `kunci.yaml` sekaligus. Tulis `kartu.yaml` per bahasa (format di `docs/specs/format-kartu.md`, data harus sama dengan lembar Data bahasa itu), daftarkan di `content/kurikulum.yaml` (`judul` boleh peta per bahasa), dan tambahkan rumus acuan proyek ke `RUMUS_PROYEK[bahasa]` di `tests/test_kartu.py`. Urutan soal sama di semua bahasa dan jangan diubah setelah terbit, karena progres memakainya (ADR 0012). Fungsi yang belum ada di `app/static/mesin-rumus.js` harus ditambahkan dulu. Tambahkan folder pelajaran baru ke `UJI` di `scripts/buat_daftar_uji.py` lalu jalankan skrip itu (memperbarui `docs/uji-excel.md`); keluarkan dari `UJI` setelah pemilik mengujinya di Excel 365.

## Tampilan

- Ikuti [DESIGN.md](DESIGN.md) (sistem "Peta Jalur Komuter", ADR 0008). Token warna dan komponen ada di `app/static/gaya.css`; jangan pakai glyph unicode atau emoji sebagai ikon.

## Prinsip konten

- Bahasa Inggris adalah bahasa sumber, bahasa Indonesia terjemahannya (ADR 0011, `docs/specs/i18n.md`). Sampai migrasi i18n selesai, konten yang ada masih berbahasa Indonesia; pelajaran baru ditulis mengikuti spesifikasi itu.

- Ajarkan cara Excel 365 (dynamic arrays, XLOOKUP, LET/LAMBDA, Power Query). Cara lama hanya di modul "Migrasi ke 365".
- Kasus kerja mengikuti bahasa: global di versi Inggris, Indonesia di versi Indonesia. Cantumkan prasyarat versi/kanal untuk fungsi baru.
- Jangan memakai logo atau tampilan Microsoft; produk tidak boleh terkesan resmi.
