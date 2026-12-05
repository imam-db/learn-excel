# Rencana Produk — Platform Belajar Excel 365

> Nama kerja: **Belajar Excel 365** (nama final belum diputuskan).
> Status: draf 1 — 2026-12-05.

## 1. Masalah

- Mayoritas kursus Excel bersifat "versi-netral": masih mengajarkan VLOOKUP, rumus array lama (Ctrl+Shift+Enter), dan pivot klasik, padahal pengguna kantor di Indonesia makin banyak memakai **Microsoft 365**.
- Materi fitur khas 365 (dynamic arrays, XLOOKUP, LET/LAMBDA, Power Query, Python in Excel, Copilot) tersedia, tetapi tercecer, kebanyakan berbahasa Inggris, dan berupa video pasif tanpa latihan yang dinilai.
- Belajar Excel efektif lewat **praktik dengan umpan balik**, bukan menonton.

## 2. Visi

Tempat termudah bagi pekerja Indonesia untuk **menguasai cara kerja Excel 365 yang modern** lewat latihan singkat yang dinilai otomatis, dengan kasus kerja nyata Indonesia.

## 3. Target pengguna (persona)

| Persona | Kebutuhan | Pintu masuk |
| --- | --- | --- |
| **Staf admin / kantor** | Rapikan data, lookup, laporan rutin lebih cepat | Modul Dasar 365 + XLOOKUP |
| **Keuangan / akuntansi** | Rekap, rekonsiliasi, laporan bulanan | Dynamic arrays, GROUPBY/PIVOTBY, Power Query |
| **Analis data pemula** | Bersihkan dan analisis data | Power Query, FILTER/SORT/UNIQUE, Python in Excel |
| **HR** | Data karyawan, absensi, gaji | Validasi data, lookup, fungsi tanggal |
| **Mahasiswa / pencari kerja** | Bekal kerja + sertifikat | Jalur dasar + proyek akhir |
| **Perusahaan (B2B)** | Pelatihan massal karyawan | Kelas tim + laporan progres |

## 4. Posisi di pasar

| Platform | Kekuatan | Celah yang kita isi |
| --- | --- | --- |
| Microsoft Learn / Support | Resmi, gratis, terbaru | Tidak berbentuk kurikulum, tanpa latihan dinilai |
| Exceljet | Referensi fungsi terbaik | Bukan jalur belajar, bahasa Inggris |
| Udemy / Coursera / LinkedIn Learning | Video lengkap, sertifikat | Pasif, banyak yang usang, tidak fokus 365 |
| YouTube (kreator global & lokal) | Gratis, banyak trik 365 | Tercecer, tanpa urutan & umpan balik |
| GoSkills, Excel Campus, Chandoo | Kurikulum rapi | Berbayar dolar, bahasa Inggris |
| Platform lokal (MySkill, Skill Academy, Dibimbing, dll.) | Bahasa Indonesia, murah | Mayoritas video & materi dasar, minim fitur 365 |

> Catatan: tabel ini disusun dari pengetahuan umum, **belum riset terbaru**. Harga dan fitur pesaing perlu dicek ulang sebelum dipakai untuk keputusan bisnis.

**Pernyataan posisi:** satu-satunya platform berbahasa Indonesia yang **fokus Excel 365** dengan **latihan interaktif yang dinilai otomatis**.

## 5. Pembeda utama

1. **Fokus 365** — tiap pelajaran memakai cara modern; cara lama hanya dibahas di modul migrasi.
2. **Latihan dinilai otomatis** — tiap pelajaran diakhiri tantangan; jawaban diperiksa (hasil + rumus).
3. **Kasus Indonesia** — penjualan toko, stok gudang, gaji & PPh 21, absensi, laporan keuangan UMKM.
4. **Modul "Migrasi ke 365"** — VLOOKUP → XLOOKUP, rumus CSE → dynamic array, copy-paste → Power Query.
5. **Jalur per peran** — bukan hanya Dasar/Menengah/Mahir.

## 6. Kurikulum (garis besar)

| Level | Modul | Contoh topik |
| --- | --- | --- |
| Fondasi | Lingkungan 365 | Excel for the web vs desktop, AutoSave, co-authoring, version history, Table |
| Fondasi | Rumus modern | Referensi, Table structured references, `XLOOKUP`, `IFS`, `TEXTJOIN` |
| Inti | Dynamic arrays | Spill & `#`, `FILTER`, `SORT`, `SORTBY`, `UNIQUE`, `SEQUENCE` |
| Inti | Olah teks & susun data | `TEXTSPLIT`, `TEXTBEFORE/AFTER`, `VSTACK`, `HSTACK`, `TAKE`, `DROP`, `CHOOSECOLS` |
| Inti | Ringkas data | `GROUPBY`, `PIVOTBY`, PivotTable, slicer |
| Lanjut | Rumus tingkat lanjut | `LET`, `LAMBDA`, Name Manager, `MAP`/`REDUCE`/`SCAN`, `REGEX*` |
| Lanjut | Power Query | Impor, bersihkan, merge, append, unpivot, refresh |
| Lanjut | Otomasi & AI | Office Scripts, Python in Excel, Copilot di Excel |
| Khusus | Migrasi ke 365 | Mengganti pola lama dengan cara 365 |

Ketersediaan beberapa fungsi bergantung pada kanal update Microsoft 365. Tiap pelajaran mencantumkan prasyarat versi.

## 7. Model bisnis (hipotesis)

| Paket | Isi | Catatan |
| --- | --- | --- |
| **Gratis** | Modul Fondasi, referensi fungsi, cheat sheet | Mesin SEO & akuisisi |
| **Pro (langganan bulanan/tahunan)** | Semua modul, latihan tak terbatas, sertifikat | Harga diuji saat validasi |
| **Tim / B2B** | Kelas perusahaan, dasbor progres, materi khusus | Pendapatan terbesar jangka menengah |

## 8. Metrik keberhasilan

- **Aktivasi:** % pendaftar yang menyelesaikan latihan pertama.
- **Penyelesaian:** % pengguna yang menuntaskan 1 modul.
- **Retensi:** pengguna aktif mingguan, minggu ke-4.
- **Konversi:** gratis → Pro.
- **SEO:** kunjungan organik ke halaman referensi fungsi.

## 9. Tahapan

Lihat [roadmap.md](roadmap.md). Rincian teknis MVP: [specs/mvp.md](specs/mvp.md).

## 10. Risiko

| Risiko | Mitigasi |
| --- | --- |
| Penilai otomatis salah menilai (rumus benar dianggap salah) | Nilai **hasil** dulu, rumus sebagai petunjuk; uji tiap soal dengan beberapa jawaban benar |
| Fitur 365 berubah cepat | Tiap pelajaran punya tanggal tinjau; pantau changelog Microsoft 365 |
| Pengguna tidak punya lisensi 365 | Arahkan ke Excel for the web gratis (akun Microsoft) untuk latihan |
| Merek dagang "Excel"/"Microsoft" | Jangan memakai logo/tampilan Microsoft; nama produk tidak mengesankan resmi |
