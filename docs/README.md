# Peta Dokumen

| Dokumen | Isi |
| --- | --- |
| [rencana-produk.md](rencana-produk.md) | Masalah, visi, persona, posisi pasar & perbandingan pesaing, kurikulum, model bisnis, metrik, risiko |
| [roadmap.md](roadmap.md) | Tahapan dan tabel status fitur |
| [specs/](specs/) | Spesifikasi teknis per fitur, ditulis **sebelum** implementasi: [mvp.md](specs/mvp.md), [web-mvp.md](specs/web-mvp.md), [format-kartu.md](specs/format-kartu.md), [deploy.md](specs/deploy.md), [laporan-nilai.md](specs/laporan-nilai.md), [cloudflare.md](specs/cloudflare.md), [progres-anonim.md](specs/progres-anonim.md), [i18n.md](specs/i18n.md), [pelajaran-let-lambda.md](specs/pelajaran-let-lambda.md), [pelajaran-textsplit.md](specs/pelajaran-textsplit.md), [pelajaran-vstack.md](specs/pelajaran-vstack.md), [pelajaran-groupby.md](specs/pelajaran-groupby.md), [pelajaran-byrow.md](specs/pelajaran-byrow.md), [pelajaran-regex.md](specs/pelajaran-regex.md), [modul-tanggal.md](specs/modul-tanggal.md), [uji-pengguna.md](specs/uji-pengguna.md), [pindah-perangkat.md](specs/pindah-perangkat.md) |
| [../DESIGN.md](../DESIGN.md), [../PRODUCT.md](../PRODUCT.md) | Sistem desain "Peta Jalur Komuter" (token, komponen, aturan) dan konteks produk untuk desain |
| [adr/](adr/README.md) | Catatan keputusan besar (kenapa) |
| [terjemahan.md](terjemahan.md) | Cara menyunting terjemahan Indonesia (`locales/`) |
| [rencana-uji-pengguna.md](rencana-uji-pengguna.md) | Rencana uji dengan ≥ 20 pengguna: hipotesis dan ambang lolos, peserta, tugas, pesan undangan, wawancara, jadwal, cara membaca `/admin/metrik` |
| [uji-excel.md](uji-excel.md) | Daftar uji proyek di Excel 365 sungguhan: rumus siap tempel per soal untuk pelajaran yang belum diuji (dibuat `scripts/buat_daftar_uji.py`) |
| [../CHANGELOG.md](../CHANGELOG.md) | Apa yang berubah, terbaru di atas |

## Alur kerja

1. Ide fitur → tambahkan ke [roadmap.md](roadmap.md).
2. Fitur menengah ke atas → tulis spesifikasi di `specs/<fitur>.md`.
3. Keputusan yang sulit diubah → tulis ADR baru dari [adr/templat.md](adr/templat.md).
4. Implementasi → setiap commit/PR memperbarui [CHANGELOG.md](../CHANGELOG.md).
