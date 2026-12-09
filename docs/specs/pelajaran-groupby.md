# Spesifikasi: pelajaran GROUPBY & PIVOTBY

> Status: selesai — 2026-12-09. Induk: [format-kartu.md](format-kartu.md), [i18n.md](i18n.md).

## Tujuan

Rekap "total per wilayah" atau "per wilayah per kuartal" biasanya dikerjakan dengan PivotTable atau SUMIFS. PivotTable harus di-refresh manual, sedangkan SUMIFS butuh daftar kategori yang disiapkan lebih dulu. Excel 365 punya dua fungsi yang membuat rekap itu dengan satu rumus yang ikut berubah saat datanya berubah:

- **GROUPBY**: kelompokkan baris menurut satu atau beberapa kolom, lalu hitung SUM/AVERAGE/COUNT/MAX/MIN per kelompok, dengan baris Total;
- **PIVOTBY**: tabel silang, dengan kelompok baris di kiri dan kelompok kolom di atas;
- argumen fungsi ditulis sebagai nama fungsi saja (`SUM`, bentuk singkat LAMBDA atau *eta lambda*) atau sebagai `LAMBDA` sendiri;
- argumen opsional: `total_depth` (0 tanpa total), `sort_order` (urut menurut kolom ke-n, negatif = menurun), `filter_array`.

Prasyarat versi di kartu: GROUPBY dan PIVOTBY ada di Microsoft 365 (Current Channel sejak 2024) dan Excel for the web. Fungsi ini **tidak** ada di Excel 2024 atau 2021.

## Penempatan

Pelajaran ke-2 modul **Rumus lanjutan / Advanced formulas**, setelah LET & LAMBDA (bentuk singkat `SUM` adalah LAMBDA). Label "Lesson 1 of 1" di LET & LAMBDA menjadi "of 2".

| | Nilai |
| --- | --- |
| Folder | `content/modul-rumus-lanjutan/02-groupby/<en|id>/` |
| Slug/ID pelajaran | `groupby` (ID progres: `rumus-lanjutan/groupby`) |
| Skrip | `scripts/buat_soal_groupby.py` |

## Data

12 baris penjualan, 4 kolom: Region, Product, Quarter, Units (Indonesia: Kota, Produk, Kuartal, Unit). Setiap kombinasi wilayah × produk × kuartal muncul tepat sekali, jadi tabel silang tidak punya sel kosong. Wilayah en: North, South, West. Kota id: Jakarta, Bandung, Surabaya. Produk Coffee/Tea (Kopi/Teh), kuartal Q1/Q2 di kedua bahasa.

## Proyek (4 soal, urutan tetap setelah terbit, ADR 0012)

| Soal | Tugas | Rumus acuan (en) | `wajib_fungsi` |
| --- | --- | --- | --- |
| 1 | Total unit per wilayah, dengan baris Total | `=GROUPBY(A2:A13,D2:D13,SUM)` | GROUPBY |
| 2 | Total unit per wilayah dan produk, tanpa total | `=GROUPBY(A2:B13,D2:D13,SUM,,0)` | GROUPBY |
| 3 | Wilayah diurutkan dari total terbesar, tanpa total | `=GROUPBY(A2:A13,D2:D13,SUM,,0,-2)` | GROUPBY |
| 4 | Tabel silang wilayah × kuartal dengan total | `=PIVOTBY(A2:A13,C2:C13,D2:D13,SUM)` | PIVOTBY |

Hasil soal 4 diawali baris judul kuartal dengan sel kiri atas kosong.

## Kartu

16 kartu, struktur sama di kedua bahasa: kasus, tebakan, sintaks GROUPBY, langkah, `SUM` sebagai nama fungsi (eta lambda) dan fungsi lain, ketik (rata-rata per produk), `total_depth`, perbaiki (rentang nilai salah tinggi), beberapa kolom kelompok, `sort_order`, susun, PIVOTBY sintaks, langkah PIVOTBY, ketik PIVOTBY, lab bebas, ringkasan.

## Mesin rumus

