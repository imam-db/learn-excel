# Spesifikasi: pelajaran LET & LAMBDA

> Status: selesai — 2026-12-09. Induk: [format-kartu.md](format-kartu.md), [i18n.md](i18n.md).

## Tujuan

Kurikulum mengajarkan cara Excel 365, tetapi LET dan LAMBDA belum punya pelajaran; keduanya baru muncul di referensi fungsi. Pelajaran ini mengajarkan:

- **LET**: memberi nama pada hasil antara supaya rumus tidak mengulang bagian yang sama;
- **LAMBDA**: membuat fungsi sendiri, mencobanya langsung di sel, lalu menyimpannya di Name Manager;
- **MAP + LAMBDA**: menjalankan rumus per nilai, sehingga fungsi yang hanya menerima satu nilai (mis. `AND`) bisa dipakai per baris.

Prasyarat versi ditulis di kartu: LET ada di Excel 365, Excel 2021 ke atas, dan Excel for the web; LAMBDA dan MAP ada di Excel 365, Excel 2024, dan Excel for the web.

## Penempatan

Modul baru **Advanced formulas / Rumus lanjutan** (modul 4, setelah Migrating to 365) supaya label modul yang sudah terbit tidak berubah. Modul ini bisa diisi pelajaran lanjutan berikutnya (BYROW/REDUCE, pustaka LAMBDA bernama).

| | Nilai |
| --- | --- |
| ID modul | `rumus-lanjutan` (tetap) |
| Slug modul | `advanced-formulas` |
| Folder | `content/modul-rumus-lanjutan/01-let-lambda/<en|id>/` |
| Slug/ID pelajaran | `let-lambda` (ID progres: `rumus-lanjutan/let-lambda`) |
| Skrip | `scripts/buat_soal_let_lambda.py` |

## Data

Pesanan grosir, 10 baris, 4 kolom: Order, Customer, Qty, Price (Indonesia: Pesanan, Pelanggan, Qty, Harga). Versi Inggris memakai USD, versi Indonesia memakai rupiah dengan harga ×1.000, jadi hasil kedua bahasa sebanding dan tidak ada angka desimal di rupiah. Rumus di kartu dan proyek tidak memakai angka desimal (pakai `90%`, `10%`) supaya pemisah desimal koma/titik tidak membingungkan.

Aturan bisnis: diskon 10% bila nilai kotor (Qty × Price) minimal 500 (Indonesia: 500.000).

## Proyek (4 soal, urutan tetap setelah terbit, ADR 0012)

| Soal | Tugas | Rumus acuan (en) | `wajib_fungsi` |
| --- | --- | --- | --- |
| 1 | Nilai bersih tiap pesanan | `=LET(gross,C2:C11*D2:D11,IF(gross>=500,gross*90%,gross))` | LET |
| 2 | Pesanan dengan nilai bersih minimal 480: nomor pesanan dan nilai bersih | `=LET(gross,C2:C11*D2:D11,net,IF(gross>=500,gross*90%,gross),FILTER(HSTACK(A2:A11,net),net>=480))` | LET, FILTER |
| 3 | Label ukuran pesanan dengan fungsi buatan sendiri: Qty ≥ 40 Bulk, ≥ 20 Large, selain itu Standard | `=LAMBDA(qty,IFS(qty>=40,"Bulk",qty>=20,"Large",TRUE,"Standard"))(C2:C11)` | LAMBDA |
| 4 | Prioritas bila Qty ≥ 20 **dan** Price ≥ 20 | `=MAP(C2:C11,D2:D11,LAMBDA(q,p,IF(AND(q>=20,p>=20),"Priority","Normal")))` | MAP, LAMBDA |

Soal 3 juga lulus bila pengguna menyimpan LAMBDA di Name Manager lalu memanggilnya (mis. `=OrderSize(C2:C11)`): penilai menganggap `LAMBDA` terpakai bila rumus memanggil nama yang didefinisikan sebagai LAMBDA di workbook.

## Kartu

Sekitar 15 kartu, struktur sama di kedua bahasa:

