# Roadmap

Rencana bertahap. Detail produk: [rencana-produk.md](rencana-produk.md).

## Tahap 1 — MVP (validasi)
Spesifikasi: [specs/mvp.md](specs/mvp.md)
- 12 pelajaran (Fondasi 365, Dynamic arrays, Migrasi ke 365)
- Latihan unggah `.xlsx` + penilai otomatis
- Referensi ±30 fungsi 365 (SEO)
- Akun, progres, landing, daftar tunggu Pro

## Tahap 2 — Produk berbayar
- Office Add-in: latihan langsung di dalam Excel 365
- Jalur per peran (Admin, Keuangan, Analis, HR)
- Modul Ringkas data (`GROUPBY`/`PIVOTBY`, PivotTable) dan Rumus lanjut (`LET`, `LAMBDA`, `REGEX*`)
- Pembayaran, paket Pro, sertifikat dengan proyek akhir

## Tahap 3 — Perluasan
- Power Query, Office Scripts, Python in Excel, Copilot di Excel
- Paket Tim/B2B dengan dasbor progres
- Gamifikasi ringan (streak, pengingat)

## Status fitur

| Fitur | Tahap | Spesifikasi | Status |
| --- | --- | --- | --- |
| Rencana produk & riset awal pesaing | — | [rencana-produk.md](rencana-produk.md) | Draf selesai |
| Prototipe halaman pelajaran (FILTER) | 1 | [../prototype/pelajaran-filter.html](../prototype/pelajaran-filter.html) | Selesai, siap diuji ke calon pengguna |
| Soal .xlsx + kunci pelajaran FILTER | 1 | [specs/mvp.md](specs/mvp.md) | Selesai |
| Penilai otomatis (`grader/`) | 1 | [specs/mvp.md](specs/mvp.md) | Selesai, diuji dengan file Excel desktop 365 asli (48 soal benar + 9 kasus salah); Excel for the web belum diuji, dipantau lewat aplikasi pembuat file di `/admin/metrik` |
| Web MVP (akun, unggah, progres, analitik) | 1 | [specs/web-mvp.md](specs/web-mvp.md) | Selesai, belum deploy |
| Format pelajaran kartu interaktif beranimasi | 1 | [specs/format-kartu.md](specs/format-kartu.md) | Selesai (FILTER dikonversi) |
| Pelajaran SORT & SORTBY | 1 | [specs/format-kartu.md](specs/format-kartu.md) | Selesai |
| Pelajaran UNIQUE | 1 | [specs/format-kartu.md](specs/format-kartu.md) | Selesai |
| Pelajaran SEQUENCE | 1 | [specs/format-kartu.md](specs/format-kartu.md) | Selesai |
| Pelajaran Spill & operator # | 1 | [specs/format-kartu.md](specs/format-kartu.md) | Selesai (modul Dynamic arrays lengkap) |
| Pelajaran XLOOKUP | 1 | [specs/format-kartu.md](specs/format-kartu.md) | Selesai |
| Pelajaran Table & structured references | 1 | [specs/format-kartu.md](specs/format-kartu.md) | Selesai |
| Pelajaran IFS & SWITCH | 1 | [specs/format-kartu.md](specs/format-kartu.md) | Selesai |
| Pelajaran TEXTJOIN & CONCAT | 1 | [specs/format-kartu.md](specs/format-kartu.md) | Selesai |
| Pelajaran VLOOKUP → XLOOKUP | 1 | [specs/format-kartu.md](specs/format-kartu.md) | Selesai |
| Pelajaran Rumus CSE → dynamic array | 1 | [specs/format-kartu.md](specs/format-kartu.md) | Selesai |
| Pelajaran SUMIFS + UNIQUE vs PivotTable | 1 | [specs/format-kartu.md](specs/format-kartu.md) | Selesai (semua 12 pelajaran MVP tersedia) |
| Tombol "Laporkan nilai salah" + halaman admin laporan | 1 | [specs/laporan-nilai.md](specs/laporan-nilai.md) | Selesai |
| Persiapan deploy (Docker, Caddy, pengaman produksi, cadangan) | 1 | [specs/deploy.md](specs/deploy.md) | Selesai; image belum dibangun dengan Docker sungguhan |
| Produksi di Cloudflare (Containers + D1 + R2) | 1 | [specs/cloudflare.md](specs/cloudflare.md) | Kode selesai; domain learnexcel.vvizh.com; Hidup di https://learnexcel.vvizh.com (2026-12-08) |
| Progres anonim per browser (akun email ditunda) | 1 | [specs/progres-anonim.md](specs/progres-anonim.md) | Selesai |
| Pindah perangkat dengan kode sekali pakai | 1 | [specs/pindah-perangkat.md](specs/pindah-perangkat.md), [ADR 0016](adr/0016-pindah-perangkat-dengan-kode-sekali-pakai.md) | Selesai |
| Deploy + uji dengan ≥ 20 pengguna | 1 | [specs/cloudflare.md](specs/cloudflare.md), [specs/uji-pengguna.md](specs/uji-pengguna.md) | Sudah deploy; umpan balik pelajaran dan laporan per pelajaran di `/admin/metrik` siap; [rencana uji](rencana-uji-pengguna.md) disetujui (2026-12-12); uji belum mulai, menunggu undangan dari pemilik |
| Sistem desain "Peta Jalur Komuter" (tampilan baru semua halaman) | 1 | [../DESIGN.md](../DESIGN.md) | Selesai |
| Referensi fungsi 365 | 1 | [specs/web-mvp.md](specs/web-mvp.md) | Selesai (95 fungsi: semua fungsi yang dipakai pelajaran) |
| Pelajaran LET & LAMBDA (modul Rumus lanjutan) | 1 | [specs/pelajaran-let-lambda.md](specs/pelajaran-let-lambda.md) | Selesai (en dan id); proyek belum diuji dengan file Excel 365 asli, lihat [uji-excel.md](uji-excel.md) |
| Pelajaran TEXTSPLIT, TEXTBEFORE & TEXTAFTER (Fondasi 365, pelajaran 5) | 1 | [specs/pelajaran-textsplit.md](specs/pelajaran-textsplit.md) | Selesai (en dan id); proyek belum diuji dengan file Excel 365 asli, lihat [uji-excel.md](uji-excel.md) |
| Pelajaran VSTACK, HSTACK & CHOOSECOLS (Dynamic arrays, pelajaran 6) | 1 | [specs/pelajaran-vstack.md](specs/pelajaran-vstack.md) | Selesai (en dan id); proyek belum diuji dengan file Excel 365 asli, lihat [uji-excel.md](uji-excel.md) |
| Pelajaran GROUPBY & PIVOTBY (Rumus lanjutan, pelajaran 2) | 1 | [specs/pelajaran-groupby.md](specs/pelajaran-groupby.md) | Selesai (en dan id); proyek belum diuji dengan file Excel 365 asli, lihat [uji-excel.md](uji-excel.md) (cek label Total, sel kiri atas PIVOTBY, deteksi judul) |
| Pelajaran BYROW, BYCOL, REDUCE & SCAN (Rumus lanjutan, pelajaran 3) | 1 | [specs/pelajaran-byrow.md](specs/pelajaran-byrow.md) | Selesai (en dan id); proyek belum diuji dengan file Excel 365 asli, lihat [uji-excel.md](uji-excel.md) |
| Pelajaran REGEXTEST, REGEXEXTRACT & REGEXREPLACE (Rumus lanjutan, pelajaran 4) | 1 | [specs/pelajaran-regex.md](specs/pelajaran-regex.md) | Selesai (en dan id); proyek belum diuji dengan file Excel 365 asli, lihat [uji-excel.md](uji-excel.md) |
| Modul Tanggal & waktu (4 pelajaran + dukungan tanggal di mesin dan penilai) | 1 | [specs/modul-tanggal.md](specs/modul-tanggal.md), [ADR 0015](adr/0015-tanggal-sebagai-nomor-seri-excel.md) | Fondasi teknis selesai (ADR 0015 diterima); pelajaran 1 [Tanggal adalah angka](specs/pelajaran-tanggal-dasar.md) , 2 [EDATE, EOMONTH](specs/pelajaran-eomonth.md), 3 [WORKDAY](specs/pelajaran-workday.md), dan 4 [Jam dan durasi](specs/pelajaran-jam.md) selesai, belum diuji di Excel 365 |
| Modul Angka & keuangan | 1 | [specs/pelajaran-pembulatan.md](specs/pelajaran-pembulatan.md) | Pelajaran 1 [Pembulatan & angka](specs/pelajaran-pembulatan.md) dan 2 [Persen & pertumbuhan](specs/pelajaran-persen.md) selesai, belum diuji di Excel 365 |
| Bahasa Inggris sebagai sumber, Indonesia sebagai terjemahan (i18n) | 1 | [specs/i18n.md](specs/i18n.md) | Fase 1 (infrastruktur, antarmuka Inggris + terjemahan Indonesia) dan fase 2 (konten per bahasa) selesai; fase 3 (konten Inggris: 12 pelajaran dan referensi) selesai, menunggu tinjauan pemilik; fase 4 (Inggris jadi bawaan) selesai; fase 5 (perbaikan terjemahan oleh pemilik) berikutnya |
| Office Add-in | 2 | — | Belum mulai |
| Jalur per peran | 2 | — | Belum mulai |
| Pembayaran & sertifikat | 2 | — | Belum mulai |
| Power Query, Python, Copilot | 3 | — | Belum mulai |
| Paket B2B | 3 | — | Belum mulai |
