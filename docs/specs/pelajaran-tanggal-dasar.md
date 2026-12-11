# Spesifikasi: pelajaran Tanggal adalah angka

> Status: selesai — 2026-12-11. Induk: [modul-tanggal.md](modul-tanggal.md), [format-kartu.md](format-kartu.md), [ADR 0015](../adr/0015-tanggal-sebagai-nomor-seri-excel.md).

## Tujuan

Peserta memahami bahwa tanggal di Excel adalah **angka** (nomor seri) yang hanya ditampilkan sebagai tanggal, sehingga bisa dijumlah dan dikurangi. Peserta belajar:

- nomor seri: 1 = 1-1-1900, tampilan diatur format sel;
- tanggal + hari = tanggal (jatuh tempo), tanggal − tanggal = jumlah hari;
- **DATE**, termasuk bulan/hari yang melewati batas (`DATE(2026;13;1)`, `DATE(2026;3;0)`);
- **YEAR**, **MONTH**, **DAY**, dan menyaring per bulan dengan FILTER;
- **TODAY** (hanya di kartu; hasilnya berubah setiap hari, jadi tidak dinilai);
- tanggal yang tersimpan sebagai teks: rata kiri, `ISNUMBER` = FALSE, **DATEVALUE**.

Prasyarat versi: semua fungsi tanggal ada di semua versi Excel; FILTER, HSTACK, dan SEQUENCE di kartu butuh Excel 365/2021+.

## Penempatan

Pelajaran ke-1 modul baru **Tanggal & waktu / Dates & times** (modul ke-5, setelah Rumus lanjutan).

| | Nilai |
| --- | --- |
| Folder | `content/modul-tanggal-waktu/01-dasar/<en|id>/` |
| Slug/ID pelajaran | `date-basics` (ID progres: `tanggal-waktu/date-basics`) |
| Skrip | `scripts/buat_soal_tanggal_dasar.py` |

## Data

8 faktur (`A1:G9`, `format: {C: tanggal}`): Invoice/Faktur, Customer/Pelanggan (nama usaha fiktif: global di en, Indonesia di id), Invoice date/Tgl faktur (18-12-2025 sampai 25-3-2026), Terms/Termin (7, 14, atau 30 hari), lalu tanggal bayar dari ekspor mutasi bank yang terpecah menjadi tiga kolom angka: tahun, bulan, tanggal. Sebagian faktur dibayar terlambat, sebagian lebih awal.

## Proyek (4 soal, urutan tetap setelah terbit, ADR 0012)

| Soal | Tugas | Rumus acuan (en) | `wajib_fungsi` | Format hasil |
| --- | --- | --- | --- | --- |
| 1 | Jatuh tempo | `=C2:C9+D2:D9` | — | tanggal |
| 2 | Tanggal bayar dari kolom tahun/bulan/tanggal | `=DATE(E2:E9,F2:F9,G2:G9)` | DATE | tanggal |
| 3 | Hari terlambat (negatif = lebih awal) | `=DATE(E2:E9,F2:F9,G2:G9)-(C2:C9+D2:D9)` | DATE | angka |
| 4 | Tahun dan bulan faktur, dua kolom | `=HSTACK(YEAR(C2:C9),MONTH(C2:C9))` | YEAR, MONTH | angka |

- Sel jawaban soal 1 dan 2 diberi format tanggal per bahasa; soal 3 diberi format angka (`kolom_angka`), supaya Excel tidak otomatis menampilkan selisih tanggal sebagai tanggal. Kunci soal 1 dan 2 ditulis ISO dan dinilai sebagai nomor seri (jawaban berformat angka biasa juga lolos).
- Tidak ada soal yang memakai TODAY atau TEXT.

## Kartu

16 kartu, struktur sama di kedua bahasa:

1. kasus (faktur, jatuh tempo, mutasi bank);
2. tebakan `=C2+30`;
3. nomor seri (`=C2:C9*1` memperlihatkan angkanya);
4. langkah jatuh tempo;
5. ketik tanggal pengingat (jatuh tempo − 7);
6. DATE dan batas bulan/hari;
7. ketik sisa hari sampai 30 April 2026;
8. YEAR, MONTH, DAY;
9. pilihan menyaring Januari 2026 (MONTH menghasilkan angka, bukan teks);
10. ketik faktur Februari 2026 dengan FILTER;
11. tanggal sebagai teks, ISNUMBER, DATEVALUE;
12. pilihan sel rata kiri;
13. perbaiki `DATE(2026;31;3)` (bulan dan hari tertukar);
14. susun rumus lama bayar;
15. lab bebas (TODAY, SEQUENCE tanggal);
16. ringkasan.

## Tes

- Rumus acuan proyek kedua bahasa di `RUMUS_PROYEK`.
- Data kartu sama dengan lembar Data (dibandingkan sebagai nomor seri).
- Pelajaran masuk `UJI` di `scripts/buat_daftar_uji.py`; yang perlu diperhatikan: format tanggal sel jawaban di Excel berbahasa Indonesia, dan soal 3 tidak berubah tampil sebagai tanggal.

## Kriteria selesai

- [x] Modul Tanggal & waktu tampil di `/en/` dan `/id/` dengan pelajaran ini sebagai pelajaran ke-1.
- [x] Rumus acuan keempat soal dihitung mesin sama dengan kunci di kedua bahasa.
- [x] Semua tes lulus; dicek di browser, termasuk tampilan tanggal.
- [ ] Belum diuji dengan file Excel 365 sungguhan; sudah masuk `docs/uji-excel.md`.
