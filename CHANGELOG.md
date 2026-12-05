# Changelog

Semua perubahan penting proyek ini. Yang terbaru di atas.

| Tanggal | PR | Perubahan | Spesifikasi / ADR |
| --- | --- | --- | --- |
| 2026-12-05 | — | Prototipe halaman pelajaran FILTER (interaktif, satu file HTML) | [mvp](docs/specs/mvp.md) |
| 2026-12-05 | — | Dokumen awal: rencana produk, spesifikasi MVP, roadmap, ADR 0001–0002 | [mvp](docs/specs/mvp.md), [0001](docs/adr/0001-fokus-excel-365-bahasa-indonesia.md), [0002](docs/adr/0002-penilaian-mvp-lewat-unggah-xlsx.md) |

## 2026-12-05 — Prototipe pelajaran FILTER

### Ditambah
- `prototype/pelajaran-filter.html`: prototipe satu file tanpa dependensi untuk menguji pengalaman belajar.
  - Materi bertahap: kenapa FILTER, sintaks, contoh langsung, beberapa syarat, ringkasan.
  - Lembar mini interaktif dengan mesin rumus kecil (FILTER, SORT, SORTBY, UNIQUE, SUM, COUNT, COUNTA, ROWS, COLUMNS). Menampilkan area spill, `#CALC!`, `#SPILL!`, `#NAME?`, dan `#VALUE!` beserta penjelasan berbahasa Indonesia. Pemisah `,` dan `;` sama-sama diterima.
  - 4 tantangan dinilai otomatis di browser, dengan umpan balik spesifik (jumlah baris/kolom salah, urutan salah, error), petunjuk bertahap, dan "Lihat jawaban" setelah 2 kali gagal. Progres disimpan di `localStorage`.
  - Kartu alur "Latihan di Excel asli" (unduh dan unggah `.xlsx`) masih tiruan, sesuai ADR 0002.

## 2026-12-05 — Dokumen awal

### Ditambah
- `docs/rencana-produk.md`: masalah, visi, persona, perbandingan pesaing, kurikulum, model bisnis, metrik, risiko.
- `docs/specs/mvp.md`: spesifikasi MVP (12 pelajaran, penilai unggah `.xlsx`, referensi fungsi, akun & progres).
- `docs/roadmap.md`: tiga tahap dan tabel status fitur.
- ADR 0001 (fokus Excel 365, bahasa Indonesia, berbasis latihan) dan ADR 0002 (penilaian MVP lewat unggah `.xlsx`).
- `README.md`, `CLAUDE.md`, `docs/README.md`, `docs/adr/README.md`, `docs/adr/templat.md`.
