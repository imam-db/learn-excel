# Changelog

Semua perubahan penting proyek ini. Yang terbaru di atas.

| Tanggal | PR | Perubahan | Spesifikasi / ADR |
| --- | --- | --- | --- |
| 2026-12-25 | — | Kontainer produksi tidur setelah 10 menit sepi (sebelumnya 30) untuk menekan biaya memori | [cloudflare](docs/specs/cloudflare.md) |
| 2026-12-19 | — | Pelajaran Persen & pertumbuhan (16 kartu + proyek 4 soal, en dan id), pelajaran ke-2 Angka & keuangan; galat operator per sel di mesin (seperti Excel) | [pelajaran-persen](docs/specs/pelajaran-persen.md) |
| 2026-12-19 | — | Modul baru Angka & keuangan, pelajaran Pembulatan & angka (15 kartu + proyek 4 soal, en dan id); ROUNDUP, ROUNDDOWN, TRUNC, CEILING di mesin; format kolom `persen`; referensi ROUND, ROUNDUP, ROUNDDOWN, CEILING, INT, TRUNC | [pelajaran-pembulatan](docs/specs/pelajaran-pembulatan.md) |
| 2026-12-19 | — | Pindah perangkat dengan kode sekali pakai: progres anonim pindah ke HP/laptop lain dan digabungkan, tanpa tabel baru | [pindah-perangkat](docs/specs/pindah-perangkat.md), [ADR 0016](docs/adr/0016-pindah-perangkat-dengan-kode-sekali-pakai.md) |
| 2026-12-13 | — | Rencana uji pengguna: undangan meminta laptop/PC; catatan efek pindah perangkat pada `/admin/metrik` | [rencana-uji-pengguna](docs/rencana-uji-pengguna.md) |
| 2026-12-12 | — | Rencana uji pengguna (hipotesis, ambang lolos, peserta, tugas, undangan, wawancara, jadwal) | [rencana-uji-pengguna](docs/rencana-uji-pengguna.md) |
| 2026-12-12 | — | Referensi dilengkapi: 35 fungsi yang dipakai pelajaran (95 fungsi total); urutan kategori tetap | — |
| 2026-12-11 | — | Pelajaran Jam dan durasi (16 kartu + proyek 4 soal, en dan id), pelajaran terakhir Tanggal & waktu; format jawaban `desimal`; referensi TIME, HOUR, MINUTE, NOW, MOD, MROUND, FLOOR | [pelajaran-jam](docs/specs/pelajaran-jam.md) |
| 2026-12-11 | — | Pelajaran WORKDAY, NETWORKDAYS & WEEKDAY (16 kartu + proyek 4 soal, en dan id), pelajaran ke-3 Tanggal & waktu; referensi WORKDAY, NETWORKDAYS, NETWORKDAYS.INTL, WEEKDAY | [pelajaran-workday](docs/specs/pelajaran-workday.md) |
| 2026-12-11 | — | Pelajaran EDATE, EOMONTH & deret tanggal (17 kartu + proyek 4 soal, en dan id), pelajaran ke-2 Tanggal & waktu; referensi EDATE dan EOMONTH | [pelajaran-eomonth](docs/specs/pelajaran-eomonth.md) |
| 2026-12-11 | — | Pelajaran Tanggal adalah angka (16 kartu + proyek 4 soal, en dan id), pelajaran pertama modul baru Tanggal & waktu; referensi DATE, YEAR, MONTH, DAY, TODAY, DATEVALUE | [pelajaran-tanggal-dasar](docs/specs/pelajaran-tanggal-dasar.md), [modul-tanggal](docs/specs/modul-tanggal.md) |
| 2026-12-11 | — | Fondasi tanggal & jam: fungsi tanggal/jam di mesin rumus, tampilan tanggal per bahasa, penilai dan pembuat soal memakai nomor seri Excel; ADR 0015 diterima | [modul-tanggal](docs/specs/modul-tanggal.md), [ADR 0015](docs/adr/0015-tanggal-sebagai-nomor-seri-excel.md) |
| 2026-12-09 | — | Spesifikasi modul Tanggal & waktu dan ADR 0015 (tanggal sebagai nomor seri Excel), keduanya diusulkan | [modul-tanggal](docs/specs/modul-tanggal.md), [ADR 0015](docs/adr/0015-tanggal-sebagai-nomor-seri-excel.md) |
| 2026-12-09 | — | Pelajaran REGEXTEST, REGEXEXTRACT & REGEXREPLACE (15 kartu + proyek 4 soal, en dan id), pelajaran ke-4 Rumus lanjutan; ketiga fungsi dan IFNA di mesin rumus | [pelajaran-regex](docs/specs/pelajaran-regex.md) |
| 2026-12-09 | — | Mesin rumus: konstanta array `{…}`, INDEX, TEXTSPLIT dengan beberapa pemisah | — |
| 2026-12-09 | — | Mesin rumus: XMATCH, CHOOSEROWS, MAKEARRAY, PERCENTOF; referensi MAKEARRAY dan PERCENTOF | — |
| 2026-12-09 | — | Pelajaran BYROW, BYCOL, REDUCE & SCAN (16 kartu + proyek 4 soal, en dan id), pelajaran ke-3 Rumus lanjutan; keempat fungsi di mesin rumus; referensi BYCOL dan SCAN | [pelajaran-byrow](docs/specs/pelajaran-byrow.md) |
| 2026-12-09 | — | Persiapan uji pengguna: formulir umpan balik kejelasan (1–5 + komentar) di akhir setiap pelajaran; `/admin/metrik` menampilkan per pelajaran titik berhenti di kartu, soal paling sering gagal, dan kejelasan | [uji-pengguna](docs/specs/uji-pengguna.md), [ADR 0014](docs/adr/0014-umpan-balik-sebagai-peristiwa.md) |
| 2026-12-09 | — | Daftar uji proyek di Excel 365 sungguhan (`docs/uji-excel.md`) untuk LET & LAMBDA, TEXTSPLIT, VSTACK, dan GROUPBY & PIVOTBY, dibuat otomatis dari rumus acuan tes | [roadmap](docs/roadmap.md) |
| 2026-12-09 | — | Pelajaran GROUPBY & PIVOTBY (16 kartu + proyek 4 soal, en dan id), pelajaran ke-2 Rumus lanjutan; GROUPBY, PIVOTBY, dan nama fungsi sebagai LAMBDA (`SUM`) di mesin rumus; penilai menyamakan sel kosong dengan teks kosong | [pelajaran-groupby](docs/specs/pelajaran-groupby.md) |
| 2026-12-09 | — | Pelajaran VSTACK, HSTACK & CHOOSECOLS (16 kartu + proyek 4 soal, en dan id), pelajaran ke-6 Dynamic arrays; referensi VSTACK, HSTACK, CHOOSECOLS, TAKE, DROP menaut ke pelajaran ini | [pelajaran-vstack](docs/specs/pelajaran-vstack.md) |
| 2026-12-09 | — | Referensi fungsi menautkan 16 fungsi ke pelajarannya (sebelumnya hanya FILTER) | [web-mvp](docs/specs/web-mvp.md) |
| 2026-12-09 | — | Pelajaran TEXTSPLIT, TEXTBEFORE & TEXTAFTER (16 kartu + proyek 4 soal, en dan id), pelajaran ke-5 Fondasi 365; ketiga fungsi di mesin rumus; lembar mini bergeser ke sel hasil | [pelajaran-textsplit](docs/specs/pelajaran-textsplit.md) |
| 2026-12-09 | — | Permintaan HEAD dijawab seperti GET tanpa badan (sebelumnya 405 di semua halaman), kecuali tautan masuk sekali pakai | [deploy](docs/specs/deploy.md) |
| 2026-12-09 | — | Pelajaran LET & LAMBDA (16 kartu + proyek 4 soal, en dan id) di modul baru Rumus lanjutan; LET, LAMBDA, MAP, AND, OR di mesin rumus; penilai menerima LAMBDA dari Name Manager | [pelajaran-let-lambda](docs/specs/pelajaran-let-lambda.md) |
| 2026-12-08 | — | Catatan pemisah argumen di halaman referensi mengikuti bahasa isi referensi (koma untuk versi Inggris) | [i18n](docs/specs/i18n.md) |
| 2026-12-08 | — | CSP mengizinkan Cloudflare Web Analytics, yang sebelumnya diblokir di setiap halaman | [deploy](docs/specs/deploy.md) |
| 2026-12-08 | — | Slug URL pelajaran migrasi berbahasa Inggris (`vlookup-to-xlookup`, `cse-to-dynamic-arrays`); slug lama dialihkan 301, progres tetap | [i18n](docs/specs/i18n.md), [0013](docs/adr/0013-slug-pelajaran-terpisah-dari-kunci-progres.md) |
| 2026-12-08 | — | **i18n fase 4:** bahasa Inggris jadi bahasa bawaan untuk pengunjung tanpa preferensi; `x-default` menunjuk versi Inggris | [i18n](docs/specs/i18n.md), [0011](docs/adr/0011-bahasa-sumber-inggris-terjemahan-indonesia.md) |
| 2026-12-08 | — | **i18n fase 3 selesai:** referensi 37 fungsi dalam bahasa Inggris; `/en/` kini seluruhnya berbahasa Inggris | [i18n](docs/specs/i18n.md) |
| 2026-12-08 | — | **i18n fase 3, modul 3:** konten bahasa Inggris untuk ketiga pelajaran Migrasi ke 365 (VLOOKUP → XLOOKUP, rumus CSE → dynamic array, SUMIFS + UNIQUE vs PivotTable); semua pelajaran kini tersedia dalam bahasa Inggris | [i18n](docs/specs/i18n.md) |
| 2026-12-08 | — | **i18n fase 3, modul 2:** konten bahasa Inggris untuk kelima pelajaran Dynamic arrays (Spill, FILTER, SORT & SORTBY, UNIQUE, SEQUENCE) | [i18n](docs/specs/i18n.md) |
| 2026-12-08 | — | **i18n fase 3, modul 1:** konten bahasa Inggris untuk keempat pelajaran Fondasi 365 (kartu, file latihan, kunci); kasus global dengan USD | [i18n](docs/specs/i18n.md) |
| 2026-12-08 | — | **i18n fase 2:** konten pelajaran dan referensi per bahasa (`id/`, nanti `en/`) dengan cadangan dua arah, judul kurikulum per bahasa, `--bahasa` di skrip pembuat soal, progres soal menurut urutan | [i18n](docs/specs/i18n.md), [0012](docs/adr/0012-kunci-progres-soal-menurut-urutan.md) |
| 2026-12-08 | — | Worker mengganti kontainer yang masih memakai image lama setelah deploy (sebelumnya image baru baru terpakai setelah kontainer tidur) | [cloudflare](docs/specs/cloudflare.md) |
| 2026-12-08 | — | **i18n fase 1:** URL ber-awalan `/en/` dan `/id/`, teks tampilan bahasa Inggris dengan terjemahan Indonesia (gettext/Babel), URL lama dialihkan 301, tautan ganti bahasa | [i18n](docs/specs/i18n.md), [0011](docs/adr/0011-bahasa-sumber-inggris-terjemahan-indonesia.md) |
| 2026-12-08 | — | Keputusan: bahasa Inggris jadi bahasa sumber, bahasa Indonesia jadi terjemahan; spesifikasi i18n bertahap (belum dikerjakan) | [i18n](docs/specs/i18n.md), [0011](docs/adr/0011-bahasa-sumber-inggris-terjemahan-indonesia.md) |
| 2026-12-08 | — | **Deploy pertama ke https://learnexcel.vvizh.com berhasil.** Worker mengalihkan http ke https; skrip uji asap membaca skor dengan benar; deploy command Workers Builds memakai `--force` | [cloudflare](docs/specs/cloudflare.md) |
| 2026-12-08 | — | Repo tersambung ke Workers Builds, secret `APP_SECRET` dan `ADMIN_TOKEN` terpasang; deploy pertama | [cloudflare](docs/specs/cloudflare.md) |
| 2026-12-08 | — | D1 `belajar-excel` (skema terpasang) dan R2 `belajar-excel-lampiran` dibuat di APAC | [cloudflare](docs/specs/cloudflare.md) |
| 2026-12-08 | — | Domain produksi learnexcel.vvizh.com; deploy lewat Workers Builds (image dibangun di Cloudflare, tanpa Docker di laptop) | [cloudflare](docs/specs/cloudflare.md) |
| 2026-12-08 | — | Siap deploy ke Cloudflare: penggerak D1, lampiran ke R2, Worker + kontainer; login email ditunda, progres anonim per browser, admin dengan `ADMIN_TOKEN` | [cloudflare](docs/specs/cloudflare.md), [progres-anonim](docs/specs/progres-anonim.md), [0009](docs/adr/0009-produksi-di-cloudflare-containers-d1.md), [0010](docs/adr/0010-akun-email-ditunda-progres-anonim.md) |
| 2026-12-07 | — | Rancangan produksi di Cloudflare (Containers + D1 + R2 + Email Service): spesifikasi draf dan ADR 0009 diusulkan | [cloudflare](docs/specs/cloudflare.md), [0009](docs/adr/0009-produksi-di-cloudflare-containers-d1.md) |
| 2026-12-07 | — | Sistem desain baru "Peta Jalur Komuter": modul = jalur berwarna, pelajaran = stasiun; font Overpass di-host sendiri; semua halaman ditata ulang | [DESIGN](DESIGN.md), [0008](docs/adr/0008-identitas-visual-peta-jalur-komuter.md) |
| 2026-12-07 | — | Tombol "Laporkan nilai salah" di halaman hasil (opsional melampirkan file), halaman admin laporan | [laporan-nilai](docs/specs/laporan-nilai.md), [0007](docs/adr/0007-file-jawaban-disimpan-hanya-saat-dilaporkan.md) |
| 2026-12-07 | — | Uji Excel for the web ditunda; unggahan dipantau per aplikasi pembuat file di `/admin/metrik`; skrip uji web disiapkan untuk nanti | [mvp](docs/specs/mvp.md), [web-mvp](docs/specs/web-mvp.md) |
| 2026-12-07 | — | Persiapan deploy: Dockerfile + Compose/Caddy, penjaga konfigurasi produksi, header keamanan, batas laju, `/healthz`, SQLite WAL, skrip cadangan | [deploy](docs/specs/deploy.md), [0006](docs/adr/0006-hosting-satu-kontainer-dengan-disk.md) |
| 2026-12-07 | — | Uji penilai dengan file yang disimpan Excel desktop 365 asli; #SPILL!/#CALC! dikenali; `spasi_penting`; error di sebagian hasil | [mvp](docs/specs/mvp.md) |
| 2026-12-07 | — | Pelajaran SUMIFS + UNIQUE vs PivotTable (12 kartu + proyek 4 soal); semua 12 pelajaran MVP tersedia; keluarga SUMIFS dan TRANSPOSE di mesin rumus | [format-kartu](docs/specs/format-kartu.md) |
| 2026-12-07 | — | Pelajaran Rumus CSE → dynamic array (14 kartu + proyek 4 soal); SUMPRODUCT, MAX, MIN, AVERAGE, operator @ di mesin rumus | [format-kartu](docs/specs/format-kartu.md) |
| 2026-12-07 | — | Pelajaran VLOOKUP → XLOOKUP (14 kartu + proyek 4 soal), pelajaran pertama modul Migrasi ke 365; VLOOKUP dan IFERROR di mesin rumus | [format-kartu](docs/specs/format-kartu.md) |
| 2026-12-07 | — | Pelajaran TEXTJOIN & CONCAT (16 kartu + proyek 4 soal); modul Fondasi 365 lengkap; fungsi teks di mesin rumus | [format-kartu](docs/specs/format-kartu.md) |
| 2026-12-07 | — | Pelajaran IFS & SWITCH (15 kartu + proyek 4 soal); IF, IFS, SWITCH di mesin rumus | [format-kartu](docs/specs/format-kartu.md) |
| 2026-12-07 | — | Pelajaran Table & structured references (14 kartu + proyek 4 soal); rujukan berstruktur dan Table yang memanjang di mesin rumus dan lembar mini | [format-kartu](docs/specs/format-kartu.md) |
| 2026-12-07 | — | Pelajaran XLOOKUP (14 kartu + proyek 4 soal), pelajaran pertama modul Fondasi 365; XLOOKUP di mesin rumus | [format-kartu](docs/specs/format-kartu.md) |
| 2026-12-05 | — | Pelajaran Spill & operator # (14 kartu + proyek 4 soal); operator `#` dan rumus dasar di kartu; proyek dengan dua sel rumus; modul Dynamic arrays lengkap | [format-kartu](docs/specs/format-kartu.md) |
| 2026-12-05 | — | Pelajaran SEQUENCE (13 kartu + proyek 4 soal); lembar mini lebih lebar; perbaikan tombol Jalankan; penanda versi file statis | [format-kartu](docs/specs/format-kartu.md) |
| 2026-12-05 | — | Pelajaran UNIQUE (14 kartu + proyek 4 soal); mesin rumus: UNIQUE lengkap, COUNTIF, HSTACK, VSTACK, argumen kosong | [format-kartu](docs/specs/format-kartu.md) |
| 2026-12-05 | — | Pelajaran format kartu interaktif beranimasi; FILTER dikonversi; pelajaran baru SORT & SORTBY | [format-kartu](docs/specs/format-kartu.md), [0005](docs/adr/0005-pelajaran-format-kartu-interaktif.md) |
| 2026-12-05 | — | Web MVP: beranda, kurikulum, pelajaran, unggah + nilai, akun magic link, progres, referensi 37 fungsi, daftar tunggu Pro, analitik | [web-mvp](docs/specs/web-mvp.md), [0004](docs/adr/0004-web-fastapi-jinja-sqlite.md) |
| 2026-12-05 | — | Penilai otomatis `grader/` + 19 tes | [mvp](docs/specs/mvp.md), [0003](docs/adr/0003-penilai-python-openpyxl.md) |
| 2026-12-05 | — | File soal `.xlsx` + kunci penilaian pelajaran FILTER, dibuat oleh skrip | [mvp](docs/specs/mvp.md) |
| 2026-12-05 | — | Prototipe halaman pelajaran FILTER (interaktif, satu file HTML) | [mvp](docs/specs/mvp.md) |
| 2026-12-05 | — | Dokumen awal: rencana produk, spesifikasi MVP, roadmap, ADR 0001–0002 | [mvp](docs/specs/mvp.md), [0001](docs/adr/0001-fokus-excel-365-bahasa-indonesia.md), [0002](docs/adr/0002-penilaian-mvp-lewat-unggah-xlsx.md) |

