# Spesifikasi: modul Tanggal & waktu

> Status: disetujui pemilik — 2026-12-11 (fondasi teknis dan keempat pelajaran selesai; belum diuji di Excel 365). Diusulkan 2026-12-09. Induk: [format-kartu.md](format-kartu.md), [i18n.md](i18n.md). Keputusan data: [ADR 0015](../adr/0015-tanggal-sebagai-nomor-seri-excel.md).

## Tujuan

Tanggal dan jam ada di hampir semua data kantor: tanggal faktur, jatuh tempo, masa kontrak, jam masuk dan keluar, hari kerja. Kesalahan yang sering terjadi:

- tanggal tersimpan sebagai teks, sehingga tidak bisa dihitung;
- jatuh tempo dihitung manual dengan kalender;
- hari libur terlewat;
- lembur salah karena jam melewati tengah malam.

Modul ini mengajarkan tanggal dengan **cara Excel 365**: tanggal adalah angka yang bisa dihitung, deret tanggal dibuat dengan SEQUENCE/EDATE yang tumpah, penyaringan per periode dengan FILTER, dan ringkasan per bulan dengan GROUPBY. Fungsi tanggal klasik (DATE, EOMONTH, NETWORKDAYS) tetap dipakai, karena di Excel 365 pun belum ada penggantinya.

Prasyarat versi: semua fungsi tanggal tersedia di semua versi. Yang khas 365 (SEQUENCE, FILTER, GROUPBY, LET) disebut prasyaratnya di kartu yang memakainya.

## Penempatan

Modul baru ke-5, setelah Rumus lanjutan.

| | Nilai |
| --- | --- |
| ID modul | `tanggal-waktu` |
| Slug | `dates-times` |
| Judul | en "Dates & times", id "Tanggal & waktu" |
| Folder | `content/modul-tanggal-waktu/` |

Modul baru ditambahkan ke `test_modul_selesai_setelah_semua_proyek`, peta jalur beranda, dan `/learn`.

## Pelajaran (4)

Setiap pelajaran mengikuti format yang sudah ada: ±15 kartu dan proyek 4 soal. Kasus kerja mengikuti bahasa: perusahaan global di versi Inggris, kantor Indonesia di versi Indonesia (hari libur nasional, gaji bulanan, lembur).

### 1. Tanggal adalah angka (`date-basics`, folder `01-dasar`)

Selesai; rincian dan proyek final di [pelajaran-tanggal-dasar.md](pelajaran-tanggal-dasar.md) (proyek berbeda dari draf di bawah).

- Nomor seri, dan kenapa `=B2+30` adalah tanggal 30 hari kemudian.
- DATE, YEAR, MONTH, DAY.
- Selisih hari dengan `-`; DATEDIF hanya disebut.
- TODAY, dicontohkan di kartu saja.
- Tanggal yang tersimpan sebagai teks: DATEVALUE dan cara mengenalinya (rata kiri, `ISNUMBER`).
- Data: faktur (nomor, pelanggan, tanggal faktur, termin hari) dan sel "Tanggal laporan".
- Proyek (draf):
  1. Jatuh tempo: `=C2:C9+D2:D9`.
  2. Umur faktur per tanggal laporan, dalam hari.
  3. Bulan faktur (angka).
  4. Tanggal dari kolom tahun/bulan/hari terpisah dengan DATE.

### 2. Akhir bulan dan deret tanggal (`eomonth`, folder `02-eomonth`)

Selesai; rincian dan proyek final di [pelajaran-eomonth.md](pelajaran-eomonth.md).

- EOMONTH dan EDATE.
- Awal bulan: `EOMONTH(d,-1)+1`.
- Jadwal 12 bulan dengan `EDATE(mulai, SEQUENCE(12,,0))`.
- Deret tanggal harian dengan `SEQUENCE(n,,mulai)`.
- FILTER per rentang tanggal.
- Data: kontrak sewa (mulai, durasi bulan, biaya per bulan).
- Proyek (draf):
  1. Tanggal akhir kontrak.
  2. Akhir bulan tanggal mulai.
  3. Jadwal tagihan 12 bulan untuk satu kontrak (tumpah).
  4. Kontrak yang berakhir dalam kuartal tertentu, dengan FILTER.

### 3. Hari kerja dan hari libur (`workday`, folder `03-workday`)

Selesai; rincian dan proyek final di [pelajaran-workday.md](pelajaran-workday.md) (libur id: libur nasional 2026 sungguhan, bukan fiktif).

