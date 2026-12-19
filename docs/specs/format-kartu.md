# Spesifikasi: Pelajaran format kartu interaktif beranimasi

> Status: dikerjakan — 2026-12-05. Keputusan: [ADR 0005](../adr/0005-pelajaran-format-kartu-interaktif.md). Menggantikan `pelajaran.md` di [web-mvp.md](web-mvp.md).

## Tujuan

Pelajaran terasa seperti Brilliant: satu kartu per layar, langsung mencoba, umpan balik instan, dan cara kerja rumus diperagakan langkah demi langkah dengan animasi. Pelajaran ditutup proyek di Excel asli.

## Struktur file

```
content/<modul>/<pelajaran>/<bahasa>/   # en/ atau id/ (docs/specs/i18n.md)
  kartu.yaml   # isi pelajaran (menggantikan pelajaran.md)
  soal.xlsx    # proyek penutup
  kunci.yaml   # kunci proyek
```

Tiap versi bahasa berdiri sendiri: data contoh dan teks boleh berbeda, tetapi struktur (jenis kartu, urutan soal, sel, `wajib_fungsi`) harus sama. `soal.xlsx` dan `kunci.yaml` dibuat skrip di `scripts/` lewat `jalankan(...)` di `soal_umum.py`, dengan opsi `--bahasa en|id|semua`.

### `kartu.yaml`

```yaml
judul: "FILTER: ambil data yang memenuhi syarat"
modul_label: "Modul 2 · Dynamic arrays · Pelajaran 2 dari 5"
ringkas: "Deskripsi untuk mesin pencari."
durasi: "± 12 menit"
data:                       # data lembar mini; baris pertama = judul kolom
  - [Produk, Wilayah, Penjualan, Bulan]
  - [Kopi Arabika, Jawa Barat, 7250000, Jan]
kartu:
  - jenis: teks | langkah | pilihan | ketik | susun
    judul: "Judul singkat kartu"
    ...                     # field per jenis, lihat di bawah
```

Teks (`isi`, `tanya`, `penjelasan`, `alasan`, `teks` langkah) ditulis dalam Markdown. Rumus memakai pemisah `;` (mesin juga menerima `,`). Sel rumus pada lembar mini selalu di sudut kiri atas area hasil: satu kolom kosong setelah data, baris 2 (untuk data 4 kolom berarti F2, untuk 3 kolom E2). Area hasil selebar `max(kolom data, 5)` dan setinggi `max(baris data + 3, 14) − 1` baris (`ukuranLembar` di `mesin-rumus.js`); validator kartu menolak rumus yang hasilnya tidak muat.

### Jenis kartu

| Jenis | Field | Cara dinilai |
| --- | --- | --- |
| `teks` | `isi`, opsional `lembar` | Tidak dinilai; tombol Lanjut |
| `langkah` | `isi` (opsional), `langkah: [...]` | Tidak dinilai; pengguna memutar langkah (Berikutnya/Sebelumnya/Putar otomatis), Lanjut aktif setelah langkah terakhir |
| `pilihan` | `tanya`, opsional `lembar`, `pilihan: [{teks, benar, alasan}]` | Benar bila memilih opsi `benar: true`; alasan opsi tampil sebagai umpan balik |
| `ketik` | `tanya`, `jawaban`, opsional `awal`, `wajib_fungsi`, `urutan_bebas`, `petunjuk: [...]`, `penjelasan` | Rumus pengguna dihitung mesin; benar bila hasilnya sama dengan hasil `jawaban` (dan fungsi wajib dipakai). `awal` berisi rumus salah untuk soal "perbaiki rumus" |
| `susun` | `tanya`, `potongan: [...]`, `jawaban`, opsional `penjelasan` | Pengguna mengetuk potongan secara berurutan; rumus hasil susunan dihitung dan dibandingkan seperti `ketik`. Potongan pengecoh boleh ada |

`lembar` (opsional di `teks`/`pilihan`): `{rumus, bisa_ubah: bool, contoh: [{label, rumus, isi_tambahan: {G4: "Catatan"}}]}`.

