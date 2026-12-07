# Spesifikasi: MVP Platform Belajar Excel 365

> Status: draf — 2026-12-05. Terkait: [rencana-produk.md](../rencana-produk.md), [ADR 0001](../adr/0001-fokus-excel-365-bahasa-indonesia.md), [ADR 0002](../adr/0002-penilaian-mvp-lewat-unggah-xlsx.md).

## Tujuan

Memvalidasi bahwa pekerja Indonesia mau belajar fitur Excel 365 lewat **latihan yang dinilai otomatis**, dengan biaya pembangunan sekecil mungkin.

**Hipotesis yang diuji:**
1. Orang menyelesaikan latihan (bukan hanya membaca).
2. Halaman referensi fungsi 365 berbahasa Indonesia mendatangkan trafik organik.
3. Sebagian pengguna mau membayar untuk modul lanjutan.

## Ruang lingkup

### Masuk MVP
- **12 pelajaran** dalam 3 modul:
  - *Fondasi 365* (4): Table & structured references, `XLOOKUP`, `IFS`/`SWITCH`, `TEXTJOIN`/`CONCAT`
  - *Dynamic arrays* (5): spill & `#`, `FILTER`, `SORT`/`SORTBY`, `UNIQUE`, `SEQUENCE`
  - *Migrasi ke 365* (3): VLOOKUP → XLOOKUP, rumus CSE → dynamic array, `SUMIFS` + `UNIQUE` vs PivotTable
- **Latihan per pelajaran:** unduh file soal `.xlsx` → kerjakan di Excel 365 / Excel for the web → unggah → dinilai otomatis.
- **Halaman referensi fungsi** (±30 fungsi 365) — publik, untuk SEO.
- **Akun & progres:** login (email magic link atau Google), daftar pelajaran selesai.
- **Halaman landing** + daftar tunggu paket Pro.

### Tidak masuk MVP
- Pembayaran, sertifikat, paket B2B.
- Office Add-in dan spreadsheet di browser (lihat ADR 0002).
- Power Query, Python in Excel, Copilot, Office Scripts.
- Gamifikasi (streak, poin), forum.

## Desain

### Struktur konten
Konten pelajaran disimpan sebagai file di repo (Markdown + metadata), bukan di database, supaya mudah ditinjau lewat git.

```
content/
  modul-fondasi/
    01-table/
      pelajaran.md        # penjelasan, contoh, gambar
      soal.xlsx           # file latihan yang diunduh pengguna
      kunci.yaml          # aturan penilaian
```

### Format aturan penilaian (`kunci.yaml`)

Contoh nyata: [content/modul-dynamic-arrays/02-filter/kunci.yaml](../../content/modul-dynamic-arrays/02-filter/kunci.yaml). File soal dan kunci dibuat oleh skrip (mis. `scripts/buat_soal_filter.py`), jadi data dan kunci selalu sinkron. **Nilai yang diharapkan disimpan di `kunci.yaml`, bukan di lembar tersembunyi file soal**, supaya pengguna tidak bisa membuka kuncinya.

```yaml
id: dynamic-arrays-02-filter
file_soal: soal.xlsx
soal:
  - lembar: Soal1
    sel: A5                  # sel rumus = sudut kiri atas area spill
    hasil_diharapkan:        # nilai seluruh area spill, baris demi baris
      - ["Kopi Arabika", "Jawa Barat", 7250000, "Jan"]
      - ["Gula Aren", "Jawa Barat", 4800000, "Jan"]
    urutan_penting: false    # true bila soal menuntut urutan (mis. SORT)
    # spasi_penting: true    # opsional: spasi di awal/akhir teks ikut dinilai (mis. soal TRIM)
    # sel_bantu: A5          # opsional: sel kuning lain yang dirujuk dengan A5# (tidak dinilai)
    toleransi: 0.01
    wajib_fungsi: [FILTER]   # dicek di teks rumus
    pesan:
      lulus: "Rapi sekali."
      petunjuk: "Array: Data!A2:D11. Syarat: kolom Wilayah sama dengan \"Jawa Barat\"."
```

Aturan:
- **Lulus ditentukan oleh hasil (nilai sel).** Pengecekan rumus hanya memberi petunjuk, kecuali soal memang tentang rumus tertentu (mis. "wajib dynamic array").
- Dynamic array dicek lewat metadata spill/rumus array di XML file, ditambah nilai tersimpan di area spill.
- Cara Excel 365 menyimpan rumus (dipastikan dengan file dari Excel desktop 365, build 20729): fungsi baru berawalan `_xlfn.`/`_xlfn._xlws.`, `A5#` menjadi `_xlfn.ANCHORARRAY(A5)`, seluruh Table menjadi `Penjualan[]`, dan hasil satu sel pun bisa tersimpan sebagai rumus array.
- Error baru (`#SPILL!`, `#CALC!`) tersimpan sebagai `#VALUE!` ditambah *rich value* (`xl/metadata.xml`, `xl/richData/`); penilai membaca `errorType`-nya (8 = `#SPILL!`, 13 = `#CALC!`) supaya pesannya tepat.
- Error di sebagian sel hasil (mis. `#N/A` dari IFS tanpa `TRUE`) dilaporkan sebagai `error_sebagian` dengan penjelasan error itu.