## 2026-12-25 — Kontainer tidur lebih cepat

### Diubah

- `cloudflare/worker.ts`: `TIDUR_MS` dari 30 menit ke 10 menit. Memori kontainer ditagih selama menyala, dan perayap mesin pencari membuatnya sering menyala tanpa pengunjung. Pengunjung pertama setelah 10 menit sepi menunggu cold start beberapa detik.

## 2026-12-19 — Pelajaran Persen & pertumbuhan

### Ditambah

- Pelajaran ke-2 modul Angka & keuangan, **Persen & pertumbuhan** (`content/modul-angka-keuangan/02-persen/`): 16 kartu (pertumbuhan dari nilai lama, turun lalu naik 20%, porsi tanpa `$`, capaian target, kekurangan dengan IF, kenaikan `×(1+5%)`, PPN yang sudah termasuk di harga, IFERROR untuk cabang baru, SORTBY menurut porsi) dan proyek 4 soal (pertumbuhan dengan IFERROR, porsi, cabang yang mencapai target dengan FILTER + HSTACK, pajak di dalam penjualan), en (dolar, pajak 10%) dan id (rupiah, PPN 11%). Skrip: `scripts/buat_soal_persen.py`.
- Tes: galat per sel di mesin; penilai menolak pajak yang dihitung `harga × tarif`.

### Diperbaiki

- Mesin rumus: galat operator (mis. `#DIV/0!`) pada hasil lebih dari satu sel kini tinggal di sel itu, seperti Excel. Sebelumnya seluruh rumus gagal, sehingga `IFERROR` mengganti semua baris. `SUM` atas sel galat kini ikut galat, seperti Excel.

## 2026-12-19 — Pelajaran Pembulatan & angka

### Ditambah

- Modul ke-6 **Angka & keuangan / Numbers & money** dengan pelajaran **Pembulatan & angka** (`content/modul-angka-keuangan/01-pembulatan/`): 15 kartu (persen sebagai pecahan, format yang tidak membulatkan, ROUND dengan digit negatif, ROUNDUP/ROUNDDOWN, CEILING/FLOOR/MROUND ke kelipatan, INT vs TRUNC untuk angka negatif, total faktur `SUM(ROUND(…))`) dan proyek 4 soal (total per baris, harga rak, jumlah dus, total faktur), en (dolar, sen) dan id (rupiah). Skrip: `scripts/buat_soal_pembulatan.py`.
- Mesin rumus: `ROUNDUP`, `ROUNDDOWN`, `TRUNC`, `CEILING`; fungsi pembulatan meneruskan format kolom. Format tampilan kolom `persen` (`0,075` tampil `7,5%`) di mesin dan file soal (`0.0%`).
- Referensi: ROUND, ROUNDUP, ROUNDDOWN, CEILING, INT, TRUNC.
- Tes: kasus mesin untuk fungsi pembulatan (negatif, digit negatif, galat biner); penilai meluluskan `SUM(ROUND(…))` dan menolak `ROUND(SUM(…))` yang selisih satu sen/rupiah.

### Diubah

- `scripts/soal_umum.py`: `toleransi` bisa diatur per soal (bawaan tetap 0,01); pelajaran ini memakai 0,001.
- `ROUND` dan `ROUNDUP`/`ROUNDDOWN`/`TRUNC` tidak lagi menghasilkan −0.
- Pelajaran masuk antrean uji Excel 365 (`docs/uji-excel.md`).

## 2026-12-19 — Pindah perangkat dengan kode sekali pakai

### Ditambah

- Halaman Progres: bagian **Lanjutkan di perangkat lain** untuk pengguna anonim. Tombol "Buat kode" memberi kode 8 karakter (`ABCD-2345`) dan tautan `/continue?code=…`, berlaku 30 menit dan sekali pakai, dengan tombol salin tautan.
- Halaman `/continue`: kode diketik atau diisi dari tautan, lalu dipakai lewat POST dengan CSRF. GET tidak pernah memakai kode, karena pratinjau tautan di aplikasi chat membuka URL sendiri. Browser tujuan mendapat sesi pengguna asal, dan progresnya digabungkan: kartu mengambil yang terjauh, soal lulus digabung, percobaan/peristiwa/laporan pindah pemilik. Dicatat sebagai peristiwa `pindah_perangkat`.
- Batas: membuat kode 10 per IP per jam, memakai 10 per IP per 15 menit. Browser yang masuk dengan email ditolak.
- Tanpa migrasi skema: kode dicatat sebagai peristiwa `kode_pindah`, sekali pakai dijaga `token_terpakai` ([ADR 0016](docs/adr/0016-pindah-perangkat-dengan-kode-sekali-pakai.md)).
- Tes: penggabungan, sekali pakai, kedaluwarsa, kode salah, batas, CSRF, tujuan ber-email; dengan SQLite dan D1 tiruan.

### Diubah

- Halaman pelajaran: "Progres tersimpan di browser ini." diberi tautan "Pindah perangkat?". Halaman Progres untuk pengguna anonim menunjuk ke bagian pindah perangkat. Kolom teks di formulir memakai gaya kolom yang sama dengan kolom email.
- `docs/rencana-uji-pengguna.md` menyebut fitur ini sebagai jalan keluar bagi peserta yang terlanjur mulai di HP.

## 2026-12-13 — Rencana uji pengguna: laptop dari awal

### Diubah

- `docs/rencana-uji-pengguna.md`: undangan dan tugas meminta peserta memakai laptop/PC dari awal sampai akhir. Undangan dikirim lewat WhatsApp, sedangkan progres disimpan per browser, jadi peserta yang mulai di HP lalu mengunggah dari laptop tercatat sebagai dua orang. "Membaca hasil" menjelaskan efek itu (pakai "Lulus semua ÷ Mengunggah" sebagai angka H1 paling bersih), dan wawancara menanyakan perangkat yang dipakai. Tampilan HP sendiri sudah dicek: tidak melebar, lembar bisa digeser, kolom rumus 16px.

## 2026-12-12 — Rencana uji pengguna

### Ditambah

- `docs/rencana-uji-pengguna.md`: rencana uji tahap 1 dengan ≥ 20 pengguna. Isinya tiga hipotesis MVP beserta ambang lolos usulan, syarat dan campuran persona peserta, tugas mandiri ±30–45 menit, pesan undangan siap tempel, panduan wawancara 8 peserta, jadwal dua gelombang dalam 14 hari, cara membaca `/admin/metrik` dengan garis dasar, dan keputusan setelah uji. Disetujui pemilik pada hari yang sama, termasuk ambang lolosnya.

## 2026-12-12 — Referensi untuk semua fungsi yang dipakai pelajaran

### Ditambah

- 35 entri referensi (en dan id) untuk fungsi yang muncul di kartu atau proyek tetapi belum punya halaman: IF, AND, OR, IFERROR, IFNA, ISNUMBER, VLOOKUP, HLOOKUP, INDEX, MATCH, ROW, ROWS, COLUMNS, TRANSPOSE, TEXT, VALUE, LEFT, LEN, TRIM, UPPER, SUBSTITUTE, SUM, SUMIF, SUMIFS, COUNTIF, COUNTIFS, AVERAGEIFS, AVERAGE, COUNTA, MAX, MIN, SMALL, SUMPRODUCT, ABS, WORKDAY.INTL. Fungsi cara lama (VLOOKUP, HLOOKUP, INDEX/MATCH, SUMIF, SUMPRODUCT, SMALL) diberi catatan pengganti 365-nya dan tautan ke pelajaran Migrasi. Referensi kini 95 fungsi; tautan "fungsi terkait" ke TEXT, SUM, SUMIFS, SUBSTITUTE, ISNUMBER yang sebelumnya tersembunyi kini tampil.

### Diubah

