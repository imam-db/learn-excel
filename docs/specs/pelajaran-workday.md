# Spesifikasi: pelajaran WORKDAY, NETWORKDAYS & WEEKDAY

> Status: selesai — 2026-12-11. Induk: [modul-tanggal.md](modul-tanggal.md), [format-kartu.md](format-kartu.md), [ADR 0015](../adr/0015-tanggal-sebagai-nomor-seri-excel.md).

## Tujuan

Batas waktu di kantor dihitung dalam **hari kerja**: akhir pekan dan hari libur tidak dihitung. Peserta belajar:

- **WORKDAY**: maju (atau mundur) n hari kerja; hari mulai tidak dihitung;
- **NETWORKDAYS**: jumlah hari kerja antara dua tanggal, keduanya dihitung;
- daftar hari libur sebagai rentang (argumen ketiga); libur yang jatuh di akhir pekan tidak berpengaruh;
- **WORKDAY.INTL** dan **NETWORKDAYS.INTL**: memilih akhir pekan (kode 11 = hanya Minggu, kode 7 = Jumat–Sabtu, teks `"0000011"`);
- **WEEKDAY** dan `return_type` 2 (Senin = 1 … Minggu = 7), lalu menyaring akhir pekan dengan FILTER.

Prasyarat versi: semua fungsi ini ada di semua versi Excel sejak 2010; FILTER butuh Excel 365/2021+.

## Penempatan

Pelajaran ke-3 modul **Tanggal & waktu / Dates & times**.

| | Nilai |
| --- | --- |
| Folder | `content/modul-tanggal-waktu/03-workday/<en|id>/` |
| Slug/ID pelajaran | `workday` (ID progres: `tanggal-waktu/workday`) |
| Skrip | `scripts/buat_soal_workday.py` |

## Data

8 tiket layanan (`A1:E9`, `format: {B: tanggal, D: tanggal, E: tanggal}`): Ticket/Tiket (T-01 … T-08), Opened/Masuk (12-2-2026 sampai 1-4-2026; dua tiket masuk hari Sabtu), SLA (2–5 hari kerja), Closed/Selesai. Kolom E adalah daftar libur terpisah di `E2:E6` (baris 7–9 kosong):

- id: **libur nasional 2026** (sesuai keputusan pemilik: tahun nyata yang sudah lewat): Imlek 17-2, Nyepi 19-3, Idulfitri 20-3 dan 21-3 (Sabtu), Wafat Isa Almasih 3-4. Kartu mencatat bahwa ini contoh; daftar tahun berjalan diambil dari SKB.
- en: libur kantor fiktif 16-2, 20-3, 21-3 (Sabtu), 3-4, 6-4.

Karena daftar libur berbeda, kunci proyek berbeda per bahasa; strukturnya sama.

## Proyek (4 soal, urutan tetap setelah terbit, ADR 0012)

| Soal | Tugas | Rumus acuan (en) | `wajib_fungsi` | Format hasil |
| --- | --- | --- | --- | --- |
| 1 | Batas SLA (hari kerja setelah masuk, tanpa libur) | `=WORKDAY(B2:B9,C2:C9,E2:E6)` | WORKDAY | tanggal |
| 2 | Hari kerja dari masuk sampai selesai | `=NETWORKDAYS(B2:B9,D2:D9,E2:E6)` | NETWORKDAYS | angka |
| 3 | Sama, tetapi hanya Minggu libur | `=NETWORKDAYS.INTL(B2:B9,D2:D9,11,E2:E6)` | NETWORKDAYS.INTL | angka |
| 4 | Tiket yang masuk Sabtu/Minggu | `=FILTER(A2:A9,WEEKDAY(B2:B9,2)>5)` | FILTER, WEEKDAY | teks |

Penilai dan mesin mengenali nama berisi titik (`NETWORKDAYS.INTL`), juga dengan awalan `_xlfn.` di file.

## Kartu

16 kartu: kasus; tebakan "3 hari kerja setelah Kamis"; WORKDAY; langkah melewati akhir pekan dan libur; ketik batas tanpa libur lalu dengan libur; NETWORKDAYS; pilihan (libur di hari Sabtu); ketik terlambat? (`D>WORKDAY(...)`); versi .INTL dan kode akhir pekan; ketik enam hari kerja; WEEKDAY dan return_type; pilihan return_type 1 vs 2; perbaiki WEEKDAY tanpa return_type 2; susun FILTER hari Senin; lab bebas; ringkasan.

## Tes

- Rumus acuan proyek kedua bahasa di `RUMUS_PROYEK`; data kartu sama dengan lembar Data (termasuk sel kosong).
- Pelajaran masuk `UJI` di `scripts/buat_daftar_uji.py`.

## Kriteria selesai

- [x] Pelajaran tampil di `/en/` dan `/id/` sebagai pelajaran ke-3 Tanggal & waktu.
- [x] Rumus acuan keempat soal dihitung mesin sama dengan kunci di kedua bahasa.
- [x] Semua tes lulus; dicek di browser.
- [ ] Belum diuji dengan file Excel 365 sungguhan; sudah masuk `docs/uji-excel.md`.