- **Eta lambda**: nama fungsi tanpa kurung (`SUM`, `AVERAGE`, `COUNT`, `COUNTA`, `MAX`, `MIN`) di posisi argumen menjadi LAMBDA satu parameter. Nama LET/LAMBDA tetap didahulukan.
- **GROUPBY** `(row_fields, values, function, [field_headers], [total_depth], [sort_order], [filter_array])`:
  - `row_fields` boleh beberapa kolom, `values` boleh beberapa kolom (fungsi dihitung per kolom nilai);
  - `field_headers`: 0 tanpa judul, 1 ada judul tetapi tidak ditampilkan, 3 ada judul dan ditampilkan; bila kosong, judul dianggap ada (dan ditampilkan) bila baris pertama `values` teks dan baris kedua angka. Nilai 2 (judul dibuat otomatis) belum didukung;
  - `total_depth`: 0 tanpa total, 1 Total di bawah (bawaan), -1 Total di atas. Subtotal (±2) hanya didukung untuk satu kolom kelompok (sama dengan ±1); dengan beberapa kolom kelompok, pesan "belum didukung";
  - `sort_order`: satu angka, nomor kolom hasil (kolom kelompok lalu kolom nilai), negatif = menurun. Bawaan: naik menurut kolom kelompok. Array urutan belum didukung (sejak 2026-12-09 tokenizer sudah mengenal konstanta `{}`, tetapi GROUPBY/PIVOTBY belum memakainya);
  - `filter_array`: kolom TRUE/FALSE setinggi `row_fields`;
  - total dihitung dengan fungsi yang sama atas semua baris (bukan menjumlah hasil kelompok), jadi benar untuk AVERAGE/MAX;
  - argumen ke-8 `field_relationship` belum didukung.
- **PIVOTBY** `(row_fields, col_fields, values, function, [field_headers], [row_total_depth], [row_sort_order], [col_total_depth], [col_sort_order], [filter_array])`:
  - satu kolom untuk masing-masing `row_fields`, `col_fields`, `values`; lebih dari itu, pesan "belum didukung";
  - `field_headers` 0/1; judul yang terdeteksi atau 3 memberi pesan untuk memilih data tanpa baris judul;
  - baris pertama hasil: sel kosong, kelompok kolom, Total. Sel tanpa data kosong;
  - total baris/kolom 0, 1, -1; `row_sort_order` ±n menurut kolom hasil ke-n; `col_sort_order` ±1;
  - `relative_to` (untuk PERCENTOF) belum didukung.
- Label total "Total" lewat `tr()`.
- Daftar "belum didukung" diperbarui: GROUPBY keluar, PERCENTOF masuk.
- Penilai: sel kosong dan teks kosong dianggap sama (`_norm`), karena sel kiri atas PIVOTBY bisa tersimpan sebagai keduanya. Awalan `_xleta.` (eta lambda di file Excel) ikut dibuang `_bersihkan`.

## Tes

- Rumus acuan proyek kedua bahasa di `RUMUS_PROYEK`, divalidasi mesin terhadap `kunci.yaml`.
- Kasus mesin: eta lambda, LAMBDA sendiri, beberapa kolom kelompok dan nilai, judul (auto, 0, 3), total 0/1/-1, urutan, filter, total AVERAGE atas semua baris, PIVOTBY dengan total dan urutan, sel kosong, pesan belum didukung.
- Penilai: sel kosong = teks kosong; `_xleta.` dibuang.
- Struktur sama antarbahasa; tidak ada teks tanpa terjemahan.

## Kriteria selesai

- [x] Pelajaran tampil di `/en/` dan `/id/` sebagai pelajaran ke-2 Rumus lanjutan, kartu bisa dikerjakan sampai selesai.
- [x] Rumus acuan keempat soal dihitung mesin sama dengan kunci di kedua bahasa.
- [x] Semua tes lulus; dicek di browser.
- [ ] Belum diuji dengan file Excel 365 sungguhan; dicatat di roadmap sampai pemilik mengujinya. Yang paling perlu dicek: label "Total", sel kiri atas PIVOTBY, dan deteksi judul otomatis.