- Halaman referensi: kategori tampil dalam urutan di `fungsi.yaml` (sebelumnya mengikuti fungsi pertama menurut abjad, sehingga bergeser setiap ada fungsi baru); kalimat pembuka menyebut fungsi sehari-hari dan cara lama.

## 2026-12-11 — Pelajaran Jam dan durasi

### Ditambah

- Pelajaran ke-4 (terakhir) modul Tanggal & waktu, **Jam dan durasi** (`content/modul-tanggal-waktu/04-jam/`): 16 kartu (jam sebagai pecahan hari, TIME/HOUR/MINUTE, durasi ×24, shift malam dengan `MOD(…;1)`, pembulatan 15 menit dengan MROUND/FLOOR, lembur per baris dengan IF dan LET, GROUPBY) dan proyek 4 soal (lama shift, jam desimal, lembur di atas 8 jam, total jam per orang), en dan id. Skrip: `scripts/buat_soal_jam.py`.
- Referensi TIME, HOUR, MINUTE, NOW, serta MOD, MROUND, FLOOR (kategori baru Math/Matematika).
- Pelajaran masuk daftar uji Excel 365 (`docs/uji-excel.md`).

### Diubah

- Format sel jawaban baru `desimal` (`0.00`) di `grader/tanggal.py`, supaya Excel tidak menampilkan hasil `(keluar-masuk)*24` sebagai jam. Penilai tidak menganggapnya kolom tanggal (pesan "tanggal berupa teks" hanya untuk kolom tanggal/jam).

## 2026-12-11 — Pelajaran WORKDAY, NETWORKDAYS & WEEKDAY

### Ditambah

- Pelajaran ke-3 modul Tanggal & waktu, **WORKDAY, NETWORKDAYS & WEEKDAY** (`content/modul-tanggal-waktu/03-workday/`): 16 kartu (WORKDAY dan daftar libur, NETWORKDAYS, libur yang jatuh di akhir pekan, versi .INTL dan kode akhir pekan, WEEKDAY dan return_type) dan proyek 4 soal (batas SLA, hari kerja sampai selesai, enam hari kerja dengan NETWORKDAYS.INTL, tiket yang masuk di akhir pekan), en dan id. Versi id memakai libur nasional 2026 sebagai contoh. Skrip: `scripts/buat_soal_workday.py`.
- Referensi WORKDAY, NETWORKDAYS, NETWORKDAYS.INTL, WEEKDAY.
- Pelajaran masuk daftar uji Excel 365 (`docs/uji-excel.md`).

## 2026-12-11 — Pelajaran EDATE, EOMONTH & deret tanggal

### Ditambah

- Pelajaran ke-2 modul Tanggal & waktu, **EDATE, EOMONTH & deret tanggal / EDATE, EOMONTH & date series** (`content/modul-tanggal-waktu/02-eomonth/`): 17 kartu (EDATE dan bulan pendek, akhir kontrak `EDATE(...)-1`, EOMONTH untuk akhir/awal bulan dan jumlah hari, deret tanggal harian/bulanan dengan SEQUENCE, FILTER per rentang tanggal, kenapa membandingkan tanggal dengan teks tidak pernah cocok) dan proyek 4 soal (tanggal akhir kontrak, tagihan pertama, jadwal tagihan tumpah, kontrak yang berakhir di kuartal 2 2026), en dan id. Skrip: `scripts/buat_soal_eomonth.py`.
- Referensi EDATE dan EOMONTH.
- Pelajaran masuk daftar uji Excel 365 (`docs/uji-excel.md`).

## 2026-12-11 — Pelajaran Tanggal adalah angka

### Ditambah

- Modul ke-5 **Tanggal & waktu / Dates & times** (`content/modul-tanggal-waktu/`) dengan pelajaran pertama **Tanggal adalah angka / Dates are numbers**: 16 kartu (nomor seri, jatuh tempo, DATE dan bagian yang bergulir, YEAR/MONTH/DAY, menyaring per bulan, tanggal sebagai teks dan DATEVALUE, TODAY) dan proyek 4 soal (jatuh tempo, tanggal bayar dengan DATE, hari terlambat, tahun dan bulan faktur), en dan id. Skrip: `scripts/buat_soal_tanggal_dasar.py`.
- Referensi fungsi kategori Tanggal & waktu: DATE, YEAR, MONTH, DAY, TODAY, DATEVALUE.
- Format kolom `polos` di `kartu.yaml` untuk angka tanpa pemisah ribuan (kolom tahun).
- Pelajaran masuk daftar uji Excel 365 (`docs/uji-excel.md`).

## 2026-12-11 — Fondasi tanggal & jam

### Ditambah

- Mesin rumus: DATE, YEAR, MONTH, DAY, TODAY, NOW, DATEVALUE, EDATE, EOMONTH, WEEKDAY, WORKDAY, WORKDAY.INTL, NETWORKDAYS, NETWORKDAYS.INTL, TIME, HOUR, MINUTE, SECOND, TEXT (kode tanggal, jam, dan angka dasar), MOD, INT, ROUND, MROUND, FLOOR, ISNUMBER, ISTEXT. Kalender sistem 1900 Excel, termasuk 29-2-1900 fiktif.
- Mesin rumus menebak format hasil (tanggal, jam, tanggal+jam) dari fungsi, operator `+`/`-`, dan rujukan ke kolom bertanggal; lembar latihan menampilkannya per bahasa (id `15/01/2026`, en `15-Jan-2026`, jam `08:30`).
- `grader/tanggal.py`: konversi nomor seri bersama untuk konten, penilai, pembuat soal, dan tes.
- `kartu.yaml` boleh punya `format: {B: tanggal, C: jam}`; `app/konten.py` mengirim data bertanggal sebagai nomor seri.
- `scripts/soal_umum.py`: kolom data dan kolom hasil bertanggal (`format`), dengan format sel per bahasa; hasil tanggal ditulis ISO di `kunci.yaml`.
- Penilai membandingkan tanggal sebagai nomor seri (sel berformat tanggal maupun angka biasa lolos), jam dengan toleransi satu detik, dan menjelaskan bila jawaban berupa teks tanggal.
- Tes: 63 kasus mesin tanggal/jam, tampilan per bahasa, penilai tanggal, pembuat soal bertanggal.

### Diubah

- ADR 0015 diterima. Spesifikasi modul Tanggal & waktu mencatat keputusan pemilik: tampilan tetap per bahasa, TEXT tidak dinilai di proyek, libur Indonesia tahun nyata yang sudah lewat, modul ke-5.
- Operasi hitung menerima teks tanggal ISO, seperti Excel (`="2026-01-31"-B2`); perbandingan tidak.

### Diperbaiki

- `scripts/buat_daftar_uji.py` menambahkan akar proyek ke `sys.path` (dibutuhkan karena tes kartu kini mengimpor `grader`).

## 2026-12-09 — Spesifikasi modul Tanggal & waktu

### Ditambah
- Spesifikasi `docs/specs/modul-tanggal.md` (diusulkan): modul ke-5 dengan 4 pelajaran (tanggal adalah angka, EOMONTH/EDATE dan deret tanggal, hari kerja dan hari libur, jam dan durasi), fondasi teknis untuk data kartu, penilai, dan mesin rumus, serta 4 pertanyaan terbuka untuk pemilik.
- ADR 0015 (diusulkan): tanggal disimpan sebagai nomor seri Excel di semua lapisan, tampilan diatur terpisah, penilai membandingkan nomor seri, TODAY/NOW tidak dipakai di soal yang dinilai.

## 2026-12-09 — Pelajaran REGEXTEST, REGEXEXTRACT & REGEXREPLACE

### Ditambah
- Pelajaran **REGEXTEST, REGEXEXTRACT & REGEXREPLACE** (`/learn/advanced-formulas/regex`), pelajaran ke-4 modul Rumus lanjutan, 15 kartu dalam bahasa Inggris dan Indonesia. Kasus: catatan layanan pelanggan berisi kode faktur dan nomor telepon yang ditulis tidak seragam, serta email ketikan tangan. Isinya: dasar pola (`\d`, `+`, `{n}`, `[ ]`, `[^ ]`, `^`/`$`), huruf besar/kecil, `return_mode`, IFNA untuk "tidak cocok", REGEXREPLACE dengan grup `$1`.
- Proyek 4 soal (`scripts/buat_soal_regex.py`): cek bentuk email, kode faktur pertama, nomor telepon angka saja, email disamarkan.
- Mesin rumus: REGEXTEST, REGEXEXTRACT (mode 0/1/2), REGEXREPLACE (`occurrence` 0/n/negatif, `$n`, `$0`), pola PCRE2 diterjemahkan ke regex JavaScript (`(?i)`, `\A`, `\z`); **IFNA**.
- Pelajaran masuk daftar uji Excel 365, termasuk catatan untuk memastikan arah tumpahan REGEXEXTRACT mode 1 dan 2 (dokumentasi Microsoft tidak menyebutnya; mesin: mode 1 ke bawah, mode 2 ke samping). Referensi REGEX* menaut ke pelajaran ini. Tes: rumus acuan proyek kedua bahasa dan 20 kasus mesin.

### Diubah
- Label pelajaran Rumus lanjutan menjadi "dari 4" / "of 4".

## 2026-12-09 — Konstanta array dan INDEX di mesin rumus

### Ditambah
- Mesin rumus mengenal **konstanta array** seperti `{1,2,3}` dan `{1,2;3,4}`: `,` atau `\` memisahkan kolom, `;` memisahkan baris; isinya angka, "teks", TRUE/FALSE. Isi lain (rujukan sel, sel kosong) dan baris yang tidak sama panjang memberi pesan yang jelas.
- **INDEX** (`array, row_num, [column_num]`): 0 = seluruh kolom/baris; pada array satu baris, angka kedua dianggap nomor kolom; di luar batas memberi `#REF!`. Pasangan `INDEX` + `XMATCH` kini bisa dicoba di lembar latihan.
- TEXTSPLIT menerima beberapa pemisah sekaligus, mis. `TEXTSPLIT(A2,{",",";"})`. CHOOSECOLS dan CHOOSEROWS menerima nomor dalam array, mis. `{1,3}`.
- Tes: 16 kasus mesin baru.

### Catatan
- Pada kartu berbahasa Indonesia argumen dipisah `;`, sehingga `{1;3}` dibaca sebagai array tegak (dua baris). Untuk CHOOSECOLS/CHOOSEROWS dan TEXTSPLIT hasilnya sama.
- TEXTBEFORE/TEXTAFTER dan urutan GROUPBY/PIVOTBY berupa array masih belum didukung.

## 2026-12-09 — XMATCH, CHOOSEROWS, MAKEARRAY & PERCENTOF di mesin rumus

### Ditambah
- Mesin rumus lembar latihan sekarang menghitung **XMATCH** (semua `match_mode` dan `search_mode` seperti XLOOKUP, termasuk wildcard dan beberapa nilai sekaligus), **CHOOSEROWS** (nomor negatif dari bawah; nomor boleh berupa array mis. `SEQUENCE(3)`), **MAKEARRAY** (dibatasi 10.000 sel), dan **PERCENTOF**. Sebelumnya keempatnya ditolak dengan pesan "belum didukung".
- Referensi fungsi: entri MAKEARRAY dan PERCENTOF.
- Tes: 16 kasus mesin untuk keempat fungsi.

### Catatan
- Konstanta array (`{1,3}`) dan INDEX masih belum dikenal mesin.

## 2026-12-09 — Pelajaran BYROW, BYCOL, REDUCE & SCAN

### Ditambah
- Pelajaran **BYROW, BYCOL, REDUCE & SCAN** (`/learn/advanced-formulas/byrow`), pelajaran ke-3 modul Rumus lanjutan, 16 kartu dalam bahasa Inggris dan Indonesia. Kasus: unit terjual 8 sales selama Januari–April. Isinya: satu hasil per baris/kolom dengan LAMBDA, LAMBDA harus menghasilkan satu nilai (`#CALC!`), memakai parameter bukan rentang asli, nama di samping hasil dengan HSTACK, total berjalan dengan SCAN, dan hasil akhir dengan REDUCE.
- Proyek 4 soal (`scripts/buat_soal_byrow.py`): total per sales, jumlah bulan sesuai target, total per bulan, dan total berjalan tim.
- Mesin rumus: BYROW, BYCOL, SCAN, REDUCE (`initial_value` boleh kosong; akumulator REDUCE boleh array). Contoh rumus di pesan galat mengikuti pemisah bahasa halaman.
- Referensi fungsi: entri BYCOL dan SCAN; BYROW, BYCOL, REDUCE, SCAN menaut ke pelajaran ini.
- Pelajaran masuk daftar uji Excel 365 (`docs/uji-excel.md`). Tes: rumus acuan proyek kedua bahasa dan 18 kasus mesin.

### Diubah
- Label pelajaran Rumus lanjutan menjadi "dari 3" / "of 3".

## 2026-12-09 — Persiapan uji pengguna