Setiap langkah dalam kartu `langkah` adalah satu keadaan lembar yang utuh (tidak menumpuk), berisi `teks` dan kombinasi dari:

| Field | Efek animasi |
| --- | --- |
| `sorot: "B2:B11"` | Rentang disorot (bingkai + latar berwarna, muncul halus) |
| `uji: {rumus: 'B2:B11="Jawa Barat"', di: "B2:B11"}` | Hasil ekspresi tampil sebagai lencana TRUE/FALSE di sel `di`, muncul bergiliran per sel |
| `pilih_baris: {rentang: "A2:D11", syarat: 'B2:B11="Jawa Barat"'}` | Baris yang memenuhi syarat menyala; baris lain meredup |
| `rumus: '=FILTER(…)'` | Rumus dijalankan di sel hasil; hasil spill muncul bergiliran. Tambahkan `harap_error: "#N/A"` bila error itu memang sedang diperagakan |

### Rumus dasar dan operator `#` (pelajaran Spill)

Operator `#` merujuk seluruh hasil spill sebuah sel, mis. `=SUM(F2#)`. Supaya ada spill yang bisa dirujuk, kartu boleh punya **rumus dasar**:

```yaml
- jenis: ketik
  dasar: '=UNIQUE(B2:B11)'   # dijalankan dulu di sel hasil pertama (F2 untuk data 4 kolom)
  jawaban: '=COUNTIF(B2:B11;F2#)'
```

- `dasar` berlaku di kartu jenis apa pun yang menampilkan lembar. Di kartu `langkah`, setiap langkah boleh menimpanya dengan `dasar` sendiri (mis. untuk menunjukkan area spill yang membesar/mengecil); `dasar: ""` berarti tanpa rumus dasar.
- Hasil rumus dasar tampil seperti spill biasa (bingkai biru, label sel rumus). Sel rumus pengguna bergeser ke kanan: satu kolom kosong setelah area dasar terlebar di kartu itu.
- Mesin: token `F2#` dibaca sebagai rujukan spill. Grid membawa daftar spill (`grid.spill`); `F2#` di sel yang bukan sel rumus spill menghasilkan `#REF!`. Fungsi bantu `pasangSpill(grid, rumus, sel)` menghitung rumus, menulis hasilnya ke grid, dan mendaftarkan spill-nya; dipakai oleh lembar mini, penilaian di browser, dan validator.
- `wajib_fungsi` boleh berisi `"#"`: rumus harus memakai operator spill (`F2#`). Di file Excel, `F2#` tersimpan sebagai `_xlfn.ANCHORARRAY(F2)`, jadi penilai proyek menerima keduanya.

Proyek boleh meminta dua rumus di satu lembar soal: `sel` (sel yang dinilai, bawaan `A5`) dan `sel_bantu` (sel kuning tambahan, mis. `A5` untuk daftar yang dirujuk dengan `A5#` dari `C5`). Hanya `sel` yang dinilai, karena progres disimpan per lembar.

### Excel Table dan rujukan berstruktur (pelajaran Table)

Pelajaran boleh menyatakan bahwa datanya adalah **Excel Table** bernama tertentu:

```yaml
tabel: Penjualan            # tingkat pelajaran: seluruh `data` (judul + isi) adalah Table "Penjualan"
```