- WORKDAY, NETWORKDAYS, dan versi `.INTL` (kode akhir pekan, mis. hanya Minggu libur).
- Daftar hari libur sebagai rentang.
- WEEKDAY.
- Menandai akhir pekan dengan FILTER/WEEKDAY.
- Data: tiket layanan (tanggal masuk, SLA hari kerja) dan daftar hari libur:
  - versi id: hari libur nasional fiktif-tetapi-wajar untuk satu tahun, cukup ditulis "libur nasional";
  - versi en: "public holidays".
- Proyek (draf):
  1. Batas SLA dengan WORKDAY dan hari libur.
  2. Hari kerja antara masuk dan selesai.
  3. Hari kerja dengan pola 6 hari kerja (NETWORKDAYS.INTL).
  4. Nama hari masuk dalam bentuk nomor (WEEKDAY dengan `return_type` 2).

### 4. Jam dan durasi (`time`, folder `04-jam`)

Selesai; rincian dan proyek final di [pelajaran-jam.md](pelajaran-jam.md). Soal 1 menjadi lama shift sebagai jam; jam desimal memakai format jawaban baru `desimal`.

- Jam sebagai pecahan hari; TIME, HOUR, MINUTE.
- Durasi kerja `(keluar-masuk)*24`.
- Shift melewati tengah malam: `MOD(keluar-masuk,1)`.
- Pembulatan ke 15 menit: `MROUND` atau `FLOOR`.
- Total jam per orang dengan GROUPBY.
- Data: absensi (nama, tanggal, jam masuk, jam keluar).
- Proyek (draf):
  1. Jam kerja per hari dalam desimal.
  2. Dengan shift malam.
  3. Lembur di atas 8 jam.
  4. Total jam per orang (GROUPBY).

TEXT untuk memformat tanggal (`"mmm yyyy"`) hanya diajarkan di kartu, tidak dinilai di proyek. Alasannya ada di Keputusan nomor 2.

## Fondasi teknis (dikerjakan sebelum pelajaran 1)

Mengikuti ADR 0015.

### Data dan konten

- `kartu.yaml`:
  - tanggal ditulis ISO (`2026-01-15`), jam ditulis sebagai teks `"08:30"`;
  - kunci baru `format: {B: tanggal, C: jam}` per kolom data, dan didokumentasikan di `format-kartu.md`.
- `app/konten.py` mengubah `date`/jam menjadi nomor seri sebelum `kartu_json`, lalu mengirim `format`.
- `scripts/soal_umum.py`:
  - opsi kolom tanggal/jam per lembar Data;
  - sel ditulis sebagai `date`/`time` dengan `number_format` sesuai bahasa;
  - `hasil` di kunci boleh berisi `date`, yang ditulis ISO di `kunci.yaml`.

### Penilai

- `grader/penilai.py`: `_norm` mengubah `datetime`/`date`/`time` ke nomor seri. Kunci ISO dibaca sebagai tanggal.
- Toleransi tetap berlaku: jam memakai toleransi ±1 detik (1/86400), supaya hasil `MOD` atau pembulatan yang berbeda di digit terakhir tetap lolos.

### Mesin rumus

- **Fungsi baru:**
  - DATE, YEAR, MONTH, DAY, TODAY, NOW, DATEVALUE;
  - EOMONTH, EDATE;
  - WORKDAY, NETWORKDAYS, WORKDAY.INTL, NETWORKDAYS.INTL (kode akhir pekan 1–7, 11–17, dan teks `"0000011"`);
  - WEEKDAY (`return_type` 1, 2, 3, 11–17);
  - TIME, HOUR, MINUTE, SECOND, MOD (bila belum ada), MROUND, FLOOR (bila belum ada), ISNUMBER (bila belum ada);
  - TEXT untuk kode tanggal dasar (`d dd ddd dddd m mm mmm mmmm yy yyyy h hh mm ss AM/PM`).
- **Nama berisi titik** (`WORKDAY.INTL`): tokenizer sudah menerima `.` dalam nama. Perlu dicek bahwa `fungsiDipakai` dan `wajib_fungsi` di penilai memperlakukannya utuh.
- **Kalender:**
  - sistem 1900, termasuk 29-2-1900 fiktif (seri 60);
  - seri < 1 → `#NUM!`;
  - konversi dilakukan di UTC agar tidak terpengaruh zona waktu browser.