### Ditambah
- Bagian **"How clear was this lesson?"** di akhir setiap halaman pelajaran: skala 1–5 dan komentar opsional (≤ 500 karakter), dengan pengingat agar tidak menulis data pribadi. Formulir HTML biasa (`POST /learn/{modul}/{slug}/feedback`, CSRF, 10 kiriman per IP per jam), berfungsi tanpa JavaScript. Kartu "All cards done" menautkan ke bagian ini.
- Umpan balik disimpan sebagai peristiwa `umpan_balik` (ADR 0014), tanpa tabel atau migrasi D1 baru, diikat ke pengguna anonim yang sama dengan progres.
- `/admin/metrik`: tabel **Per pelajaran** (mulai dan selesai kartu, tiga titik berhenti terbanyak, pengguna yang mengunggah dan lulus semua, soal paling sering gagal dari 500 unggahan terakhir, rata-rata kejelasan dari kiriman terakhir tiap pengguna) dan **Komentar terbaru** (50 terakhir).
- ADR 0014 dan spesifikasi `docs/specs/uji-pengguna.md`. Tes formulir, validasi, dan laporan admin.

## 2026-12-09 — Daftar uji Excel 365 sungguhan

### Ditambah
- `docs/uji-excel.md`: rumus siap tempel (versi Indonesia `;` dan Inggris `,`) untuk 16 soal proyek yang belum pernah diuji di Excel 365 asli, dengan ringkasan hasil yang diharapkan, cara menguji, dan hal yang paling perlu diperhatikan per pelajaran (mis. LAMBDA dari Name Manager, label Total, sel kiri atas PIVOTBY).
- `scripts/buat_daftar_uji.py` membuat dokumen itu dari `RUMUS_PROYEK` (tests/test_kartu.py) dan `kunci.yaml`, dengan awalan `Data!` pada rujukan sel. Daftar pelajaran yang diuji ada di `UJI`.
- Tes `test_daftar_uji_excel_mutakhir` gagal bila dokumen tidak sama dengan keluaran skrip.

### Diubah
- Roadmap menautkan keempat pelajaran yang belum diuji ke daftar uji. CLAUDE.md: pelajaran baru ditambahkan ke `UJI`.

## 2026-12-09 — Pelajaran GROUPBY & PIVOTBY

### Ditambah
- Pelajaran **GROUPBY & PIVOTBY** (`/learn/advanced-formulas/groupby`), pelajaran ke-2 modul Rumus lanjutan, 16 kartu dalam bahasa Inggris dan Indonesia. Kasus: 12 transaksi penjualan per wilayah/kota, produk, dan kuartal. Isinya: GROUPBY dengan `SUM`/`AVERAGE`/`COUNT`/`MAX`/`MIN` atau LAMBDA sendiri, baris Total (`total_depth`), beberapa kolom kelompok, judul kolom, `sort_order`, `filter_array`, dan tabel silang PIVOTBY.
- Proyek 4 soal (`scripts/buat_soal_groupby.py`): total per wilayah, per wilayah dan produk, peringkat wilayah, dan tabel silang wilayah × kuartal.
- Mesin rumus: GROUPBY dan PIVOTBY, serta nama fungsi tanpa kurung sebagai LAMBDA (*eta lambda*: `SUM`, `AVERAGE`, `COUNT`, `COUNTA`, `MAX`, `MIN`). Yang belum didukung (subtotal dengan beberapa kolom kelompok, `field_headers` 2, array urutan, `field_relationship`, judul di hasil PIVOTBY, `relative_to`/PERCENTOF) memberi pesan "belum didukung".
- Referensi GROUPBY dan PIVOTBY menaut ke pelajaran ini.
- Tes: rumus acuan proyek kedua bahasa, 16 kasus mesin GROUPBY/PIVOTBY, dan penilai.

### Diubah
- Penilai (dan pembanding mesin) menganggap sel kosong sama dengan teks kosong, karena sel kiri atas hasil PIVOTBY bisa tersimpan sebagai keduanya. Awalan `_xleta.` (nama fungsi sebagai LAMBDA di file Excel) ikut dibuang saat membaca rumus.
- Label LET & LAMBDA menjadi "dari 2" / "of 2"; ringkasan modul Rumus lanjutan menyebut rekap data.

## 2026-12-09 — Pelajaran VSTACK, HSTACK & CHOOSECOLS

### Ditambah
- Pelajaran **VSTACK, HSTACK & CHOOSECOLS** (`/learn/dynamic-arrays/vstack`), pelajaran ke-6 modul Dynamic arrays, 16 kartu dalam bahasa Inggris dan Indonesia. Kasus: laporan penjualan dua cabang yang urutan kolomnya berbeda. Isinya: VSTACK menumpuk menurut posisi (bukan judul), CHOOSECOLS untuk menyamakan urutan kolom, `#N/A` saat lebar array berbeda, satu baris judul dengan DROP/TAKE, HSTACK, dan hasil tumpukan diolah FILTER, SORT, TAKE.
- Proyek 4 soal (`scripts/buat_soal_vstack.py`): satu daftar gabungan, hanya Coffee/Kopi, tiga penjualan terbesar, dan dua kolom Rep/Sales dan Units/Unit dari kedua cabang.
- Referensi fungsi VSTACK, HSTACK, CHOOSECOLS, TAKE, dan DROP menaut ke pelajaran ini.
- Tes: rumus acuan proyek kedua bahasa.

### Diubah
- Label pelajaran Dynamic arrays menjadi "dari 6" / "of 6". Pengguna yang sudah menamatkan modul ini dihitung tamat lagi setelah lulus pelajaran baru.

## 2026-12-09 — Referensi fungsi menautkan ke pelajaran

### Diubah
- Halaman referensi fungsi menampilkan kartu "Go deeper / Pelajari lebih dalam" untuk setiap fungsi yang punya pelajaran. Sebelumnya hanya FILTER. Sekarang ada 16 fungsi: FILTER, SORT, SORTBY, UNIQUE, SEQUENCE, XLOOKUP, TEXTSPLIT, TEXTBEFORE, TEXTAFTER, TEXTJOIN, CONCAT, IFS, SWITCH, LET, LAMBDA, dan MAP, di kedua bahasa. Tautan memakai ID tetap `<id modul>/<id pelajaran>`, jadi tetap benar bila slug URL berganti.
- Tes: setiap tautan pelajaran di referensi menuju pelajaran yang tersedia.

## 2026-12-09 — Pelajaran TEXTSPLIT, TEXTBEFORE & TEXTAFTER

### Ditambah
- Pelajaran **TEXTSPLIT, TEXTBEFORE & TEXTAFTER** (`/learn/foundations-365/textsplit`), pelajaran ke-5 modul Fondasi 365, 16 kartu dalam bahasa Inggris dan Indonesia. Kasus: direktori karyawan (nama lengkap, email, keahlian dipisah koma, kode kartu `KOTA-TAHUN-NOMOR`). Isinya: memotong di pemisah, `instance_num` ke-n dan negatif, `#N/A` dan `if_not_found`, hasil berupa teks (nol di depan tetap), TEXTSPLIT ke kolom atau baris, dan pola TEXTJOIN → TEXTSPLIT → UNIQUE untuk satu kolom daftar.
- Proyek 4 soal (`scripts/buat_soal_textsplit.py`): nama depan, nomor kartu, keahlian satu karyawan dipecah ke kolom, dan daftar keahlian unik yang urut.
- Mesin rumus: TEXTBEFORE dan TEXTAFTER (per sel pada rentang; `instance_num` negatif, `match_mode`, `match_end`, `if_not_found`) dan TEXTSPLIT (pemisah kolom dan baris, `ignore_empty`, `match_mode`, `pad_with`; rentang sebagai teks menghasilkan bagian pertama tiap sel). Pemisah berupa array konstanta belum didukung.
- Tes: rumus acuan proyek kedua bahasa dan 22 kasus mesin fungsi teks.

### Diubah
- Label pelajaran Fondasi 365 menjadi "dari 5" / "of 5".
- Lembar mini menggeser tampilannya ke sel hasil bila data yang lebar (mis. kolom email) mendorong sel itu keluar layar. Berlaku di semua pelajaran.

## 2026-12-09 — HEAD dijawab seperti GET

### Diperbaiki
- FastAPI hanya mendaftarkan GET, jadi permintaan HEAD ke halaman mana pun dijawab 405. Pemantau uptime dan pemeriksa tautan yang memakai HEAD bisa mengira situsnya rusak. Middleware `MiddlewareHead` (`app/main.py`) kini menjawab HEAD dengan status dan header yang sama seperti GET, tanpa badan.
- `/login/verify` sengaja tetap 405 untuk HEAD: tokennya sekali pakai, dan pemindai tautan email yang mengirim HEAD tidak boleh menghabiskannya. HEAD ke `/pro` tidak dicatat sebagai peristiwa `klik_pro`.
- Tes: HEAD ke halaman, unduhan, referensi, `robots.txt`, `sitemap.xml`, berkas statis, 404, dan pengalihan bahasa; HEAD tidak mencatat klik Pro dan tidak memakai token masuk.

## 2026-12-09 — Pelajaran LET & LAMBDA

### Ditambah
- Modul 4 **Advanced formulas / Rumus lanjutan** (`/learn/advanced-formulas`) dengan pelajaran **LET & LAMBDA** (`let-lambda`), 16 kartu dalam bahasa Inggris dan Indonesia. Pelajaran ini mengajarkan memberi nama perhitungan dengan LET, membuat dan memanggil fungsi sendiri dengan LAMBDA, menyimpannya di Name Manager, dan MAP + LAMBDA supaya AND/OR bekerja per baris. Kasus: pesanan grosir (USD di versi Inggris, rupiah di versi Indonesia).
- Proyek 4 soal (`scripts/buat_soal_let_lambda.py`): nilai bersih dengan LET, pesanan besar dengan LET + FILTER, label ukuran pesanan dengan LAMBDA, dan pesanan prioritas dengan MAP + LAMBDA + AND.
- Mesin rumus: LET (nama bertingkat), LAMBDA (dipanggil langsung, disimpan di LET lalu dipanggil dengan namanya, closure), MAP, AND, OR. LAMBDA yang tidak dipanggil menghasilkan `#CALC!`; nama yang salah eja atau mirip alamat sel menghasilkan `#NAME?` dengan penjelasan.
- Penilai: `wajib_fungsi: [LAMBDA]` juga terpenuhi bila rumus memanggil nama di Name Manager yang isinya LAMBDA.
- Tes: rumus acuan proyek kedua bahasa, 16 kasus mesin LET/LAMBDA/MAP, dan penilaian LAMBDA langsung maupun lewat Name Manager.

### Diubah
- Pesan error mesin yang sudah spesifik tidak lagi diganti penjelasan umum kode errornya (mis. `#CALC!` dari LAMBDA tidak dijelaskan sebagai FILTER kosong).
- Daftar fungsi "belum didukung" di pesan error: LET dan LAMBDA keluar; BYROW, BYCOL, REDUCE, SCAN, MAKEARRAY masuk.

## 2026-12-08 — Catatan pemisah argumen di referensi mengikuti bahasa isi

### Diperbaiki
- `/en/reference` masih menyebut contoh memakai titik koma (`;`), padahal referensi versi Inggris memakai koma. Catatan di `app/templates/referensi.html` kini mengikuti bahasa isi referensi yang tampil (`bahasa_referensi()`), bukan bahasa halaman: koma untuk isi Inggris, titik koma untuk isi Indonesia. Satu teks baru di katalog beserta terjemahan Indonesianya.
- Tes `test_catatan_pemisah_mengikuti_bahasa_referensi`, termasuk halaman Indonesia yang memakai isi Inggris sebagai cadangan.

## 2026-12-08 — CSP mengizinkan Cloudflare Web Analytics

### Diperbaiki
- Cloudflare menyisipkan skrip Web Analytics (`static.cloudflareinsights.com/beacon.min.js`) di setiap halaman produksi, tetapi CSP hanya mengizinkan skrip dari situs sendiri. Akibatnya skrip itu diblokir, analitik Cloudflare tidak menerima data, dan console browser menampilkan error di setiap halaman. CSP kini mengizinkan skrip dari `https://static.cloudflareinsights.com` dan pengiriman data ke `https://cloudflareinsights.com`, tidak lebih. Tes header keamanan memeriksa kedua arahan itu persis.

## 2026-12-08 — Slug URL pelajaran migrasi dalam bahasa Inggris

### Diubah
- `/learn/migrating-to-365/vlookup-ke-xlookup` menjadi `/learn/migrating-to-365/vlookup-to-xlookup`, dan `cse-ke-dynamic-array` menjadi `cse-to-dynamic-arrays`, di kedua bahasa. Nama berkas unduhan ikut slug baru.

### Ditambah
- `id` dan `alias` untuk pelajaran di `content/kurikulum.yaml`, seperti yang sudah ada untuk modul. ID pelajaran (kunci progres di database dan `localStorage`) tetap `migrasi-365/vlookup-ke-xlookup` dan `migrasi-365/cse-ke-dynamic-array`, jadi progres yang ada tidak hilang (ADR 0013).
- Pengalihan 301 dari slug pelajaran lama ke slug baru, termasuk dari URL sebelum i18n (`/belajar/migrasi-365/...`) dalam sekali pengalihan.
- Tes: pengalihan slug lama, unduhan lewat slug lama, ID pelajaran tetap, dan progres kartu dengan ID lama.

