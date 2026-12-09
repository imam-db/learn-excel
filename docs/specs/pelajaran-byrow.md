# Spesifikasi: pelajaran BYROW, BYCOL, REDUCE & SCAN

> Status: selesai — 2026-12-09. Induk: [format-kartu.md](format-kartu.md), [i18n.md](i18n.md), [pelajaran-let-lambda.md](pelajaran-let-lambda.md).

## Tujuan

Tabel bulanan per orang sering dihitung dengan rumus yang disalin ke bawah (total per baris) atau ke samping (total per kolom), lalu kolom bantu untuk total berjalan. Excel 365 punya fungsi LAMBDA pembantu yang mengerjakannya dengan satu rumus yang tumpah:

- **BYROW**: satu hasil per baris, mis. total atau jumlah bulan di atas target untuk setiap sales;
- **BYCOL**: satu hasil per kolom, mis. total per bulan;
- **SCAN**: total berjalan (semua langkah antara);
- **REDUCE**: satu hasil akhir dari semua nilai (hanya langkah terakhir).

Prasyarat versi di kartu: BYROW, BYCOL, REDUCE, SCAN ada di Microsoft 365, Excel 2024, dan Excel for the web (tidak ada di Excel 2021).

## Penempatan

Pelajaran ke-3 modul **Rumus lanjutan / Advanced formulas**, setelah GROUPBY & PIVOTBY. Label "of 2" di dua pelajaran lain modul ini menjadi "of 3".

| | Nilai |
| --- | --- |
| Folder | `content/modul-rumus-lanjutan/03-byrow/<en|id>/` |
| Slug/ID pelajaran | `byrow` (ID progres: `rumus-lanjutan/byrow`) |
| Skrip | `scripts/buat_soal_byrow.py` |

## Data

Unit terjual per sales per bulan: 8 baris, kolom Rep/Sales, Jan, Feb, Mar, Apr (`A1:E9`). Nama sales en: Alex … Henry; id: Andi … Hadi. Angka sama di kedua bahasa.

## Proyek (4 soal, urutan tetap setelah terbit, ADR 0012)

| Soal | Tugas | Rumus acuan (en) | `wajib_fungsi` |
| --- | --- | --- | --- |
| 1 | Total unit setiap sales | `=BYROW(B2:E9,LAMBDA(r,SUM(r)))` | BYROW |
| 2 | Jumlah bulan dengan ≥ 40 unit untuk setiap sales | `=BYROW(B2:E9,LAMBDA(r,SUM(--(r>=40))))` | BYROW |
| 3 | Total unit setiap bulan | `=BYCOL(B2:E9,LAMBDA(c,SUM(c)))` | BYCOL |
| 4 | Total berjalan per bulan untuk seluruh tim | `=SCAN(0,BYCOL(B2:E9,LAMBDA(c,SUM(c))),LAMBDA(a,v,a+v))` | SCAN, BYCOL |

## Kartu

16 kartu, struktur sama di kedua bahasa: kasus, tebakan (SUM biasa memberi satu angka), sintaks BYROW, langkah BYROW, ketik (bulan terbaik per sales), pilihan (LAMBDA harus menghasilkan satu nilai), BYCOL, ketik BYCOL (angka terkecil per bulan), perbaiki (`SUM(B2:E9)` di dalam LAMBDA, bukan parameternya), nama di samping hasil dengan HSTACK, SCAN, langkah SCAN, REDUCE, susun (total berjalan satu sales), lab bebas, ringkasan.

## Mesin rumus

- **BYROW / BYCOL** `(array, lambda)`: LAMBDA berparameter satu menerima satu baris/kolom (array 1×n / n×1) dan harus menghasilkan satu nilai; selain itu `#CALC!` dengan pesan sendiri. Hasil: kolom (BYROW) atau baris (BYCOL).
- **SCAN** `([initial_value], array, lambda)`: LAMBDA berparameter dua (akumulator, nilai) dipanggil per sel, baris demi baris; hasil sebentuk `array` berisi setiap akumulator. Akumulator harus satu nilai.
- **REDUCE** `([initial_value], array, lambda)`: sama, tetapi hanya mengembalikan akumulator terakhir. Akumulator boleh berupa array (mis. `REDUCE(…, LAMBDA(a,v, VSTACK(a,v)))`).
- `initial_value` kosong dianggap sel kosong (0 untuk hitungan angka, `""` untuk teks).
- Daftar "belum didukung" diperbarui: BYROW, BYCOL, REDUCE, SCAN keluar.
- Contoh rumus di dalam pesan galat memakai pemisah sesuai bahasa halaman (`contohRumus`).
- Referensi fungsi: entri BYCOL dan SCAN ditambahkan (sebelumnya hanya dirujuk di `terkait`); BYROW, BYCOL, REDUCE, SCAN menaut ke pelajaran ini.

## Tes

- Rumus acuan proyek kedua bahasa di `RUMUS_PROYEK`, divalidasi mesin terhadap `kunci.yaml`.
- Kasus mesin: BYROW/BYCOL dengan SUM, MAX, syarat; LAMBDA yang menghasilkan array (`#CALC!`); jumlah parameter salah; SCAN dan REDUCE dengan dan tanpa `initial_value`, teks, akumulator array di REDUCE.
- Pelajaran masuk `UJI` di `scripts/buat_daftar_uji.py`.

## Kriteria selesai

- [x] Pelajaran tampil di `/en/` dan `/id/` sebagai pelajaran ke-3 Rumus lanjutan, kartu bisa dikerjakan sampai selesai.
- [x] Rumus acuan keempat soal dihitung mesin sama dengan kunci di kedua bahasa.
- [x] Semua tes lulus; dicek di browser.
- [ ] Belum diuji dengan file Excel 365 sungguhan; sudah masuk `docs/uji-excel.md`.