### Alur penilaian
1. Pengguna unggah `.xlsx` (maks. 5 MB; tolak `.xlsm`).
2. Server membaca file: nilai tersimpan (cached values) **dan** teks rumus. Excel 365 menyimpan hasil terakhir di file, jadi tidak perlu menghitung ulang.
3. Jalankan aturan `kunci.yaml` → hasil: lulus/belum + pesan per cek.
4. Simpan hasil ke progres pengguna. File unggahan **dihapus** setelah dinilai (tidak disimpan). Pengecualian: file yang pengguna lampirkan sendiri di formulir "Laporkan nilai salah" disimpan maksimal 90 hari setelah metadata pribadinya dihapus ([ADR 0007](../adr/0007-file-jawaban-disimpan-hanya-saat-dilaporkan.md)).

### Usulan teknologi (belum final, diputuskan di ADR terpisah saat mulai coding)
- Web: ~~Next.js~~ → **FastAPI + Jinja2 + SQLite** dalam satu layanan Python ([ADR 0004](../adr/0004-web-fastapi-jinja-sqlite.md)). Rincian: [web-mvp.md](web-mvp.md).
- Penilai: **Python + `openpyxl`** (diputuskan di [ADR 0003](../adr/0003-penilai-python-openpyxl.md)), sudah dibuat di `grader/`. Jalankan: `python -m grader <kunci.yaml> <jawaban.xlsx>`.
- Data: SQLite untuk MVP (pindah ke Postgres bila perlu, lewat ADR baru).
- Hosting: ~~platform serverless murah~~ → **satu kontainer Docker dengan disk persisten** (VPS kecil + Caddy), karena SQLite ([ADR 0006](../adr/0006-hosting-satu-kontainer-dengan-disk.md)). Rincian: [deploy.md](deploy.md). Unggahan tetap diproses langsung tanpa disimpan permanen.

## Tes

- **Penilai:** tiap soal punya minimal 3 file jawaban benar (cara berbeda) dan 3 file salah di `tests/fixtures/`; semuanya harus dinilai sesuai harapan.
- **File dari Excel desktop 365**: `scripts/rekam_excel365.py` mengisi rumus acuan semua pelajaran (dan beberapa jawaban salah) ke `soal.xlsx` lewat Excel asli, lalu menyimpan hasilnya di `tests/data/excel365/` (nama pengguna dan folder simpan dibersihkan). `tests/test_penilai_excel365.py` menilai file itu. Rekam ulang bila soal/kunci berubah.
- **File dari Excel for the web** belum diuji (struktur XML bisa berbeda). Diputuskan 2026-12-07: tidak diuji sebelum deploy. Gantinya, setiap unggahan mencatat aplikasi pembuat file (`Application` + `AppVersion` dari `docProps/app.xml`, lewat `aplikasi_pembuat()` di penilai), dan `/admin/metrik` menampilkan jumlah unggahan, jumlah lulus semua, dan rata-rata soal lulus per aplikasi. Bila aplikasi selain Excel desktop jauh lebih sering gagal, jalankan uji web yang sudah disiapkan:
  1. `python scripts/siapkan_uji_excel_web.py` menyiapkan salinan soal dan daftar rumus di `uji-excel-web/`;
  2. unggah ke OneDrive, isi rumus di Excel for the web, lalu unduh hasilnya ke `uji-excel-web/hasil/`;
  3. `python scripts/rekam_excel365.py --dari-web uji-excel-web/hasil` membersihkan metadata dan menyalinnya ke `tests/data/excel-web/`.

  Cukup mulai dari 3–4 file: FILTER, spill terhalang, Table, IFS.
- **Keamanan unggahan:** tolak file bukan xlsx, file terlalu besar, file zip bomb; tidak ada makro yang dijalankan.
- **Konten:** tiap pelajaran dibaca ulang oleh satu orang selain penulis.

## Kriteria selesai

- [x] 12 pelajaran + soal + kunci terbit, semuanya lolos tes penilai (termasuk file yang disimpan Excel desktop 365).
- [ ] Referensi ±30 fungsi terbit dan terindeks mesin pencari.
- [ ] Pengguna bisa daftar, mengerjakan, unggah, dan melihat progres.
- [ ] Analitik mencatat: daftar, latihan pertama dikirim, latihan lulus, modul selesai, klik daftar tunggu Pro.
- [ ] Uji coba dengan ≥ 20 pengguna nyata, metrik aktivasi & penyelesaian tercatat.

## Pertanyaan terbuka

- Nama produk dan domain.
- Gratis sepenuhnya selama MVP, atau langsung uji harga?
- ~~Penilai di Python atau JavaScript?~~ Python, lihat ADR 0003.