## 2026-12-08 — i18n fase 4: bahasa Inggris jadi bawaan

### Diubah
- `BAHASA_BAWAAN` di `app/i18n.py` menjadi `"en"`. Pengunjung tanpa cookie `bahasa` yang browsernya tidak meminta `en` maupun `id` kini diarahkan ke `/en/`. Browser berbahasa Indonesia, cookie yang sudah ada, dan URL lama sebelum i18n tetap ke `/id/`.
- `hreflang="x-default"` di halaman dan sitemap menunjuk versi Inggris.
- Tes pemilihan bahasa diperbarui untuk bawaan baru, ditambah kasus `Accept-Language: id-ID`. Tes halaman publik dan daftar tunggu kini membuka `/id/...` langsung.

## 2026-12-08 — i18n fase 3 selesai: referensi fungsi dalam bahasa Inggris

Dengan referensi ini, `/en/` tidak lagi menampilkan konten Indonesia di mana pun. Fase 3 selesai dan menunggu tinjauan pemilik; berikutnya fase 4 (bahasa Inggris jadi bawaan).

### Ditambah
- `content/referensi/en/fungsi.yaml`: 37 fungsi yang sama dengan versi Indonesia, dengan pemisah `,`, contoh memakai data pelajaran FILTER versi Inggris, dan kasus global (nomor telepon gaya AS, pajak penjualan 10% di contoh LAMBDA).
- Tes `test_referensi_sama_antarbahasa`: kedua versi memuat fungsi yang sama dalam urutan yang sama, kategori yang sepadan satu-satu, tautan `terkait`/`pelajaran` yang sama, jumlah argumen dan contoh yang sama, dan versi Inggris tanpa pemisah `;`.

### Diubah
- `test_referensi_belum_diterjemahkan_memakai_versi_inggris` menyiapkan sendiri keadaan foldernya (menghapus `id/` di salinan konten), karena `en/` kini sudah ada.

## 2026-12-08 — i18n fase 3, modul 3: Migrasi ke 365 dalam bahasa Inggris

Kedua belas pelajaran kini tersedia dalam bahasa Inggris. Yang masih memakai konten Indonesia di `/en/` tinggal referensi fungsi.

### Ditambah
- `en/` untuk VLOOKUP → XLOOKUP, rumus CSE → dynamic array, dan SUMIFS + UNIQUE vs PivotTable: `kartu.yaml` ditulis ulang dalam bahasa Inggris, `soal.xlsx` dan `kunci.yaml` dibuat dengan `--bahasa en`, nilai uang dalam USD.
- Kode barang versi Inggris memakai huruf yang urutannya sama dengan versi Indonesia (B<K<M menjadi B<C<D), supaya contoh jebakan VLOOKUP tanpa `FALSE` pada kode tidak urut memberi hasil yang sama.
- Judul dan ringkasan modul "Migrating to 365" dan judul pelajaran "CSE formulas → dynamic arrays" di `content/kurikulum.yaml`.
- `RUMUS_PROYEK["en"]` untuk ketiga pelajaran.

## 2026-12-08 — i18n fase 3, modul 2: Dynamic arrays dalam bahasa Inggris

`/en/learn/dynamic-arrays/...` kini menampilkan pelajaran, file latihan, dan kunci dalam bahasa Inggris. Tinggal modul Migrasi ke 365 dan referensi fungsi yang masih memakai konten Indonesia.

### Ditambah
- `en/` untuk Spill & operator #, FILTER, SORT & SORTBY, UNIQUE, dan SEQUENCE: `kartu.yaml` ditulis ulang dalam bahasa Inggris, `soal.xlsx` dan `kunci.yaml` dibuat dengan `--bahasa en`. Data dipetakan satu-satu dari versi Indonesia (wilayah Northeast/Midwest/West, cabang Boston/Chicago/Denver, nilai uang dalam USD), pajak penjualan 10%, setoran tabungan $250 per bulan.
- Ringkasan bahasa Inggris modul "Dynamic arrays" di `content/kurikulum.yaml`.
- `RUMUS_PROYEK["en"]` untuk kelima pelajaran.

### Diubah
- Tes cadangan bahasa di `tests/test_i18n.py` tidak lagi bergantung pada modul yang belum diterjemahkan: tiap tes menyiapkan sendiri keadaan foldernya di salinan `content/`.

## 2026-12-08 — i18n fase 3, modul 1: Fondasi 365 dalam bahasa Inggris

`/en/learn/foundations-365/...` kini menampilkan pelajaran, file latihan, dan pesan penilai dalam bahasa Inggris. Modul lain masih memakai konten Indonesia dengan pemberitahuan.

### Ditambah
- `en/` untuk Table & structured references, XLOOKUP, IFS & SWITCH, dan TEXTJOIN & CONCAT: `kartu.yaml` ditulis ulang dalam bahasa Inggris, `soal.xlsx` dan `kunci.yaml` dibuat dengan `--bahasa en`. Data dipetakan satu-satu dari versi Indonesia dengan kasus global dan USD, dengan lembar `Instructions`, `Task1`…`Task4` dan Table `Sales`.
- Judul dan ringkasan modul "Foundations 365" di `content/kurikulum.yaml`.
- `RUMUS_PROYEK["en"]` untuk keempat pelajaran.
- Tes: file Inggris (lembar `Task1`…) dinilai lulus dan progresnya tersimpan dengan kunci urutan soal, sehingga terlihat di `/id/` (ADR 0012).

### Diubah
- `tests/test_web.py` memuat isi pelajaran dalam bahasa halaman yang diuji, dan mengisi `soal_lulus` lewat `kunci_soal()`. `buat_jawaban()` di `tests/test_penilai.py` menerima folder pelajaran mana pun.
- Spesifikasi i18n: catatan fase 3, tabel kemajuan per modul, dan pertanyaan mata uang ditutup (USD).

## 2026-12-08 — i18n fase 2: konten per bahasa

Persiapan menulis konten bahasa Inggris. Tidak ada perubahan yang terlihat di `/id/`. Di `/en/`, isi pelajaran kini ditandai `lang="id"`.

### Ditambah
- Pemuat konten dengan cadangan dua arah (`URUTAN_CADANGAN` di `app/konten.py`): halaman memakai konten bahasanya bila ada, bila belum memakai bahasa lain dengan pemberitahuan. Pemberitahuan baru untuk arah "belum diterjemahkan ke bahasa Indonesia" (3 teks di katalog).
- `jalankan(...)` di `scripts/soal_umum.py` dengan opsi `--bahasa en|id|semua` dan `--keluar`. Teks tetap file soal per bahasa (`TEKS_UMUM`), termasuk versi Inggris.
- Tes: struktur sama antarbahasa dan folder bahasa lengkap (`tests/test_kartu.py`); cadangan dua arah untuk pelajaran dan referensi, judul kurikulum per bahasa (`tests/test_i18n.py`).
- [ADR 0012](docs/adr/0012-kunci-progres-soal-menurut-urutan.md): kunci progres soal menurut urutan.

### Diubah
- Berkas pelajaran pindah ke `content/<modul>/<pelajaran>/id/` dan referensi ke `content/referensi/id/fungsi.yaml` (`git mv`, isi tidak berubah).
- `content/kurikulum.yaml`: `judul` dan `ringkas` yang berbahasa Indonesia menjadi peta per bahasa.
- Kedua belas skrip `scripts/buat_soal_*.py` memakai `jalankan(..., id={...})`. Hasilnya diperiksa sama persis dengan berkas yang ada.
- `soal_lulus` diisi `Soal<n>` menurut urutan soal, bukan nama lembar hasil penilaian. Nilainya sama untuk semua data lama.
- `RUMUS_PROYEK` di `tests/test_kartu.py` dipisah per bahasa. Jalur di `tests/test_penilai*.py`, `scripts/rekam_excel365.py`, dan `scripts/siapkan_uji_excel_web.py` mengikuti folder `id/`.
- Dokumen: spesifikasi i18n (catatan implementasi fase 2), format kartu, CLAUDE.md (cara membuat pelajaran baru), `docs/terjemahan.md`, roadmap, README.

## 2026-12-08 — Kontainer diganti saat image berubah

### Diperbaiki
- Deploy i18n fase 1 berhasil dibangun, tetapi situs tetap melayani image lama, karena dengan kebijakan `durable-object` kontainer yang sedang jalan tidak diganti otomatis. `cloudflare/worker.ts` kini memeriksa image kontainer sekali per umur Durable Object (`inspect()`), lalu menghentikan dan menyalakan ulang kontainer bila image-nya bukan `images.base`.

## 2026-12-08 — i18n fase 1: infrastruktur bahasa

Antarmuka kini ditulis dalam bahasa Inggris dan diterjemahkan ke bahasa Indonesia. Konten pelajaran masih Indonesia (fase 2–3). `/id/...` tampil seperti sebelumnya; `/en/...` menampilkan antarmuka Inggris dengan pemberitahuan bahwa kontennya baru tersedia dalam bahasa Indonesia.

### Ditambah
- `app/i18n.py`:
  - `MiddlewareBahasa` melepas awalan `/en`/`/id` sebelum routing, mengisi bahasa permintaan, dan mengingat pilihan di cookie `bahasa`;
  - `/` dialihkan sesuai cookie lalu `Accept-Language`;
  - katalog `.po` dibaca langsung tanpa kompilasi `.mo`.
- `locales/messages.pot` dan `locales/id/LC_MESSAGES/messages.po`: 307 teks dengan terjemahan Indonesia yang memakai teks situs sebelumnya. `babel.cfg` untuk ekstraksi.
- Tautan ganti bahasa di kepala halaman, `<link rel="alternate" hreflang>`, dan sitemap untuk kedua bahasa.
- `tests/test_i18n.py` (24 tes):
  - pemilihan bahasa, URL lama, cookie;
  - pesan penilai per bahasa, progres lintas bahasa, kamus JS;
  - kelengkapan katalog dan kecocokan placeholder.
- `docs/terjemahan.md`: cara pemilik menyunting terjemahan.

### Diubah
- **Rute halaman** berbahasa Inggris dan ber-awalan bahasa. Contoh: `/belajar/fondasi-365/xlookup` menjadi `/id/learn/foundations-365/xlookup`, `soal.xlsx` menjadi `practice.xlsx`, `nilai` menjadi `grade`, `laporan` menjadi `report`. URL lama dialihkan 301 (POST: 308).
- **Slug modul:** `fondasi-365` menjadi `foundations-365` dan `migrasi-365` menjadi `migrating-to-365`. `id` modul di `kurikulum.yaml` tetap, jadi ID pelajaran dan progres tidak berubah. Slug lama dicatat di `alias`.
- **Teks di kode** (template, `main.py`, `auth.py`, `grader/penilai.py`, `mesin-rumus.js`, `kartu.js`, `lembar-mini.js`) kini berbahasa Inggris, lewat `_()`/`ngettext` dan `tr()`/`trN()`.
- **Format angka** di lembar latihan dan waktu di halaman progres mengikuti bahasa halaman.
- **Penilai:** tanpa aplikasi web, pesan berbahasa Inggris. Penyebab error kini kalimat terpisah dari "Your formula returns X".
- `scripts/uji_asap.py` memeriksa kedua bahasa dan pengalihan URL lama.
- Dependensi baru `Babel==2.19.0`. Dockerfile menyalin `locales/`.

## 2026-12-08 — Keputusan i18n: bahasa Inggris sebagai sumber

### Ditambah
- ADR 0011: bahasa Inggris menjadi bahasa sumber, bahasa Indonesia menjadi terjemahan. URL ber-awalan `/en/` dan `/id/`, gettext (Babel) untuk teks tampilan, konten per bahasa. Menggantikan ADR 0001.
- `docs/specs/i18n.md`: desain dan lima fase migrasi (infrastruktur, konten per bahasa, konten Inggris, Inggris jadi bawaan, perbaikan terjemahan).

### Diubah
- ADR 0001 berstatus "Digantikan oleh 0011". Prinsip konten di CLAUDE.md menyebut bahasa sumber dan kasus kerja per bahasa.

## 2026-12-08 — Deploy pertama

Situs hidup di https://learnexcel.vvizh.com (build Workers Builds `fff5db6b`). Uji asap: 13/15 lolos. Dua yang gagal diperbaiki di sini; setelah build `9bad4e1e` uji asap 15/15 lolos. Pemeriksaan pengalihan http di skrip kini mengirim User-Agent, karena Cloudflare menolak User-Agent bawaan Python dengan 403. Akses aplikasi GitHub Cloudflare ke repo sudah dibetulkan pemilik supaya push ke `main` memicu build otomatis.

### Diperbaiki
- Worker mengalihkan `http://` ke `https://` (301). Pengalihan ditangani Worker, bukan setelan zona, karena domain utama vvizh.com dipakai situs lain.
- `scripts/uji_asap.py` membaca skor dari `class="big"`. Pola "N dari M" yang lama ikut menangkap label kartu ("Kartu 1 dari 12"), sehingga unggahan yang sebenarnya lulus 4/4 tercatat gagal.

### Diubah
- Deploy command Workers Builds menjadi `npx cf deploy --force`, supaya `cloudflare.config.ts` di repo menjadi sumber kebenaran. Pengisian secret lewat CLI sempat membuat setelan dashboard berbeda (compatibility date, observability), dan deploy tanpa `--force` dibatalkan.