- Mesin mengenal rujukan berstruktur: `Penjualan` (seluruh isi tanpa judul), `Penjualan[Qty]`, `Penjualan[#Headers]`, `Penjualan[#Data]`, `Penjualan[#All]`, `Penjualan[[Kota]:[Produk]]`, `Penjualan[[#Headers],[Kota]]`, dan `[@Qty]` / `Penjualan[@Qty]` (baris yang sama dengan sel rumus). Nama tabel dan kolom tidak membedakan huruf besar/kecil; pemisah di dalam kurung boleh `,` atau `;`. Kolom yang tidak ada menghasilkan `#REF!`; tabel yang tidak ada menghasilkan `#NAME?`.
- Grid membawa daftar tabel (`grid.tabel`). `gridPelajaran(data, baris, kolom, tabel, tambahBaris)` membuat grid, menulis baris tambahan tepat di bawah data, dan mendaftarkan Table yang ikut memanjang. Dipakai lembar mini, penilaian di browser, dan validator.
- Lembar mini menampilkan Table dengan judul berwarna dan baris berpita.
- Di kartu `langkah`, setiap langkah boleh punya `tambah_baris: [[…], …]`: baris yang ditambahkan ke Table pada langkah itu. Dipakai untuk memperagakan Table yang memanjang sendiri, sementara rujukan biasa seperti `D2:D11` tidak.
- `wajib_fungsi` boleh berisi `"[]"`: rumus harus memakai rujukan berstruktur (`Nama[Kolom]`), di kartu maupun di proyek.
- Proyek: `tabel="Penjualan"` di isi `jalankan(...)` membuat Excel Table sungguhan di lembar Data (openpyxl `Table`), sehingga rumus pengguna seperti `=SUM(Penjualan[Qty])` berjalan di Excel. Rujukan berstruktur tersimpan apa adanya di file, jadi penilai cukup mencari pola `Nama[` di teks rumus.

### Tanggal dan jam (ADR 0015)

Kolom data yang berisi tanggal atau jam dinyatakan di tingkat pelajaran:

```yaml
format: {B: tanggal, D: jam, E: jam}   # nilai: tanggal | jam | tanggal_jam
data:
  - [Faktur, Tanggal, Termin, Masuk, Keluar]
  - [A1, 2026-01-15, 30, "08:30", "17:15"]
```

- `polos` menampilkan angka tanpa pemisah ribuan (mis. kolom tahun `2026`); hanya untuk tampilan di lembar latihan.
- `persen` menampilkan pecahan sebagai persen (`0.075` tampil `7,5%` / `7.5%`); di file soal kolomnya berformat `0.0%`.
- Tanggal ditulis ISO tanpa tanda kutip (YAML membacanya sebagai tanggal); jam ditulis sebagai teks `"08:30"`.
- `app/konten.py` mengubah keduanya menjadi nomor seri Excel (`grader/tanggal.py`, `seri_baris`) sebelum dikirim ke halaman, dan mengirim `format` di `kartu_json`.
- Mesin dan lembar mini menampilkan nomor seri sesuai format: id `15/01/2026`, en `15-Jan-2026`, jam `08:30`. Hasil rumus memakai format yang ditebak mesin (`res.fmt`).
- Di proyek (`scripts/soal_umum.py`), `format={"B": "tanggal"}` di isi `jalankan(...)` menulis sel bertanggal dengan `number_format` per bahasa; nilai data berupa `date`/`time` Python. Soal yang hasilnya tanggal memakai `format: {1: "tanggal"}` (kolom hasil 1-based): nilai `hasil` ditulis ISO di `kunci.yaml`, dan penilai membandingkannya sebagai nomor seri.
- Uji `test_data_kartu_sama_dengan_file_soal` membandingkan dalam nomor seri.

### Animasi antarmuka

- Perpindahan kartu: geser dan memudar (maju dari kanan, mundur dari kiri), sekitar 300 ms.
- Benar: tanda ✓ memantul dan kartu berdenyut hijau. Salah: kartu bergoyang singkat dan umpan balik muncul dari bawah.
- Bilah progres per kartu terisi halus.
- Hasil spill muncul bergiliran per sel (stagger).
- Pilihan yang dipilih berubah warna dengan transisi; opsi benar disorot setelah dinilai.
- `prefers-reduced-motion: reduce` mematikan semua animasi; langkah tetap bisa diputar manual.

## Pemutar kartu

- Server merender semua kartu sebagai `<section class="kartu">` (isi lengkap di HTML untuk SEO dan tanpa JavaScript). JavaScript (`kartu.js`) menampilkan satu kartu per layar.
- Navigasi: Periksa → umpan balik → Lanjut. Tombol Kembali ke kartu sebelumnya. Enter = Periksa/Lanjut.
- Setelah 2 kali salah muncul tombol "Lihat jawaban". Petunjuk bertahap diambil dari `petunjuk`.
- Selesai semua kartu: layar selesai, lalu arahkan ke proyek (unduh dan unggah `.xlsx`).
- Progres kartu: disimpan di `localStorage`. Untuk pengguna yang login, juga dikirim ke `POST /api/progres-kartu` (`{pelajaran, sampai}`, CSRF lewat header `X-CSRF`), disimpan di tabel `kartu_progres`, dan dicatat sebagai peristiwa `kartu_selesai` saat kartu terakhir tuntas.