- **Tebakan format hasil** (satu format untuk seluruh hasil tumpah; disimpan di `res.fmt`):
  - fungsi penghasil tanggal (DATE, EDATE, EOMONTH, WORKDAY, DATEVALUE, …) → `tanggal`, TIME → `jam`; YEAR → `polos` (2026, tanpa pemisah ribuan);
  - rujukan sel membawa format kolom data (`grid.fmtKolom`) atau area spill sebelumnya, bila semua sel angkanya berformat sama;
  - operator `+`/`-`: `tanggal ± angka` = tanggal, `tanggal - tanggal` = angka (hari), `jam - jam` = jam, `tanggal + jam` = `tanggal_jam`; `*` dan `/` menghapus format;
  - fungsi yang meneruskan nilai argumen meneruskan formatnya (`TERUS_FORMAT`): SORT, SORTBY, FILTER, UNIQUE, TAKE, DROP, CHOOSECOLS, CHOOSEROWS, INDEX, TRANSPOSE, XLOOKUP, VLOOKUP, IF, IFERROR, IFNA, MIN, MAX, VSTACK, HSTACK, SWITCH, IFS, SEQUENCE (argumen awal), MOD, MROUND, FLOOR;
  - selain itu angka.
- **Tampilan per bahasa:**
  - id: `15/01/2026`, jam `08:30`;
  - en: `15-Jan-2026`, jam `08:30`.
  - Lembar latihan tidak meniru pengaturan regional pengguna. Formatnya cukup jelas dan konsisten.
- Teks tanggal di rumus: Excel mengubah teks tanggal menjadi angka hanya dalam operasi hitung (`="2026-01-31"-B2` = 16). Perbandingan **tidak** mengubahnya: `=B2>"2026-01-31"` membandingkan angka dengan teks, dan angka selalu lebih kecil dari teks. Mesin mengikuti ini: operasi hitung menerima teks ISO (`2026-01-31`, `08:30`); perbandingan tidak. Di kartu, ajarkan `DATE(2026;1;31)`.

### Tes

- Kasus mesin per fungsi, termasuk:
  - batas bulan (31 Jan + 1 bulan = 28/29 Feb);
  - tahun kabisat;
  - seri 60;
  - akhir pekan `.INTL`;
  - hari libur yang jatuh di akhir pekan;
  - jam melewati tengah malam;
  - tebakan format.
- `test_data_kartu_sama_dengan_file_soal` membandingkan dalam nomor seri.
- Tes penilai: jawaban berformat tanggal, berformat angka, dan teks tanggal (gagal, dengan pesan yang menjelaskan tanggal-sebagai-teks).
- Pelajaran masuk `UJI` di `scripts/buat_daftar_uji.py`.

## Urutan kerja

1. Fondasi teknis (data, penilai, mesin, tes). Setelah itu ADR 0015 menjadi "Diterima".
2. Pelajaran 1, lalu 2, 3, 4. Satu commit dan deploy per pelajaran, seperti modul lain.
3. Daftar uji Excel diperbarui per pelajaran.

Perkiraan: fondasi sebesar satu pelajaran (mesin + penilai), lalu empat pelajaran. Model: fondasi dan spesifikasi per pelajaran memakai Opus, konten dan terjemahan memakai Sonnet.

## Keputusan (disetujui pemilik 2026-12-11)

1. **Format tampilan di lembar latihan:** tetap, tidak mengikuti regional browser. id `15/01/2026`, en `15-Jan-2026`, jam `hh:mm` di kedua bahasa. Format yang sama dipakai di `soal.xlsx` (`grader/tanggal.py`, `NUMBER_FORMAT`).
2. **TEXT tidak dinilai di proyek** untuk sementara, karena kode format tanggal pada TEXT bisa bergantung pada bahasa/regional Excel. TEXT tetap diajarkan di kartu. Ditinjau lagi setelah diuji di Excel 365 berbahasa Indonesia.
3. **Hari libur versi Indonesia:** libur nasional tahun nyata yang sudah lewat, dengan catatan "contoh; perbarui untuk tahun berjalan".
4. **Urutan modul:** "Tanggal & waktu" menjadi modul ke-5, setelah Rumus lanjutan.

## Kriteria selesai

- [x] ADR 0015 diterima, dan fondasi teknis lulus tes (mesin, penilai, data kartu).
- [ ] Empat pelajaran tampil di `/en/` dan `/id/` dengan proyek 4 soal masing-masing.
- [ ] Rumus acuan proyek dihitung mesin sama dengan kunci di kedua bahasa.
- [ ] Semua tes lulus; dicek di browser.
- [ ] Masuk `docs/uji-excel.md`; diuji pemilik di Excel 365, termasuk format tanggal di Excel berbahasa Indonesia.
