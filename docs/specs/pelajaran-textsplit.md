# Spesifikasi: pelajaran TEXTSPLIT, TEXTBEFORE & TEXTAFTER

> Status: selesai — 2026-12-09. Induk: [format-kartu.md](format-kartu.md), [i18n.md](i18n.md).

## Tujuan

Memecah teks adalah pekerjaan kantor sehari-hari: nama depan dari nama lengkap, domain dari email, nomor dari kode, daftar keahlian yang dipisah koma. Cara lama memakai `LEFT`/`MID`/`FIND` yang rumit, atau Text to Columns yang tidak ikut berubah saat data berubah. Pelajaran ini mengajarkan cara Excel 365:

- **TEXTBEFORE / TEXTAFTER**: ambil teks sebelum/sesudah pemisah, termasuk kemunculan ke-n dan dari belakang (`instance_num` negatif), untuk satu kolom sekaligus;
- **TEXTSPLIT**: pecah satu sel menjadi kolom atau baris;
- pola 365: gabung semua sel dengan `TEXTJOIN`, pecah lagi dengan `TEXTSPLIT`, lalu `UNIQUE`/`SORT`.

Prasyarat versi di kartu: ketiga fungsi ada di Excel 365, Excel 2024, dan Excel for the web (tidak ada di Excel 2021).

## Penempatan

Pelajaran ke-5 modul **Foundations 365 / Fondasi 365**, tepat setelah TEXTJOIN & CONCAT (kebalikannya: menggabung lalu memecah). Label "Lesson n of 4" di empat pelajaran lain diubah menjadi "of 5"; file `soal.xlsx` lama tidak memuat jumlah total, jadi tidak perlu dibuat ulang.

| | Nilai |
| --- | --- |
| Folder | `content/modul-fondasi-365/05-textsplit/<en|id>/` |
| Slug/ID pelajaran | `textsplit` (ID progres: `fondasi-365/textsplit`) |
| Skrip | `scripts/buat_soal_textsplit.py` |

Akibat: pengguna yang sudah menyelesaikan keempat pelajaran Fondasi belum dianggap menyelesaikan modul sampai pelajaran baru lulus. Peristiwa `modul_selesai` yang sudah tercatat tidak berubah.

## Data

Direktori karyawan, 10 baris, 4 kolom: Employee, Email, Skills, Badge (Indonesia: Karyawan, Email, Keahlian, Kartu). Email memakai domain fiktif `.example`. Keahlian dipisah `", "`. Kode kartu `KOTA-TAHUN-NOMOR` dengan nomor 4 digit berawalan nol (teks, mis. `0153`).

## Proyek (4 soal, urutan tetap setelah terbit, ADR 0012)

| Soal | Tugas | Rumus acuan (en) | `wajib_fungsi` |
| --- | --- | --- | --- |
| 1 | Nama depan semua karyawan | `=TEXTBEFORE(A2:A11," ")` | TEXTBEFORE |
| 2 | Nomor kartu (bagian terakhir kode) | `=TEXTAFTER(D2:D11,"-",-1)` | TEXTAFTER |
| 3 | Keahlian satu karyawan (Chloe Park) dipecah ke kolom | `=TEXTSPLIT(XLOOKUP("Chloe Park",A2:A11,C2:C11),", ")` | TEXTSPLIT |
| 4 | Daftar keahlian unik, urut | `=SORT(UNIQUE(TEXTSPLIT(TEXTJOIN(", ",TRUE,C2:C11),,", ")))` | TEXTSPLIT, TEXTJOIN |

Hasil soal 2 berupa teks (`"0153"`); kunci menyimpannya sebagai teks.

## Kartu

16 kartu, struktur sama di kedua bahasa: kasus, tebakan, sintaks TEXTBEFORE/TEXTAFTER, langkah, ketik nama belakang, ketik domain email, perbaiki pemisah yang salah, `instance_num` negatif, pilihan soal nol di depan, sintaks TEXTSPLIT (kolom vs baris), langkah TEXTSPLIT, susun, pola TEXTJOIN → TEXTSPLIT → UNIQUE, lab bebas, ringkasan.

## Mesin rumus

- **TEXTBEFORE / TEXTAFTER** `(text, delimiter, [instance_num], [match_mode], [match_end], [if_not_found])`: per sel pada rentang (`perSel`). `instance_num` negatif mencari dari belakang; 0 atau melebihi panjang teks → `#VALUE!`. `match_mode` 1 = tidak peka huruf besar/kecil (bawaan 0, peka). `match_end` 1 = akhir teks dianggap pemisah. Pemisah tidak ditemukan → `#N/A`, atau `if_not_found` bila diisi. Pemisah kosong `""` mengikuti Excel: TEXTBEFORE menghasilkan teks kosong, TEXTAFTER seluruh teks (untuk `instance_num` positif).
- **TEXTSPLIT** `(text, col_delimiter, [row_delimiter], [ignore_empty], [match_mode], [pad_with])`: memecah satu teks menjadi tabel; baris yang lebih pendek diisi `pad_with` (bawaan `#N/A`). Pemisah berupa array konstanta `{",",";"}` belum didukung (tokenizer belum mengenal `{}`). Bila `text` berupa rentang beberapa sel, hasilnya bagian pertama dari setiap sel (Excel tidak bisa mengembalikan array bertingkat).
- Daftar "belum didukung" diperbarui: TEXTSPLIT keluar.

## Tes

- Rumus acuan proyek kedua bahasa di `RUMUS_PROYEK`, divalidasi mesin terhadap `kunci.yaml`.
- Kasus mesin: instance negatif, `match_mode`, `match_end`, `if_not_found`, pemisah kosong, TEXTSPLIT ke kolom/baris/tabel dengan `pad_with`, `ignore_empty`, rentang sebagai `text`.
- Struktur sama antarbahasa; tidak ada teks tanpa terjemahan.

## Kriteria selesai

- [x] Pelajaran tampil di `/en/` dan `/id/` sebagai pelajaran ke-5 Fondasi 365, kartu bisa dikerjakan sampai selesai.
- [x] Rumus acuan keempat soal dihitung mesin sama dengan kunci di kedua bahasa.
- [x] Semua tes lulus; dicek di browser.
- [ ] Belum diuji dengan file Excel 365 sungguhan; dicatat di roadmap sampai pemilik mengujinya.