## 2026-12-08 — Domain dan jalur deploy

### Diubah
- `cloudflare.config.ts`: domain `learnexcel.vvizh.com` (custom domain Worker dan `APP_BASE_URL`), dan ID D1 dikunci supaya deploy tidak membuat database baru.

### Ditambah
- Resource Cloudflare: D1 `belajar-excel` (APAC, read replica mati, migrasi `0001_awal.sql` terpasang) dan bucket R2 `belajar-excel-lampiran` (APAC).
- `docs/specs/cloudflare.md`: jalur utama deploy lewat Workers Builds dari repo GitHub privat, karena storage laptop tidak cukup untuk Docker Desktop. Deploy dari laptop menjadi jalur cadangan.

## 2026-12-08 — Produksi di Cloudflare + progres anonim

Aplikasi siap dijalankan di Cloudflare Containers dengan data di D1 dan lampiran di R2. Login email ditunda sampai paket Pro; progres disimpan anonim per browser.

### Ditambah
- `app/d1.py`: penggerak D1 (`DB_DRIVER=d1`) yang meniru antarmuka `sqlite3` dan memanggil `http://d1.internal/query`.
- `app/lampiran.py`: lampiran laporan di R2 (`http://r2.internal`) atau folder lokal.
- `migrations/0001_awal.sql`: skema sebagai migrasi, dipakai D1 dan SQLite lokal (tabel `_migrasi`).
- `cloudflare/worker.ts` + `cloudflare.config.ts`: Durable Object `Aplikasi` yang memiliki kontainer (instance `basic`, tidur setelah 30 menit, tanpa internet), entrypoint `D1Gudang` dan `R2Gudang` (outbound intercept). Build: `vite.config.mts`, `package.json`, `tsconfig.json`.
- Progres anonim: unggahan yang dinilai atau kemajuan kartu membuat pengguna tanpa email dan cookie `sesi` 365 hari. Pembuatan dibatasi 20 per IP per jam.
- `ADMIN_TOKEN`: halaman admin dibuka lewat HTTP Basic.
- `PERCAYA_CF_IP=1`: IP pengguna dibaca dari `CF-Connecting-IP` (diisi Worker).
- `tests/gudang_palsu.py`: tiruan Worker Gudang. Semua tes web kini dijalankan dengan SQLite dan D1 tiruan, ditambah 11 tes progres anonim, admin, migrasi DB lama, dan token atomik (188 tes).
- Spesifikasi `progres-anonim.md`, ADR 0010; ADR 0009 diterima.

### Diubah
- Setiap pernyataan SQL langsung tersimpan (autocommit), sama seperti D1. Pemakaian token masuk kini satu pernyataan atomik (`on conflict do nothing`), dan pembuatan akun tidak lagi baca-lalu-tulis.
- `pengguna.email` boleh kosong; `laporan.file` (BLOB) diganti `laporan.file_kunci`. Database SQLite lokal lama ditingkatkan otomatis.
- Login email (`/masuk`, `/keluar`) hanya aktif bila `AKUN_EMAIL=1`. Bila login dari browser dengan progres anonim, emailnya ditempelkan ke pengguna anonim itu.
- Navigasi: tautan Progres selalu tampil, tombol Masuk hanya bila akun email aktif. Halaman Progres dan pelajaran menjelaskan bahwa progres tersimpan di browser.
- Konfigurasi produksi: `ADMIN_TOKEN` wajib; SMTP hanya wajib bila `AKUN_EMAIL=1`.
- Sesi berlaku 365 hari (sebelumnya 30 hari).
- `Dockerfile` ikut menyalin `migrations/`; `deploy.md` (VPS) menjadi opsi cadangan; ADR 0006 digantikan 0009.

## 2026-12-07 — Sistem desain "Peta Jalur Komuter"

Tampilan lama yang terasa seperti templat diganti total. Kurikulum kini digambar sebagai peta jalur komuter.

### Ditambah
- `DESIGN.md` (token, komponen, aturan) dan `PRODUCT.md` (konteks produk untuk keputusan desain).
- Font Overpass dan Overpass Mono (woff2 variabel, lisensi OFL di `app/static/font/OFL.txt`), di-host sendiri sesuai CSP.
- Warna jalur per modul (`jalur` di `app/konten.py`): Fondasi 365 vermilion, Dynamic arrays teal, Migrasi ke 365 kuning.
- Beranda: peta jaringan semua modul dengan penanda "Mulai di sini" / "Anda di sini" menuju pelajaran pertama yang belum lulus.
- Logo sementara berupa simpul jalur (SVG), `theme-color`, preload font.
- ADR 0008.

### Diubah
- `gaya.css` ditulis ulang. Nama kelas yang dipakai JavaScript tetap; alias token lama dipertahankan.
- Sidebar, halaman Belajar, dan Progres memakai peta strip vertikal per modul.
- Halaman pelajaran: lencana jalur + "Stasiun N dari M", bar kemajuan kartu berupa stasiun di garis, tiga langkah proyek berupa stasiun.
- Halaman Pro memakai tabel perbandingan paket; Referensi memakai daftar, bukan kartu.
- Ikon glyph (✓, ▶, ←, 🎉) diganti panah SVG dan tanda status CSS dengan teks pembaca layar.
- Header kartu: judul di kiri, jenis kartu di kanan (tidak ada lagi label huruf kapital di atas judul).

## 2026-12-07 — Laporkan nilai salah

Pengguna bisa memberi tahu bila menurutnya penilaian salah, dan boleh melampirkan file jawabannya supaya tim bisa memeriksa.

### Ditambah
- Tautan "Nilainya terasa salah? Laporkan" di bawah hasil penilaian (juga saat file ditolak). Formulirnya berisi komentar, lampiran file (opsional), dan email (opsional, untuk yang belum masuk). Formulir dibangun dengan `<details>`, jadi tetap jalan tanpa JavaScript.
- `POST /belajar/{modul}/{slug}/laporan`:
  - file lampiran diperiksa seperti unggahan biasa, dibersihkan dari nama penyusun dan folder simpan, lalu dinilai ulang di server;
  - batas 5 laporan per IP per jam;
  - peristiwa analitik `laporan_nilai`.
- Tabel `laporan`. File lampiran dihapus otomatis 90 hari setelah laporan masuk, sedangkan teksnya tetap disimpan.
- `/admin/laporan` (daftar 100 terbaru) dan unduhan file lampiran, hanya untuk `ADMIN_EMAILS`. Tautan ke sana dari `/admin/metrik`.
- `bersihkan_metadata()` di penilai, dipakai juga oleh `scripts/rekam_excel365.py`.
- 6 tes web.
- Spesifikasi `docs/specs/laporan-nilai.md`, ADR 0007.

### Diubah
- `mvp.md`: pengecualian "file tidak disimpan" untuk file yang dilampirkan di laporan.
- `deploy.md`: cadangan database harus dijaga sama rahasianya dengan server.

## 2026-12-07 — Pemantauan unggahan per aplikasi pembuat file

Uji dengan Excel for the web diputuskan tidak dikerjakan sebelum deploy. Gantinya, setiap unggahan dipantau supaya masalah dari aplikasi tertentu cepat terlihat.

### Ditambah
- `aplikasi_pembuat()` di penilai: membaca `Application` + `AppVersion` dari `docProps/app.xml` (hanya dua isian itu). Hasil penilaian membawa `aplikasi`.
- Peristiwa `latihan_dikirim` mencatat `lulus_semua` dan `aplikasi`.
- `/admin/metrik`: tabel unggahan per aplikasi (jumlah, lulus semua, rata-rata soal lulus).
- `scripts/siapkan_uji_excel_web.py` dan `python scripts/rekam_excel365.py --dari-web <folder>`: siap dipakai bila nanti uji Excel for the web dibutuhkan. Folder kerjanya, `uji-excel-web/`, diabaikan git.
- Tes: aplikasi pembuat file dari file Excel 365 asli dan dari soal buatan openpyxl; tabel per aplikasi di `/admin/metrik`.

### Diubah
- `scripts/rekam_excel365.py`: penyusunan rumus acuan dipindah ke `rencana_benar()` supaya bisa dipakai ulang.

## 2026-12-07 — Persiapan deploy

Aplikasi siap dijalankan di internet sebagai satu kontainer dengan disk persisten (ADR 0006). **Belum dideploy**: penyedia server, domain, dan SMTP masih menunggu keputusan pemilik produk.

### Ditambah
- `Dockerfile` (python 3.12-slim, pengguna non-root, volume `/data`, `HEALTHCHECK`, uvicorn 1 worker + `--proxy-headers`), `.dockerignore`, `docker-compose.yml` + `deploy/Caddyfile` (HTTPS otomatis), `.env.contoh` berisi semua variabel lingkungan.
- `APP_ENV=produksi`: aplikasi menolak start bila `APP_SECRET` (≥ 32 karakter), `APP_BASE_URL` (https), `SMTP_HOST`, atau `SMTP_FROM` belum benar.
- `GET /healthz`; header keamanan (CSP, `X-Frame-Options`, `nosniff`, `Referrer-Policy`, `Permissions-Policy`, HSTS di luar mode dev).
- Batas laju di memori (`app/batas.py`): masuk 5/email dan 10/IP per 15 menit, unggah 30/IP per 5 menit; balasan 429.
- `scripts/cadangkan_db.py`: cadangan SQLite yang aman saat aplikasi berjalan + `integrity_check`.
- `scripts/uji_asap.py`: uji asap situs yang sudah dideploy (halaman, HTTPS/HSTS, header keamanan, unggah jawaban Excel 365 asli).
- SMTP port 465 (TLS langsung) selain 587 (STARTTLS).
- `.gitattributes`: Dockerfile, Compose, Caddyfile, dan `.env.contoh` selalu berakhir baris LF, juga saat di-checkout di Windows.
- 5 tes web baru (healthz/header, penjaga produksi, HSTS + cookie Secure, batas laju, SMTP gagal).
- Spesifikasi `docs/specs/deploy.md`, ADR 0006.

### Diubah
- `requirements.txt` hanya dependensi jalan dengan versi dikunci; pytest dan httpx pindah ke `requirements-dev.txt`.
- SQLite memakai mode WAL dan `busy_timeout`; `jti` tautan masuk yang kedaluwarsa dibersihkan.
- Hosting di `mvp.md`: dari "serverless" menjadi satu kontainer dengan disk (ADR 0006).

### Diperbaiki
- SMTP yang gagal tidak lagi menghasilkan galat 500; pengguna mendapat pesan 503 "gagal dikirim, coba lagi".

## 2026-12-07 — Uji penilai dengan Excel 365 asli

Rumus acuan ke-48 soal proyek (12 pelajaran) diisi ke `soal.xlsx` lewat Excel desktop 365 (build 20729), disimpan oleh Excel, lalu dinilai. **Semua 48 lulus.** Hal yang kini dipastikan dari file asli: awalan `_xlfn.`/`_xlfn._xlws.`, `A5#` tersimpan sebagai `_xlfn.ANCHORARRAY(A5)`, seluruh Table sebagai `Penjualan[]`, dan hasil satu sel pun bisa tersimpan sebagai rumus array.

### Ditambah
- `scripts/rekam_excel365.py`: merekam file jawaban dari Excel asli (butuh Windows + Excel + pywin32) ke `tests/data/excel365/`, dengan nama pengguna Office dan folder simpan dibersihkan dari file.
- `tests/test_penilai_excel365.py`: 12 file jawaban benar harus lulus semua, 9 kasus (8 salah + 1 jawaban Ctrl+Shift+Enter) harus dinilai dengan kode yang tepat, dan file rekaman tidak boleh berisi data pribadi. Total 110 tes, ditambah 15 cek mesin VLOOKUP terhadap hasil Excel.
- Kunci soal boleh punya `spasi_penting: true`: spasi di awal/akhir teks ikut dinilai. Dipakai Soal 1 TEXTJOIN (nama lengkap harus di-TRIM).

### Diperbaiki
- `#SPILL!` dan `#CALC!` dari Excel 365 tersimpan sebagai `#VALUE!` + rich value, sehingga penilai salah menjelaskan "ukuran rentang tidak sama". Kini penilai membaca `errorType` di `xl/richData/` (8 = `#SPILL!`, 13 = `#CALC!`).
- Soal 1 TEXTJOIN lulus walau nama tanpa nama belakang berakhir spasi (penilai memotong spasi). Kini ditolak dengan petunjuk TRIM (`spasi_beda`).
- Hasil yang sebagian selnya error (mis. `#N/A` dari IFS tanpa `TRUE`) kini dilaporkan sebagai `error_sebagian` dengan penjelasan error itu, bukan "isinya belum cocok".
- Mesin rumus: VLOOKUP pencocokan perkiraan kini berhenti bila titik tengah pencarian biner cocok persis, seperti Excel 365. Sebelumnya `VLOOKUP("M-201";A2:D11;4)` memberi 12.000, padahal Excel memberi 9.000. Contoh di kartu (B-102, K-301, B-103 → 38.000) sudah sama dengan Excel. 15 hasil Excel dicatat sebagai tes di `tests/test_kartu.py`.

