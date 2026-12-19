# Spesifikasi: pelajaran Persen & pertumbuhan

> Status: selesai — 2026-12-19 (belum diuji di Excel 365). Induk: [pelajaran-pembulatan.md](pelajaran-pembulatan.md) (modul Angka & keuangan), [format-kartu.md](format-kartu.md), [ADR 0012](../adr/0012-kunci-progres-soal-menurut-urutan.md).

## Tujuan

Laporan penjualan bulanan penuh persen yang sering salah: pertumbuhan dibagi angka yang baru, porsi yang tidak berjumlah 100% karena `$` terlupa, `#DIV/0!` untuk cabang baru, dan PPN yang dihitung `harga × 11%` padahal harganya sudah termasuk PPN. Peserta belajar:

- pertumbuhan = baru ÷ lama − 1, selalu dari nilai lama; turun 20% lalu naik 20% tidak kembali ke awal;
- porsi = nilai ÷ SUM(semua); dengan rentang yang tumpah tidak perlu `$`;
- capaian target = realisasi ÷ target, dan memilih yang ≥ 100% dengan FILTER;
- kekurangan dari target per baris dengan IF;
- menaikkan dengan persen: `nilai*(1+5%)`;
- harga **termasuk** pajak: dasar = harga ÷ (1 + tarif), pajak = harga − dasar;
- IFERROR untuk pembagian dengan nol (cabang baru).

Prasyarat versi: FILTER, HSTACK, SORTBY butuh Excel 365 (HSTACK juga Excel 2024); fungsi lain ada di semua versi.

## Penempatan

Pelajaran ke-2 modul **Angka & keuangan / Numbers & money**.

| | Nilai |
| --- | --- |
| Folder | `content/modul-angka-keuangan/02-persen/<en|id>/` |
| Slug pelajaran | `percentages` (ID progres: `angka-keuangan/percentages`) |
| Skrip | `scripts/buat_soal_persen.py` |

## Data

Penjualan 8 cabang (`A1:D9`): Branch/Cabang, Last month/Bulan lalu, This month/Bulan ini (sudah termasuk pajak), Target. Versi id: kota di Indonesia, rupiah, PPN 11%. Versi en: kota di berbagai negara, dolar, pajak penjualan 10%.

- Satu cabang baru buka bulan ini (bulan lalu 0): pertumbuhannya `#DIV/0!` tanpa IFERROR.
- Dua cabang turun, empat cabang mencapai target.
- Pajak per cabang tidak ada yang tepat di ,5 sebelum dibulatkan.

## Proyek (4 soal, urutan tetap setelah terbit)

| Soal | Tugas | Rumus acuan (en) | `wajib_fungsi` | Format sel jawaban |
| --- | --- | --- | --- | --- |
| 1 | Pertumbuhan dari bulan lalu; cabang baru menampilkan "New"/"Baru" | `=IFERROR(C2:C9/B2:B9-1,"New")` | IFERROR | persen |
| 2 | Porsi dari total penjualan bulan ini | `=C2:C9/SUM(C2:C9)` | SUM | persen |
| 3 | Cabang yang mencapai target + capaiannya | `=FILTER(HSTACK(A2:A9,C2:C9/D2:D9),C2:C9>=D2:D9)` | FILTER | kolom 2 persen |
| 4 | Pajak di dalam penjualan, dibulatkan ke sen/rupiah | `=ROUND(C2:C9-C2:C9/(1+10%),2)` (id: 11%, digit 0) | ROUND | en `0.00`, id `#,##0` |

- Toleransi 0,0001 untuk soal persen (0,01%), 0,001 untuk soal pajak. `pajak = harga × tarif` (cara yang salah) berbeda jauh dan ditolak.
- Format sel jawaban `persen` (`0.0%`) memakai format yang ditambahkan di pelajaran Pembulatan.
- Rumus di versi id tidak memakai angka desimal (`1,11`): mesin membaca koma sebagai pemisah argumen, jadi tarif ditulis `11%`.

## Kartu

16 kartu: kasus laporan bulanan; tebak persen kenaikan 200 → 250; rumus pertumbuhan; turun lalu naik 20%; porsi tanpa `$`; ketik porsi target; capaian target; ketik kekurangan dari target dengan IF; menaikkan dengan persen; harga termasuk PPN; pilihan PPN di dalam 111.000 / 110.00; perbaiki `C2:C9*11%`; IFERROR untuk cabang baru; susun peringkat porsi dengan SORTBY; lab bebas; ringkasan.

## Tes

- Rumus acuan proyek kedua bahasa di `RUMUS_PROYEK`; data kartu sama dengan lembar Data.
- `tests/test_penilai.py`: soal 4 menolak `C2:C9*11%` (atau 10%).
- Pelajaran masuk `UJI` di `scripts/buat_daftar_uji.py`.

## Kriteria selesai

- [x] Pelajaran tampil di `/en/` dan `/id/` sebagai pelajaran ke-2 Angka & keuangan.
- [x] Rumus acuan keempat soal dihitung mesin sama dengan kunci di kedua bahasa.
- [x] Semua tes lulus; dicek di browser.
- [ ] Belum diuji dengan file Excel 365 sungguhan; sudah masuk `docs/uji-excel.md`.

## Mesin rumus (ditemukan saat dikerjakan)

Sebelumnya `C2:C9/B2:B9` menggagalkan seluruh rumus bila satu pembagi 0, sehingga `IFERROR(…;"Baru")` mengganti **semua** baris. Sekarang, seperti Excel, galat operator pada hasil lebih dari satu sel tinggal di sel itu (`#DIV/0!` di baris Medan saja) dan IFERROR hanya mengganti sel itu. Rumus satu sel tetap galat seperti biasa. `SUM` atas rentang yang memuat sel galat kini ikut galat (sebelumnya sel galat dilewati).
