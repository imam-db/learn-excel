# Spesifikasi: pelajaran VSTACK, HSTACK & CHOOSECOLS

> Status: selesai — 2026-12-09. Induk: [format-kartu.md](format-kartu.md), [i18n.md](i18n.md).

## Tujuan

Pekerja kantor sering menyalin-tempel data dari beberapa cabang atau bulan menjadi satu tabel, lalu menyusun ulang kolomnya. Salinan seperti itu tidak ikut berubah saat sumbernya berubah. Pelajaran ini mengajarkan cara Excel 365:

- **VSTACK**: menumpuk beberapa tabel ke bawah menjadi satu daftar yang hidup;
- **CHOOSECOLS**: memilih dan mengurutkan ulang kolom, mis. supaya urutan kolom dua sumber sama sebelum ditumpuk;
- **HSTACK**: menyusun kolom berdampingan;
- **TAKE / DROP**: mengambil atau membuang baris, mis. baris judul;
- hasil tumpukan dipakai lagi oleh FILTER, SORT, dan TAKE.

Prasyarat versi di kartu: VSTACK, HSTACK, CHOOSECOLS, TAKE, DROP ada di Excel 365, Excel 2024, dan Excel for the web (tidak ada di Excel 2021).

## Penempatan

Pelajaran ke-6 modul **Dynamic arrays**, setelah SEQUENCE. Label "Lesson n of 5" di lima pelajaran lain modul ini menjadi "of 6". Pengguna yang sudah menamatkan modul ini baru dihitung tamat lagi setelah lulus pelajaran baru (peristiwa `modul_selesai` yang sudah tercatat tidak berubah).

| | Nilai |
| --- | --- |
| Folder | `content/modul-dynamic-arrays/06-vstack/<en|id>/` |
| Slug/ID pelajaran | `vstack` (ID progres: `dynamic-arrays/vstack`) |
| Skrip | `scripts/buat_soal_vstack.py` |

## Data

Dua ekspor penjualan cabang berdampingan di satu lembar, dipisah satu kolom kosong:

- cabang pertama di `A1:C6`: Rep, Product, Units (Indonesia: Sales, Produk, Unit);
- cabang kedua di `E1:G6` dengan urutan kolom **berbeda**: Product, Rep, Units.

Urutan yang berbeda itu sengaja: menumpuk langsung menghasilkan kolom yang tercampur, dan CHOOSECOLS memperbaikinya. Di Excel sungguhan sumbernya biasanya ada di lembar terpisah (`VSTACK(Jan!A2:C6, Feb!A2:C6)`); kartu menjelaskan itu, tetapi latihan memakai satu lembar supaya lembar mini cukup satu. Format kartu tidak perlu diubah: kolom kosong di tengah data sudah didukung (sel `null`).

## Proyek (4 soal, urutan tetap setelah terbit, ADR 0012)

| Soal | Tugas | Rumus acuan (en) | `wajib_fungsi` |
| --- | --- | --- | --- |
| 1 | Gabungkan kedua cabang menjadi satu daftar Rep, Product, Units | `=VSTACK(A2:C6,CHOOSECOLS(E2:G6,2,1,3))` | VSTACK, CHOOSECOLS |
| 2 | Hanya baris Coffee dari kedua cabang | `=FILTER(VSTACK(A2:C6,CHOOSECOLS(E2:G6,2,1,3)),VSTACK(B2:B6,E2:E6)="Coffee")` | VSTACK, FILTER |
| 3 | Tiga penjualan terbesar dari kedua cabang | `=TAKE(SORT(VSTACK(A2:C6,CHOOSECOLS(E2:G6,2,1,3)),3,-1),3)` | VSTACK, TAKE |
| 4 | Rep dan Units saja dari kedua cabang | `=HSTACK(VSTACK(A2:A6,F2:F6),VSTACK(C2:C6,G2:G6))` | HSTACK, VSTACK |

## Kartu

16 kartu, struktur sama di kedua bahasa: kasus, tebakan, sintaks VSTACK, langkah menumpuk (termasuk kolom yang tercampur), sintaks CHOOSECOLS, langkah CHOOSECOLS, ketik gabungan, perbaiki (VSTACK dengan lebar berbeda menghasilkan `#N/A`), baris judul dengan DROP, HSTACK, ketik HSTACK, susun, hasil tumpukan dipakai FILTER/SORT/TAKE, ketik, lab bebas, ringkasan.

## Mesin rumus

Tidak ada fungsi baru: VSTACK, HSTACK (mengisi `#N/A` bila ukuran berbeda), CHOOSECOLS, TAKE, DROP sudah ada.

## Tes

- Rumus acuan proyek kedua bahasa di `RUMUS_PROYEK`, divalidasi mesin terhadap `kunci.yaml`.
- Struktur sama antarbahasa; data kartu sama dengan lembar Data.
- Referensi fungsi VSTACK, HSTACK, CHOOSECOLS, TAKE, DROP menaut ke pelajaran ini.

## Kriteria selesai

- [x] Pelajaran tampil di `/en/` dan `/id/` sebagai pelajaran ke-6 Dynamic arrays, kartu bisa dikerjakan sampai selesai.
- [x] Rumus acuan keempat soal dihitung mesin sama dengan kunci di kedua bahasa.
- [x] Semua tes lulus; dicek di browser.
- [ ] Belum diuji dengan file Excel 365 sungguhan; dicatat di roadmap sampai pemilik mengujinya.