1. teks: kasus pesanan grosir dan rumus diskon yang mengulang `C2:C11*D2:D11` tiga kali;
2. pilihan: menebak nilai bersih satu pesanan;
3. teks: sintaks LET dan prasyarat versi;
4. langkah: LET dibaca bertahap (nama → nilai → perhitungan);
5. ketik: LET untuk nilai bersih (`wajib_fungsi: [LET]`);
6. ketik perbaiki: nama di LET salah eja sehingga `#NAME?`;
7. susun: LET dengan FILTER;
8. teks: LAMBDA, parameter, dan cara memanggilnya langsung `LAMBDA(...)(argumen)`;
9. langkah: LAMBDA dipanggil dengan satu nilai lalu dengan seluruh kolom;
10. ketik: LAMBDA label ukuran pesanan (`wajib_fungsi: [LAMBDA]`);
11. teks: menyimpan LAMBDA di Name Manager (tanpa lembar; di latihan browser LAMBDA dipanggil langsung);
12. pilihan: kenapa `AND` pada rentang tidak bekerja per baris;
13. ketik: MAP + LAMBDA + AND (`wajib_fungsi: [MAP, LAMBDA]`);
14. teks lab bebas dengan contoh;
15. teks ringkasan.

## Mesin rumus (`app/static/mesin-rumus.js`)

- **Lingkup nama**: evaluator membawa peta nama → nilai. Nama dicari di lingkup lebih dulu, baru `TRUE`/`FALSE` dan nama Table. Nama tidak membedakan huruf besar/kecil. Nama yang mirip alamat sel (mis. `tax1`) terbaca sebagai rujukan sel, seperti di Excel; kartu tidak memakainya.
- **LET(nama1, nilai1, …, perhitungan)**: diurai khusus (argumen nama tidak dihitung). Nilai boleh memakai nama sebelumnya. Minimal satu pasangan; nama harus berupa nama, bukan rumus.
- **LAMBDA(param…, badan)**: badan tidak dihitung saat diurai; hasilnya nilai fungsi yang menyimpan posisi token badan dan lingkup saat dibuat (closure). `LAMBDA(...)(argumen)` langsung memanggilnya. Nama dari LET yang berisi LAMBDA bisa dipanggil `nama(argumen)`. Jumlah argumen harus sama dengan jumlah parameter. LAMBDA yang tidak dipanggil sebagai hasil akhir menghasilkan `#CALC!`, seperti Excel.
- **MAP(array1, …, lambda)**: semua array disamakan ukurannya; LAMBDA dipanggil per posisi dengan nilai tunggal, hasilnya harus satu nilai.
- **AND, OR**: menggabungkan semua nilai menjadi satu TRUE/FALSE (sel kosong dan teks di rentang diabaikan), sama seperti Excel. Justru ini yang diperagakan: pada rentang hasilnya satu nilai, di dalam MAP per baris.
- Daftar "belum didukung" diperbarui: LET dan LAMBDA keluar, BYROW, BYCOL, REDUCE, SCAN, MAKEARRAY masuk.
- Pesan baru ditulis dalam bahasa Inggris lewat `tr()`, lalu katalog `locales/` diperbarui dan diterjemahkan.

## Penilai (`grader/penilai.py`)

- Excel menyimpan LET/LAMBDA/MAP sebagai `_xlfn.LET(_xlpm.gross, …)`; awalan sudah dibuang `_bersihkan`, jadi pengecekan `wajib_fungsi` bekerja apa adanya.
- Tambahan: `LAMBDA` dianggap terpakai bila rumus memanggil nama terdefinisi workbook yang isinya LAMBDA.

## Tes

- `tests/test_kartu.py`: rumus acuan proyek kedua bahasa di `RUMUS_PROYEK`, divalidasi mesin terhadap `kunci.yaml`; validasi kartu lewat Node.
- Tes mesin (lewat `cek_kartu.cjs`/kasus mesin): LET bertingkat, LAMBDA langsung, LAMBDA dari LET, closure, MAP dua array, AND/OR pada rentang, LAMBDA tak dipanggil → `#CALC!`, jumlah argumen salah.
- `tests/test_penilai.py`: soal LAMBDA lulus lewat nama terdefinisi; gagal bila nama itu bukan LAMBDA.
- `tests/test_i18n.py`: tidak ada teks tanpa terjemahan.

## Kriteria selesai

- [x] Pelajaran tampil di `/en/` dan `/id/` dalam modul baru, kartu bisa dikerjakan sampai selesai.
- [x] Rumus acuan keempat soal dihitung mesin sama dengan kunci di kedua bahasa.
- [x] Penilai menerima LAMBDA langsung maupun lewat Name Manager.
- [x] Semua tes lulus; dicek di browser.
- [ ] Belum diuji dengan file Excel 365 sungguhan; dicatat di roadmap sampai pemilik mengujinya.
