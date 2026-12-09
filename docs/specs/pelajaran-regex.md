# Spesifikasi: pelajaran REGEXTEST, REGEXEXTRACT & REGEXREPLACE

> Status: selesai — 2026-12-09. Induk: [format-kartu.md](format-kartu.md), [i18n.md](i18n.md), [pelajaran-textsplit.md](pelajaran-textsplit.md).

## Tujuan

Data teks dari formulir, chat, atau ekspor sistem jarang rapi: kode faktur terselip di tengah catatan, nomor telepon ditulis dengan tanda hubung atau spasi, email salah ketik. TEXTBEFORE/TEXTAFTER butuh pemisah yang pasti; ekspresi reguler (regex) mencari **pola**. Peserta belajar:

- **REGEXTEST**: apakah teks cocok dengan pola (validasi, mis. format email);
- **REGEXEXTRACT**: mengambil bagian yang cocok (kode faktur, nomor telepon);
- **REGEXREPLACE**: mengganti bagian yang cocok (membuang tanda hubung, menyamarkan email), termasuk grup tangkap `$1`;
- dasar pola: `\d`, `+`, `{n}`, `[...]`, `[^...]`, `^`/`$`, `?`, `\s`, `.`, `*`, `( )`.

Prasyarat versi di kartu: hanya **Microsoft 365** (Windows, Mac) dan **Excel for the web**; tidak ada di Excel 2024 atau versi lain sekali beli. Excel memakai regex ragam PCRE2.

## Penempatan

Pelajaran ke-4 modul **Rumus lanjutan / Advanced formulas**. Label "of 3" di tiga pelajaran lain modul ini menjadi "of 4".

| | Nilai |
| --- | --- |
| Folder | `content/modul-rumus-lanjutan/04-regex/<en|id>/` |
| Slug/ID pelajaran | `regex` (ID progres: `rumus-lanjutan/regex`) |
| Skrip | `scripts/buat_soal_regex.py` |

## Data

8 pelanggan (`A1:C9`): Customer/Pelanggan, Note/Catatan (teks bebas berisi kode faktur `INV-nnnn`, kadang huruf kecil, dan nomor telepon `08xx` dengan tanda hubung, spasi, atau tanpa pemisah), Email (sebagian salah format). Nama en: Alex … Henry; id: Andi … Hadi. Catatan diterjemahkan, kode dan nomor sama.

## Proyek (4 soal, urutan tetap setelah terbit, ADR 0012)

| Soal | Tugas | Rumus acuan (en) | `wajib_fungsi` |
| --- | --- | --- | --- |
| 1 | Email berformat benar? (TRUE/FALSE) | `=REGEXTEST(C2:C9,"^[^@\s]+@[^@\s]+\.[a-z]+$")` | REGEXTEST |
| 2 | Kode faktur pertama di catatan, huruf besar/kecil diabaikan; kosong bila tidak ada | `=IFNA(REGEXEXTRACT(B2:B9,"INV-\d+",0,1),"")` | REGEXEXTRACT |
| 3 | Nomor telepon, hanya angka; kosong bila tidak ada | `=IFNA(REGEXREPLACE(REGEXEXTRACT(B2:B9,"08\d{2}[- ]?\d{4}[- ]?\d{4}"),"[- ]",""),"")` | REGEXEXTRACT, REGEXREPLACE |
| 4 | Email disamarkan: huruf pertama + `***` + sisanya mulai dari `@` | `=REGEXREPLACE(C2:C9,"^([^@])[^@]*","$1***")` | REGEXREPLACE |

Hasil soal 3 berupa teks (nol di depan tetap ada). Tidak ada soal yang bergantung pada arah tumpahan `return_mode` 1/2.

## Kartu

15 kartu, struktur sama di kedua bahasa: kasus, tebakan (kenapa TEXTAFTER tidak cukup), REGEXTEST + dasar pola, langkah membaca pola `INV-\d+` (bawaan membedakan huruf besar/kecil), ketik REGEXTEST tanpa membedakan huruf, pilihan (bentuk email dengan `[^@]`), REGEXEXTRACT + return_mode, ketik (semua kode faktur di satu catatan, mode 1), perbaiki (`#N/A` → IFNA), REGEXREPLACE, langkah merapikan nomor telepon, ketik (ganti kode dengan grup `$1`), susun rumus REGEXTEST, lab bebas, ringkasan.

## Mesin rumus

- **REGEXTEST** `(text, pattern, [case_sensitivity])`, **REGEXEXTRACT** `(text, pattern, [return_mode], [case_sensitivity])`, **REGEXREPLACE** `(text, pattern, replacement, [occurrence], [case_sensitivity])`; `case_sensitivity` 0 = peka huruf besar/kecil (bawaan), 1 = tidak.
- Teks berupa rentang: hasil per sel dan tumpah.
- REGEXEXTRACT: mode 0 kecocokan pertama; mode 1 semua kecocokan (kolom tegak); mode 2 grup tangkap kecocokan pertama (satu baris). Tidak cocok: `#N/A`. Mode 1/2 pada rentang: per sel hanya nilai pertama (seperti TEXTSPLIT). **Arah mode 1/2 belum dipastikan di Excel; masuk daftar uji.**
- REGEXREPLACE: `occurrence` 0 = semua (bawaan), n = kecocokan ke-n, negatif = dihitung dari akhir. Pengganti: `$n` grup tangkap, `$0` seluruh kecocokan.
- Pola diterjemahkan ke regex JavaScript: `(?i)` di awal → abaikan huruf besar/kecil; `\A` → `^`, `\z`/`\Z` → `$`. Pola yang tidak sah → `#VALUE!` dengan pesan.
- **IFNA** ditambahkan (menangkap `#N/A` saja, seperti IFERROR untuk error lain).

## Tes

- Rumus acuan proyek kedua bahasa di `RUMUS_PROYEK`.
- Kasus mesin: ketiga fungsi pada sel dan rentang, peka/tidak peka huruf besar/kecil, mode 0/1/2, tidak cocok, `occurrence` 0/n/negatif, `$1`, `$0`, `(?i)`, pola tidak sah, IFNA.
- Pelajaran masuk `UJI` di `scripts/buat_daftar_uji.py`.

## Kriteria selesai

- [x] Pelajaran tampil di `/en/` dan `/id/` sebagai pelajaran ke-4 Rumus lanjutan.
- [x] Rumus acuan keempat soal dihitung mesin sama dengan kunci di kedua bahasa.
- [x] Semua tes lulus; dicek di browser.
- [ ] Belum diuji dengan file Excel 365 sungguhan; sudah masuk `docs/uji-excel.md` (termasuk arah tumpahan mode 1/2).