### Diubah
- `.gitignore`: `data/` menjadi `/data/` (hanya folder database di akar), supaya `tests/data/` ikut tersimpan.
- Dokumen: `docs/specs/mvp.md` (cara Excel menyimpan rumus dan error, `spasi_penting`, tes file Excel 365), `docs/roadmap.md`.

## 2026-12-07 — Pelajaran SUMIFS + UNIQUE vs PivotTable

### Ditambah
- Pelajaran **SUMIFS + UNIQUE vs PivotTable** (12 kartu), pelajaran 3 modul Migrasi ke 365. Dengan ini **semua 12 pelajaran MVP tersedia**.
  - Ringkasan per wilayah dibangun langkah demi langkah: UNIQUE, SUMIFS satu kriteria, kriteria berupa array, lalu HSTACK.
  - Cara menulis SUMIFS beserta prasyarat versi, total per produk, dan kartu perbaiki urutan argumen (kebiasaan dari SUMIF).
  - Rumus yang langsung berubah vs PivotTable yang perlu Refresh, dua syarat (bulan Feb), dan tabel silang wilayah × bulan dengan TRANSPOSE.
  - COUNTIFS dengan kriteria operator, kapan PivotTable tetap pilihan yang tepat (beserta GROUPBY/PIVOTBY), lab, dan ringkasan.
- Proyek 4 soal: total per wilayah, produk terlaris, Februari per wilayah, dan matriks wilayah × bulan. Dibuat oleh `scripts/buat_soal_sumifs_unique.py`.
- Mesin rumus: `SUMIF`, `SUMIFS`, `COUNTIFS`, `AVERAGEIFS` (kriteria boleh array; kriteria tegak dan mendatar menghasilkan tabel silang) dan `TRANSPOSE`.

### Diubah
- Tes web: karena semua pelajaran sudah tersedia, jalur "pelajaran belum tersedia → 404" diuji dengan menandai satu pelajaran sebagai belum tersedia lewat `monkeypatch`. Total 87 tes.
- Dokumen: `docs/specs/format-kartu.md`, `docs/roadmap.md`, `README.md`.

## 2026-12-07 — Pelajaran Rumus CSE → dynamic array

### Ditambah
- Pelajaran **Rumus CSE → dynamic array** (14 kartu), pelajaran 2 modul Migrasi ke 365:
  - arti kurung kurawal `{ }` dan Ctrl+Shift+Enter, SUM per baris (dan SUMPRODUCT) yang kini cukup Enter, kamus pola lama → 365 beserta prasyarat versi;
  - `SUM(IF)`/`MAX(IF)`/`MIN(IF)` menjadi fungsi yang sama dengan FILTER, membongkar `SUM(1/COUNTIF)` menjadi `ROWS(UNIQUE)`;
  - rumus INDEX/SMALL/IF/ROW yang disalin menjadi satu FILTER (+ SORT);
  - operator `@` (irisan implisit) di file lama, dengan kartu perbaiki yang menghapus `@`.
- Proyek 4 soal: setiap soal memberi rumus CSE lama yang harus ditulis ulang (total penjualan, transaksi terbesar Jawa Timur, jumlah sales berbeda, transaksi Bali). Dibuat oleh `scripts/buat_soal_cse.py`.
- Mesin rumus: `SUMPRODUCT`, `MAX`, `MIN`, `AVERAGE`, operator `@`, dan pesan khusus bila rumus diketik dengan `{=`. Total 85 tes.

### Diubah
- Tes web memakai "SUMIFS + UNIQUE vs PivotTable" sebagai contoh pelajaran yang belum tersedia.
- Dokumen: `docs/specs/format-kartu.md`, `docs/roadmap.md`, `README.md`.

## 2026-12-07 — Pelajaran VLOOKUP → XLOOKUP

### Ditambah
- Pelajaran **VLOOKUP → XLOOKUP** (14 kartu), pelajaran 1 modul Migrasi ke 365:
  - membaca rumus VLOOKUP warisan dan padanannya, kamus terjemahan (VLOOKUP, IFERROR, `TRUE`, INDEX/MATCH, HLOOKUP) beserta prasyarat versi;
  - jebakan argumen keempat yang dikosongkan (harga salah tanpa error pada kode yang tidak urut), kartu perbaiki;
  - nomor kolom yang tidak ikut bergeser saat kolom disisipkan;
  - INDEX/MATCH untuk mencari ke kiri, IFERROR yang menyembunyikan `#REF!`, tabel diskon berjenjang, tiga VLOOKUP menjadi satu XLOOKUP, dan lab lama vs baru.
- Proyek 4 soal: setiap soal memberi rumus lama yang harus ditulis ulang dengan XLOOKUP (harga barang, kode dari nama, kode yang belum ada, diskon belanja). Dibuat oleh `scripts/buat_soal_vlookup_xlookup.py`.
- Mesin rumus: `VLOOKUP` (cocok persis dan perkiraan; perkiraan memakai pencarian biner yang menganggap data urut, sehingga hasil salah pada data tidak urut ikut terperagakan) dan `IFERROR` (error di argumen pertama ditangkap, kecuali salah tulis rumus; nilai error di dalam array diganti per sel). Total 83 tes.

### Diubah
- Tes web memakai "Rumus CSE → dynamic array" sebagai contoh pelajaran yang belum tersedia.
- Dokumen: `docs/specs/format-kartu.md`, `docs/roadmap.md`, `README.md`.

## 2026-12-07 — Pelajaran TEXTJOIN & CONCAT

### Ditambah
- Pelajaran **TEXTJOIN & CONCAT** (16 kartu), pelajaran 4 modul Fondasi 365 (modul ini kini lengkap):
  - operator `&` per baris dan spasi tersembunyi untuk karyawan yang hanya punya satu nama (`LEN`, `TRIM`);
  - TEXTJOIN dengan pemisah dan `ignore_empty`, daftar dalam satu sel dengan TEXTJOIN + FILTER;
  - kartu perbaiki "koma dobel", kota unik dalam satu sel;
  - kapan memakai `&`, CONCAT, atau TEXTJOIN, kalimat ringkasan, dan lab.
- Proyek 4 soal: nama lengkap tanpa spasi berlebih, karyawan Bandung dalam satu sel, kota unik urut dalam satu sel, dan kalimat ringkasan divisi. Dibuat oleh `scripts/buat_soal_textjoin.py`.
- Mesin rumus: `TEXTJOIN` (pemisah boleh array), `CONCAT`, `TRIM`, `UPPER`, `LOWER`, `PROPER`, `LEFT`, `RIGHT`, `LEN`. Total 81 tes.

### Diubah
- Tes web memakai "VLOOKUP → XLOOKUP" sebagai contoh pelajaran yang belum tersedia.
- Dokumen: `docs/specs/format-kartu.md`, `docs/roadmap.md`, `README.md`.

## 2026-12-07 — Pelajaran IFS & SWITCH

### Ditambah
- Pelajaran **IFS & SWITCH** (15 kartu), pelajaran 3 modul Fondasi 365: dari IF bersarang ke IFS, cara kerja IFS langkah demi langkah (berhenti di syarat pertama yang TRUE, `#N/A` tanpa "selain itu"), urutan syarat, kartu perbaiki "lupa TRUE", SWITCH untuk kode cabang dengan hasil bawaan, memilih IFS atau SWITCH, syarat gabungan per baris dengan `*`/`+` (dan kenapa `AND` tidak bekerja per baris), serta lab.
- Proyek 4 soal: predikat kinerja, nama cabang dari kode, rekomendasi promosi dengan dua syarat, dan tunjangan masa kerja. Dibuat oleh `scripts/buat_soal_ifs_switch.py`.
- Mesin rumus: `IF`, `IFS`, `SWITCH`, dihitung per sel pada rentang (hasil tumpah); posisi tanpa syarat yang cocok berisi `#N/A`, dan untuk satu nilai menjadi error `#N/A` dengan saran.
- Lembar mini: nilai `#N/A` di dalam hasil spill tampil merah.
- Tes: penilai menerima `_xlfn.IFS`/`_xlfn.SWITCH` dan membedakan IF dari IFS. Total 79 tes.

### Diubah
- Penjelasan `#N/A` di penilai kini juga menyebut IFS dan SWITCH.
- Tes web memakai "TEXTJOIN & CONCAT" sebagai contoh pelajaran yang belum tersedia.
- Dokumen: `docs/specs/format-kartu.md`, `docs/roadmap.md`, `README.md`.

## 2026-12-07 — Pelajaran Table & structured references

### Ditambah
- Pelajaran **Table & structured references** (14 kartu), pelajaran 1 modul Fondasi 365: apa itu Excel Table, `SUM(Penjualan[Qty])`, peragaan Table yang memanjang sendiri (baris F-011/F-012 ditambahkan, `D2:D11` tertinggal), perkalian dua kolom, `FILTER` seluruh Table, kartu perbaiki nama kolom salah (`#REF!`), `SORT(UNIQUE(Penjualan[Kota]))` yang ikut kota baru, dan lab (`#Headers`, `[[Kota]:[Produk]]`, `ROWS`).
- Proyek 4 soal: total qty, nilai tiap transaksi, transaksi Jakarta, daftar kota A–Z. Lembar Data berisi Excel Table sungguhan "Penjualan". Dibuat oleh `scripts/buat_soal_table.py`.
- Mesin rumus: rujukan berstruktur (`Tabel`, `Tabel[Kolom]`, `#Headers`, `#Data`, `#All`, `#This Row`, `[@Kolom]`, rentang kolom), `#REF!` untuk kolom tak dikenal dan `#NAME?` untuk tabel tak dikenal; `pasangTabel()` dan `gridPelajaran()`.
- Kartu: `tabel` di tingkat pelajaran, `tambah_baris` di langkah. Lembar mini menampilkan Table dengan judul berwarna, baris berpita, dan sorotan baris baru.
- `wajib_fungsi: ["[]"]` mewajibkan rujukan berstruktur, di kartu maupun di proyek.
- `scripts/soal_umum.py`: `tabel=` membuat Excel Table (openpyxl) di lembar Data.
- Tes: wajib `[]` di penilai, file dengan Table sungguhan, rumus acuan proyek Table. Total 74 tes.

### Diubah
- Tes web memakai "IFS & SWITCH" sebagai contoh pelajaran yang belum tersedia.
- Dokumen: `docs/specs/format-kartu.md`, `docs/roadmap.md`, `README.md`.

## 2026-12-07 — Pelajaran XLOOKUP

### Ditambah
- Pelajaran **XLOOKUP** (14 kartu) di modul Fondasi 365: cara kerja langkah demi langkah, cari ke kiri, beberapa kolom sekaligus, `if_not_found` (dengan peragaan `#N/A`), kartu perbaiki rentang yang tidak setinggi, tabel bonus dengan `match_mode` -1, pencarian banyak nilai yang tumpah, dan lab (wildcard, cari dari bawah, XLOOKUP dua arah).
- Proyek 4 soal: data satu karyawan (3 kolom), cari NIK dari nama, bonus semua karyawan dari tabel berjenjang, dan NIK yang belum terdaftar. Lembar Data berisi dua tabel (karyawan A:D, tabel bonus F:G). Dibuat oleh `scripts/buat_soal_xlookup.py`.
- Mesin rumus: `XLOOKUP` dengan `if_not_found`, `match_mode` 0/-1/1/2 (wildcard `*`, `?`, `~`), `search_mode` 1/-1, `return_array` beberapa kolom, dan `lookup_value` berupa array; penjelasan `#N/A`.
- Penilai: penjelasan untuk `#N/A`.
- Validator kartu: `harap_error` di langkah untuk error yang sengaja diperagakan.

### Diubah
- Tes web memakai "Table & structured references" sebagai contoh pelajaran yang belum tersedia. Total 66 tes.
- Dokumen: `docs/specs/format-kartu.md`, `docs/roadmap.md`, `README.md`.

## 2026-12-05 — Pelajaran Spill & operator #

### Ditambah
- Pelajaran **Spill & operator #** (14 kartu), pelajaran pertama modul Dynamic arrays: rentang dihitung langsung (`=C2:C11*(1+11%)`, `=C2:C11*D2:D11`), aturan sel jangkar, area spill yang ikut berubah ukuran, lab `#SPILL!`, operator `#` (`ROWS(F2#)`, `COUNTIF(B2:B11;F2#)`, `SUM(CHOOSECOLS(F2#;4))`), kartu perbaiki "lupa #", dan `#REF!` pada `#` yang salah sasaran.
- Proyek 4 soal: harga + PPN, nilai stok, jumlah produk per kategori (`A5` daftar, `C5` merujuk `A5#`), dan jumlah produk berstok menipis (`F5` = `ROWS(A5#)`). Dibuat oleh `scripts/buat_soal_spill.py`.
- Mesin rumus: rujukan spill `F2#` (dengan `#REF!` bila sel bukan jangkar spill), persen (`11%`), `pasangSpill()` dan `wajibKurang()`.
- Kartu boleh punya **rumus dasar** (`dasar`), yaitu spill di sel setelah data yang dirujuk dengan `#`. Di kartu `langkah`, tiap langkah boleh menimpanya. Lembar mini menggeser sel rumus pengguna ke kanan, penilaian browser dan validator memakai grid yang sama.
- `wajib_fungsi: ["#"]` mewajibkan operator spill, di kartu maupun di proyek. Penilai menerima `A5#` dan bentuk file Excel `_xlfn.ANCHORARRAY(A5)`.
- Soal proyek boleh punya `sel` (sel yang dinilai) dan `sel_bantu` (sel kuning tambahan) di `scripts/soal_umum.py` dan `kunci.yaml`.
- Tes: operator `#` di penilai, sel yang dinilai di luar A5, rumus acuan proyek dengan rumus dasar. Total 64 tes.

