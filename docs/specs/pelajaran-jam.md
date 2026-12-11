# Spesifikasi: pelajaran Jam dan durasi

> Status: selesai — 2026-12-11. Induk: [modul-tanggal.md](modul-tanggal.md), [format-kartu.md](format-kartu.md), [ADR 0015](../adr/0015-tanggal-sebagai-nomor-seri-excel.md).

## Tujuan

Jam kerja, lembur, dan shift malam sering dihitung salah: hasil negatif lewat tengah malam, jam yang tampil sebagai "06:00" padahal maksudnya 9,25 jam, atau `15` yang dikira 15 menit. Peserta belajar:

- jam adalah **pecahan hari** (12:00 = 0,5); TIME, HOUR, MINUTE;
- durasi `keluar - masuk`, lalu `×24` untuk jam desimal (dan `×1440` untuk menit);
- shift melewati tengah malam: `MOD(keluar - masuk; 1)`;
- pembulatan ke 15 menit dengan `MROUND`/`FLOOR` dan `TIME(0;15;0)`;
- lembur per baris dengan `IF` (bukan `MAX`, yang merangkum seluruh rentang), dan LET;
- total jam per orang dengan GROUPBY.

Prasyarat versi: TIME, HOUR, MINUTE, MOD, MROUND, FLOOR ada di semua versi; LET butuh Excel 365/2021; GROUPBY hanya Microsoft 365.

## Penempatan

Pelajaran ke-4 (terakhir) modul **Tanggal & waktu / Dates & times**.

| | Nilai |
| --- | --- |
| Folder | `content/modul-tanggal-waktu/04-jam/<en|id>/` |
| Slug/ID pelajaran | `time` (ID progres: `tanggal-waktu/time`) |
| Skrip | `scripts/buat_soal_jam.py` |

## Data

Absensi 10 shift (`A1:D11`, `format: {B: tanggal, C: jam, D: jam}`): Name/Nama (3 orang: Ava, Ben, Chen / Ayu, Bima, Citra), Date/Tanggal (2–5 Maret 2026), In/Masuk, Out/Keluar. Dua shift malam melewati tengah malam (22:00–06:30, 21:30–07:00); satu shift 11 jam 10 menit; satu shift di bawah 8 jam.

## Proyek (4 soal, urutan tetap setelah terbit, ADR 0012)

| Soal | Tugas | Rumus acuan (en) | `wajib_fungsi` | Format sel jawaban |
| --- | --- | --- | --- | --- |
| 1 | Lama shift sebagai jam | `=MOD(D2:D11-C2:C11,1)` | MOD | jam (`hh:mm`) |
| 2 | Jam kerja desimal | `=MOD(D2:D11-C2:C11,1)*24` | MOD | `0.00` |
| 3 | Lembur di atas 8 jam (0 bila tidak ada) | `=LET(h,MOD(D2:D11-C2:C11,1)*24,IF(h>8,h-8,0))` | MOD, IF | `0.00` |
| 4 | Total jam per orang + total keseluruhan | `=GROUPBY(A2:A11,MOD(D2:D11-C2:C11,1)*24,SUM)` | GROUPBY, MOD | kolom 2 `0.00` |

- Format `desimal` (`0.00`) baru di `grader/tanggal.py` (`NUMBER_FORMAT`). Gunanya: Excel memberi hasil `(keluar-masuk)*24` format jam dari sel rujukannya, sehingga 9,25 tampil "06:00". Sel jawaban yang sudah berformat angka mencegah itu. Penilai tetap membandingkan nilai; format `desimal` tidak dianggap tanggal (pesan "tanggal berupa teks" hanya untuk kolom tanggal/jam).
- Soal 1 dinilai dengan toleransi 1 detik (kolom jam).
- Label total GROUPBY `Total` (sama dengan pelajaran GROUPBY).

## Kartu

16 kartu: kasus; tebakan isi sel 08:00 (0,333); jam sebagai pecahan, HOUR/MINUTE/TIME; langkah durasi siang dan shift malam yang negatif; MOD(…;1); pilihan cara lain untuk tengah malam; ketik menit kerja; pembulatan 15 menit; ketik jam keluar dibulatkan ke bawah (FLOOR); lembur dengan IF dan LET; pilihan MAX vs IF; perbaiki `MROUND(C2:C11;15)` (15 = 15 hari); GROUPBY rata-rata jam per orang; susun HOUR jam penuh; lab bebas; ringkasan.

## Tes

- Rumus acuan proyek kedua bahasa di `RUMUS_PROYEK`; data kartu sama dengan lembar Data.
- Pelajaran masuk `UJI` di `scripts/buat_daftar_uji.py`.

## Kriteria selesai

- [x] Pelajaran tampil di `/en/` dan `/id/` sebagai pelajaran ke-4 Tanggal & waktu.
- [x] Rumus acuan keempat soal dihitung mesin sama dengan kunci di kedua bahasa.
- [x] Semua tes lulus; dicek di browser.
- [ ] Belum diuji dengan file Excel 365 sungguhan; sudah masuk `docs/uji-excel.md`.