## Mesin rumus

- `app/static/mesin-rumus.js`: murni tanpa DOM, bisa dipakai di browser (`window.MesinRumus`) dan Node (`module.exports`).
- Fungsi: FILTER, SORT, SORTBY (banyak kunci), UNIQUE (dengan `by_col` dan `exactly_once`), TAKE, DROP, CHOOSECOLS, HSTACK, VSTACK, COUNTIF (kriteria boleh array), SUMIF, SUMIFS, COUNTIFS, AVERAGEIFS (kriteria boleh array dan ikut tumpah; kriteria tegak × mendatar menghasilkan tabel silang), TRANSPOSE, SEQUENCE, XLOOKUP (semua match_mode termasuk wildcard, search_mode 1/-1, lookup_value berupa array), VLOOKUP (termasuk pencocokan perkiraan bawaan berupa pencarian biner yang hasilnya dicocokkan dengan Excel 365 pada data tidak urut, untuk peragaan pelajaran migrasi), IFERROR (menangkap error di argumen pertama kecuali salah tulis rumus), SUMPRODUCT, MAX, MIN, AVERAGE, TEXTJOIN, CONCAT, TRIM, UPPER, LOWER, PROPER, LEFT, RIGHT, LEN, TEXTBEFORE, TEXTAFTER, TEXTSPLIT ([pelajaran-textsplit.md](pelajaran-textsplit.md)), IF, IFS, SWITCH (per sel pada rentang; tidak cocok → `#N/A` di sel itu), rujukan berstruktur Excel Table, SUM, COUNT, COUNTA, ROWS, COLUMNS, AND, OR (merangkum semua nilai), LET, LAMBDA, MAP ([pelajaran-let-lambda.md](pelajaran-let-lambda.md)); operator perbandingan, aritmetika, `&`, persen; argumen kosong (`;;`); rujukan spill `F2#`; operator `@` (irisan implisit: dari rentang satu kolom diambil sel di baris sel rumus, `grid.barisRumus`); input yang diawali `{=` ditolak dengan penjelasan Ctrl+Shift+Enter.
- `app/static/lembar-mini.js`: tampilan lembar (data per pelajaran, spill, sorot, lencana, baris terpilih). Bila sel hasil terdorong keluar layar oleh kolom data yang lebar, lembar bergeser ke sel itu.

## Tes

- `tests/cek_kartu.mjs` (Node) dijalankan dari `tests/test_kartu.py`:
  - semua `kartu.yaml` valid (jenis dikenal, field wajib ada, tepat satu opsi benar);
  - setiap `jawaban`, `rumus` langkah, `uji`, dan `syarat` bisa dihitung mesin tanpa error;
  - rumus `awal` pada kartu perbaiki memang menghasilkan jawaban yang berbeda;
  - setiap `jawaban` susun bisa dibentuk dari potongan yang tersedia;
  - **mesin vs kunci**: rumus acuan proyek FILTER dan SORT dihitung mesin dan hasilnya harus sama dengan `kunci.yaml` (dihitung di Python).
- `tests/test_web.py`: halaman pelajaran merender kartu; API progres menolak tanpa CSRF/login dan menyimpan saat login.

## Kriteria selesai

- [x] FILTER dikonversi ke kartu, termasuk minimal satu kartu `langkah` beranimasi.
- [x] Pelajaran SORT & SORTBY tersedia dalam format kartu, dengan proyek `.xlsx`.
- [x] Semua tes lulus, termasuk validasi kartu lewat Node.
- [x] Dicoba di browser: navigasi, animasi, keempat jenis kartu interaktif, dan progres tersimpan.
