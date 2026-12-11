# Spesifikasi: pelajaran EDATE, EOMONTH & deret tanggal

> Status: selesai — 2026-12-11. Induk: [modul-tanggal.md](modul-tanggal.md), [format-kartu.md](format-kartu.md), [ADR 0015](../adr/0015-tanggal-sebagai-nomor-seri-excel.md).

## Tujuan

Menghitung bulan tidak bisa dengan "+30": panjang bulan berbeda-beda. Peserta belajar:

- **EDATE**: maju/mundur n bulan; tanggal 31 menyesuaikan diri ke akhir bulan yang lebih pendek;
- akhir kontrak = `EDATE(mulai; bulan) - 1`;
- **EOMONTH**: akhir bulan; awal bulan berikutnya `EOMONTH(d;0)+1`; awal bulan ini `EOMONTH(d;-1)+1`; jumlah hari dalam bulan `DAY(EOMONTH(d;0))`;
- deret tanggal: `SEQUENCE(n;;mulai)` (harian), `EDATE(mulai; SEQUENCE(n;;0))` (bulanan), `EOMONTH(mulai; SEQUENCE(n;;0))` (akhir bulan);
- FILTER per rentang tanggal dengan `DATE`, dan kenapa membandingkan dengan teks `"2026-01-01"` tidak pernah cocok.

Prasyarat versi: EDATE dan EOMONTH ada di semua versi; SEQUENCE dan FILTER butuh Excel 365/2021+.

## Penempatan

Pelajaran ke-2 modul **Tanggal & waktu / Dates & times**.

| | Nilai |
| --- | --- |
| Folder | `content/modul-tanggal-waktu/02-eomonth/<en|id>/` |
| Slug/ID pelajaran | `eomonth` (ID progres: `tanggal-waktu/eomonth`) |
| Skrip | `scripts/buat_soal_eomonth.py` |

## Data

8 kontrak sewa (`A1:E9`, `format: {C: tanggal}`): Contract/Kontrak (L-01 … L-08), Tenant/Penyewa (usaha fiktif: global di en, Indonesia di id), Start date/Tgl mulai (15-4-2025 sampai 15-5-2026, termasuk 31-10-2025 dan 31-1-2026 untuk kasus akhir bulan), Months/Lama (2–24 bulan), Monthly rent/Sewa per bulan (USD di en, Rupiah di id).

## Proyek (4 soal, urutan tetap setelah terbit, ADR 0012)

| Soal | Tugas | Rumus acuan (en) | `wajib_fungsi` | Format hasil |
| --- | --- | --- | --- | --- |
| 1 | Tanggal akhir kontrak (sehari sebelum ulang bulan) | `=EDATE(C2:C9,D2:D9)-1` | EDATE | tanggal |
| 2 | Tanggal tagihan pertama: tanggal 1 bulan berikutnya | `=EOMONTH(C2:C9,0)+1` | EOMONTH | tanggal |
| 3 | Jadwal tagihan bulanan kontrak L-06 (baris 7), sepanjang masa kontraknya | `=EDATE(C7,SEQUENCE(D7,,0))` | EDATE, SEQUENCE | tanggal (12 baris) |
| 4 | Kontrak yang berakhir di kuartal 2 2026 (1 Apr–30 Jun) | `=FILTER(A2:A9,(EDATE(C2:C9,D2:D9)-1>=DATE(2026,4,1))*(EDATE(C2:C9,D2:D9)-1<=DATE(2026,6,30)))` | FILTER, EDATE | teks |

Soal 4 menghasilkan L-01, L-03, L-07. Rumus dengan LET juga diterima.

## Kartu

17 kartu: kasus; tebakan `EDATE(31-1-2026;1)`; EDATE; langkah akhir kontrak; ketik tinjauan 6 bulan; EOMONTH; pilihan awal bulan (`-30` salah untuk Februari dan bulan 30 hari); ketik jumlah hari dalam bulan; deret tanggal; langkah jadwal bulanan; ketik jadwal akhir bulan; perbaiki `SEQUENCE(12;;C7)` (harian, bukan bulanan); FILTER per rentang tanggal; pilihan membandingkan dengan teks/angka 2026; susun FILTER bulan Maret 2026; lab bebas; ringkasan.

## Tes

- Rumus acuan proyek kedua bahasa di `RUMUS_PROYEK`; data kartu sama dengan lembar Data.
- Pelajaran masuk `UJI` di `scripts/buat_daftar_uji.py`.

## Kriteria selesai

- [x] Pelajaran tampil di `/en/` dan `/id/` sebagai pelajaran ke-2 Tanggal & waktu.
- [x] Rumus acuan keempat soal dihitung mesin sama dengan kunci di kedua bahasa.
- [x] Semua tes lulus; dicek di browser.
- [ ] Belum diuji dengan file Excel 365 sungguhan; sudah masuk `docs/uji-excel.md`.
