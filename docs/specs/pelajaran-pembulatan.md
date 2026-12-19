# Spesifikasi: modul Angka & keuangan, pelajaran Pembulatan & angka

> Status: selesai — 2026-12-19 (belum diuji di Excel 365). Induk: [format-kartu.md](format-kartu.md), [ADR 0012](../adr/0012-kunci-progres-soal-menurut-urutan.md) (urutan soal tetap).

## Tujuan

Faktur, harga jual, dan jumlah kiriman sering meleset satu rupiah atau satu dus karena pembulatan yang salah: total baris tidak dibulatkan, jumlah dibulatkan setelah ditotal sehingga tidak cocok dengan baris faktur, atau `ROUND` dipakai padahal barang harus dibulatkan ke atas. Peserta belajar:

- persen adalah pecahan (7,5% = 0,075), dan harga setelah diskon `harga*(1-diskon)`;
- **format angka tidak membulatkan nilai**: sel yang tampil `Rp303.678` bisa berisi 303.677,5, dan totalnya ikut nilai aslinya;
- `ROUND`, `ROUNDUP`, `ROUNDDOWN` dengan digit positif, nol, dan negatif (ke ratusan, ribuan);
- `CEILING` dan `FLOOR` untuk kelipatan (Rp500, $0.05), `MROUND` ke kelipatan terdekat;
- `INT` vs `TRUNC` untuk angka negatif;
- urutan yang benar untuk faktur: **bulatkan per baris, baru jumlahkan** (`SUM(ROUND(…))`).

Prasyarat versi: semua fungsi ada di semua versi Excel; rumus array tanpa Ctrl+Shift+Enter butuh Excel 365/2021.

## Penempatan

Modul baru **Angka & keuangan / Numbers & money** (modul ke-6, setelah Tanggal & waktu), pelajaran ke-1.

| | Nilai |
| --- | --- |
| Folder modul | `content/modul-angka-keuangan/` (slug `numbers-money`, id `angka-keuangan`) |
| Folder pelajaran | `01-pembulatan/<en|id>/` |
| Slug pelajaran | `rounding` (ID progres: `angka-keuangan/rounding`) |
| Skrip | `scripts/buat_soal_pembulatan.py` |

## Data

Pesanan toko, 8 baris (`A1:E9`, `format: {D: persen}`): Item/Barang, Qty/Jumlah, Unit price/Harga satuan, Discount/Diskon (0–15%), Per box/Isi per dus (6, 12, 24). Versi Indonesia memakai rupiah dan dibulatkan ke rupiah penuh; versi Inggris memakai dolar dan dibulatkan ke sen.

Angka dipilih supaya:

- tidak ada nilai yang tepat di ,5 setelah dikali (pembulatan Excel dan Python tidak bisa berbeda);
- `SUM(ROUND(…))` berbeda satu sen/rupiah dari `ROUND(SUM(…))` di kedua bahasa;
- tepat satu baris pas satu dus utuh, sisanya ada sisa dus.

## Proyek (4 soal, urutan tetap setelah terbit)

| Soal | Tugas | Rumus acuan (en) | `wajib_fungsi` |
| --- | --- | --- | --- |
| 1 | Total per baris, dibulatkan ke sen/rupiah | `=ROUND(B2:B9*C2:C9*(1-D2:D9),2)` (id: digit 0) | ROUND |
| 2 | Harga rak: harga setelah diskon dibulatkan ke atas ke kelipatan $0.05 / Rp500 | `=CEILING(C2:C9*(1-D2:D9),0.05)` (id: 500) | CEILING |
| 3 | Jumlah dus (sisa sebagian tetap satu dus) | `=ROUNDUP(B2:B9/E2:E9,0)` | ROUNDUP |
| 4 | Total faktur: jumlah total baris yang sudah dibulatkan | `=SUM(ROUND(B2:B9*C2:C9*(1-D2:D9),2))` | SUM, ROUND |

- Toleransi penilaian 0,001 (bawaan 0,01), supaya selisih satu sen terdeteksi. Opsi `toleransi` per soal ditambahkan ke `scripts/soal_umum.py`; pelajaran lama tetap 0,01.
- Sel jawaban versi en berformat `0.00`, versi id `#,##0`.
- `CEILING.MATH` juga diterima di soal 2 secara nilai, tetapi `wajib_fungsi` meminta CEILING; teks rumus `CEILING.MATH(` memuat `CEILING`, jadi lulus.

## Mesin rumus

- Baru: `ROUNDUP`, `ROUNDDOWN`, `TRUNC`, `CEILING` (perilaku Excel: menjauhi/mendekati nol; `CEILING` angka negatif dengan kelipatan positif dibulatkan mendekati nol; angka positif dengan kelipatan negatif `#NUM!`).
- `ROUND` dan fungsi pembulatan meneruskan format kolom (mis. tanggal tetap tanggal).
- Format tampilan kolom baru `persen` (`0,075` tampil `7,5%`) di mesin dan `NUMBER_FORMAT` (`0.0%`).

## Kartu

15 kartu: kasus faktur yang selisih satu rupiah; persen adalah pecahan; harga setelah diskon; format bukan pembulatan (tebak total); ROUND dengan digit 2/0/-3; ketik harga setelah diskon ke ratusan / 10 sen; ROUNDUP/ROUNDDOWN; pilihan jumlah dus dodol (ROUNDUP vs ROUND vs INT); CEILING/FLOOR/MROUND ke kelipatan; ketik harga grosir (FLOOR ke Rp1.000 / $0.25); INT vs TRUNC untuk negatif; perbaiki `ROUND(SUM(…))` di faktur; susun potongan rupiah dibulatkan ke bawah (ROUNDDOWN); lab bebas; ringkasan.

## Tes

- Rumus acuan proyek kedua bahasa di `RUMUS_PROYEK`; data kartu sama dengan lembar Data.
- `tests/test_penilai.py`: soal 4 lulus dengan nilai `SUM(ROUND(…))` dan gagal dengan `ROUND(SUM(…))` di kedua bahasa.
- Kasus mesin untuk fungsi baru (angka negatif, digit negatif, galat biner seperti `ROUNDUP(0.1+0.2,1)`).
- Pelajaran masuk `UJI` di `scripts/buat_daftar_uji.py`.

## Kriteria selesai

- [x] Modul dan pelajaran tampil di `/en/` dan `/id/`.
- [x] Rumus acuan keempat soal dihitung mesin sama dengan kunci di kedua bahasa.
- [x] Semua tes lulus; dicek di browser.
- [ ] Belum diuji dengan file Excel 365 sungguhan; sudah masuk `docs/uji-excel.md`.

Referensi baru: ROUND, ROUNDUP, ROUNDDOWN, CEILING, INT, TRUNC (kategori Matematika).