### Diubah
- `docs/specs/format-kartu.md`: bagian rumus dasar dan operator `#`.
- Tes web memakai XLOOKUP sebagai contoh pelajaran yang belum tersedia.

## 2026-12-05 — Pelajaran SEQUENCE

### Ditambah
- Pelajaran **SEQUENCE** (13 kartu): argumen satu per satu dalam kartu langkah, nomor urut `SEQUENCE(ROWS(...))`, hitung mundur dengan step negatif, nomor urut untuk hasil FILTER, papan peringkat `HSTACK(SEQUENCE(...); SORT(...))`, kartu perbaiki rentang yang ikut judul kolom, rencana tabungan 12 bulan, dan lab (tabel perkalian, bilangan genap).
- Proyek 4 soal: nomor urut peserta, nomor kursi ganjil mulai 101, papan peringkat bernomor, rencana tabungan. Dibuat oleh `scripts/buat_soal_sequence.py`.
- Mesin rumus: `SEQUENCE` (dibatasi 10.000 sel di latihan).
- Validator kartu menolak rumus yang hasilnya tidak muat di lembar mini.
- Penanda versi pada URL file statis (`aset()` di `app/main.py`, `?v=<waktu ubah>`), supaya browser pengguna tidak memakai JS/CSS lama setelah pembaruan.

### Diubah
- Area hasil lembar mini kini minimal 5 kolom dan 13 baris (sebelumnya selebar data), sehingga hasil yang lebih lebar dari data (mis. peringkat + 3 kolom) tidak lagi `#SPILL!`.
- `scripts/soal_umum.py`: lebar kolom lembar soal mengikuti judul kolom soal, dan format angka mencakup hasil yang lebih panjang dari data. File `soal.xlsx` lain dibuat ulang (isi soal dan kunci tidak berubah).

### Diperbaiki
- Kartu ketik: tombol **Jalankan** kini hanya menjalankan rumus. Sebelumnya tombol ini ikut memeriksa, dan di kartu yang sudah selesai malah pindah ke kartu berikutnya.
- Kartu ketik yang sudah selesai: setelah halaman dimuat ulang, rumus yang diubah tetap diperiksa, tidak langsung lanjut.

## 2026-12-05 — Pelajaran UNIQUE

### Ditambah
- Pelajaran **UNIQUE** (14 kartu): cara kerja langkah demi langkah (kemunculan pertama disorot), unik per baris pada array banyak kolom, "tanpa dobel" vs `exactly_once`, kartu perbaiki posisi argumen (`;TRUE` vs `;;TRUE`), `COUNTA(UNIQUE(...))`, dan rekap `HSTACK(UNIQUE(...); COUNTIF(...))`.
- Proyek 4 soal: daftar kota, produk A ke Z, pelanggan sekali beli, rekap transaksi per kota. Dibuat oleh `scripts/buat_soal_unique.py`.
- Mesin rumus: `COUNTIF` (kriteria boleh array, mendukung `">5"`, `"<>X"`), `HSTACK`, `VSTACK`; `UNIQUE` kini mendukung `by_col` dan `exactly_once`.

### Diubah
- Mesin rumus menerima argumen kosong (mis. `UNIQUE(A2:A13;;TRUE)`); argumen pertama yang kosong memberi pesan jelas.
- `content/kurikulum.yaml`: komentar kini merujuk `kartu.yaml`; UNIQUE didaftarkan.
- Tes: rumus acuan proyek UNIQUE di `tests/test_kartu.py`; tes web memakai SEQUENCE sebagai contoh pelajaran yang belum tersedia. Total 55 tes.
- Dokumen: `docs/specs/format-kartu.md` (daftar fungsi mesin), `docs/roadmap.md`, `README.md`.

## 2026-12-05 — Format kartu interaktif + pelajaran SORT & SORTBY

### Ditambah
- Format pelajaran kartu (`kartu.yaml`, ADR 0005) dengan lima jenis kartu: `teks`, `langkah`, `pilihan`, `ketik`, `susun`. Satu kartu per layar, bilah progres, tombol Periksa/Lanjut, petunjuk bertahap, "Lihat jawaban" setelah dua kali salah, dan layar selesai yang mengarah ke proyek Excel asli.
- Animasi: transisi kartu, goyang saat salah, denyut saat benar, sel hasil spill muncul bertahap, dan kartu `langkah` yang memutar rumus langkah demi langkah (sorot rentang, lencana TRUE/FALSE per baris, baris terpilih menyala, hasil tumpah). Tersedia mode putar otomatis. Semua animasi mematuhi `prefers-reduced-motion`.
- `app/static/mesin-rumus.js`: mesin rumus browser (FILTER, SORT, SORTBY, TAKE, DROP, CHOOSECOLS, UNIQUE, SUM, COUNTA, COUNT, ROWS, COLUMNS, operator perbandingan/aritmetika, pemisah `;` dan `,`). Dipakai juga oleh tes lewat Node.
- `app/static/kartu.js`: pemutar kartu. Posisi tersimpan di `localStorage`; bila login, progres dikirim ke `POST /api/progres-kartu` (CSRF lewat header `X-CSRF`, tidak pernah mundur, peristiwa `kartu_selesai`).
- Tabel `kartu_progres`; halaman Progres menampilkan "x/y kartu" dan status proyek.
- Pelajaran **SORT & SORTBY** (13 kartu) dengan proyek 4 soal: SORT menurun, SORTBY dua kunci, SORTBY menurut hasil hitungan, TAKE tiga teratas.
- `scripts/soal_umum.py` (fungsi bersama pembuat soal) dan `scripts/buat_soal_sort.py`.
- `tests/test_kartu.py` + `tests/cek_kartu.cjs`: validasi setiap kartu dengan mesin rumus asli, cek data kartu sama dengan file soal, dan cek hasil mesin sama dengan kunci proyek yang dihitung Python. Total 53 tes.

### Diubah
- Pelajaran FILTER dikonversi dari `pelajaran.md` ke `kartu.yaml` (13 kartu, dua kartu `langkah` beranimasi). `pelajaran.md` dihapus.
- `app/static/lembar-mini.js` ditulis ulang di atas mesin rumus, dengan dukungan sorot, uji, dan pilih baris untuk animasi langkah.
- `scripts/buat_soal_filter.py` memakai `soal_umum.py`; isi soal dan kunci tidak berubah.
- Pelajaran dianggap tersedia bila foldernya berisi `kartu.yaml`, `soal.xlsx`, dan `kunci.yaml`.
- Dokumen: `docs/specs/web-mvp.md`, `docs/roadmap.md`, `docs/README.md`, `README.md`, `CLAUDE.md`.

## 2026-12-05 — Web MVP

### Ditambah
- `app/`: aplikasi FastAPI + Jinja2 + SQLite (ADR 0004).
  - Halaman: beranda, kurikulum, pelajaran, progres, referensi, Pro, admin metrik, 404, `sitemap.xml`, `robots.txt`.
  - Pelajaran dari Markdown dengan lembar mini interaktif (`app/static/lembar-mini.js`, disalin dari prototipe).
  - Unduh soal dan unggah jawaban yang dinilai langsung oleh `grader`. Hasil per soal tampil di halaman; file unggahan tidak disimpan.
  - Login magic link: token bertanda tangan, berlaku 15 menit, sekali pakai. Di mode dev, tautan ditampilkan di halaman; di produksi dikirim lewat SMTP.
  - Cookie sesi httponly SameSite=Lax, CSRF double-submit di semua POST, `next` hanya boleh path lokal.
  - Progres per soal, riwayat unggahan, daftar tunggu Pro.
  - Analitik peristiwa: `daftar`, `latihan_dikirim`, `latihan_lulus`, `modul_selesai`, `klik_pro`, `daftar_tunggu`.
  - Footer menyatakan situs tidak berafiliasi dengan Microsoft.
- `content/kurikulum.yaml`, `content/modul-dynamic-arrays/02-filter/pelajaran.md`, `content/referensi/fungsi.yaml` (37 fungsi Excel 365 dengan sintaks, argumen, dan contoh).
- `tests/test_web.py`: 26 tes web (total 45 tes).
- `docs/specs/web-mvp.md`, ADR 0004, `.claude/launch.json`.

### Diubah
- `docs/specs/mvp.md`: stack web diganti dari Next.js + Postgres menjadi FastAPI + SQLite.
- `README.md`: cara menjalankan, struktur folder, variabel lingkungan. `CLAUDE.md`: perintah menjalankan dan alur menambah soal.
- `requirements.txt`: paket web ditambahkan. `.gitignore`: abaikan `data/`.

## 2026-12-05 — Penilai otomatis

### Ditambah
- `grader/`: penilai jawaban `.xlsx` berbasis `kunci.yaml`. Ia membaca teks rumus dan nilai tersimpan, mengenali area spill dari rumus dynamic array (atau memindainya bila atribut `ref` tidak ada), dan mencocokkan hasil dengan toleransi angka. Teks tidak peka huruf besar/kecil, urutan hanya dicek bila `urutan_penting`, dan fungsi wajib dicek di teks rumus.
- Kode umpan balik: `lulus`, `kosong`, `bukan_rumus`, `error` (dengan penjelasan #CALC!, #SPILL!, #NAME?, dll.), `belum_dihitung`, `ukuran_beda`, `urutan_salah`, `isi_beda`, `fungsi_wajib`, `lembar_hilang`.
- Pengamanan unggahan: maks. 5 MB, batas isi zip (anti zip bomb), tolak makro dan format non-`.xlsx`.
- CLI: `python -m grader <kunci.yaml> <jawaban.xlsx>` mencetak hasil JSON.
- `tests/test_penilai.py`: 19 tes dengan file jawaban tiruan yang meniru XML Excel 365.
- ADR 0003: penilai memakai Python + openpyxl.
- `requirements.txt`, `.gitignore`.

### Diubah
- `docs/specs/mvp.md`: teknologi penilai diputuskan (Python) dan pertanyaan terbuka ditutup.

## 2026-12-05 — Soal .xlsx pelajaran FILTER

### Ditambah
- `scripts/buat_soal_filter.py`: membuat file soal dan kunci dari satu sumber data.
- `content/modul-dynamic-arrays/02-filter/soal.xlsx`: lembar Petunjuk, Data (A1:D11), dan Soal1–Soal4. Setiap soal punya sel jawaban kuning di A5 dengan petunjuk di komentar sel. Soalnya sama dengan 4 tantangan di prototipe.
- `content/modul-dynamic-arrays/02-filter/kunci.yaml`: hasil yang diharapkan per soal, `urutan_penting`, `wajib_fungsi`, dan pesan.

### Diubah
- `docs/specs/mvp.md`: format `kunci.yaml` disesuaikan dengan contoh nyata. Nilai yang diharapkan kini disimpan di `kunci.yaml`, bukan di lembar tersembunyi file soal.

## 2026-12-05 — Prototipe pelajaran FILTER

### Ditambah
- `prototype/pelajaran-filter.html`: prototipe satu file tanpa dependensi untuk menguji pengalaman belajar.
  - Materi bertahap: kenapa FILTER, sintaks, contoh langsung, beberapa syarat, ringkasan.
  - Lembar mini interaktif dengan mesin rumus kecil (FILTER, SORT, SORTBY, UNIQUE, SUM, COUNT, COUNTA, ROWS, COLUMNS). Menampilkan area spill, `#CALC!`, `#SPILL!`, `#NAME?`, dan `#VALUE!` beserta penjelasan berbahasa Indonesia. Pemisah `,` dan `;` sama-sama diterima.
  - 4 tantangan dinilai otomatis di browser, dengan umpan balik spesifik (jumlah baris/kolom salah, urutan salah, error), petunjuk bertahap, dan "Lihat jawaban" setelah 2 kali gagal. Progres disimpan di `localStorage`.
  - Kartu alur "Latihan di Excel asli" (unduh dan unggah `.xlsx`) masih tiruan, sesuai ADR 0002.

## 2026-12-05 — Dokumen awal

### Ditambah
- `docs/rencana-produk.md`: masalah, visi, persona, perbandingan pesaing, kurikulum, model bisnis, metrik, risiko.
- `docs/specs/mvp.md`: spesifikasi MVP (12 pelajaran, penilai unggah `.xlsx`, referensi fungsi, akun & progres).
- `docs/roadmap.md`: tiga tahap dan tabel status fitur.
- ADR 0001 (fokus Excel 365, bahasa Indonesia, berbasis latihan) dan ADR 0002 (penilaian MVP lewat unggah `.xlsx`).
- `README.md`, `CLAUDE.md`, `docs/README.md`, `docs/adr/README.md`, `docs/adr/templat.md`.
