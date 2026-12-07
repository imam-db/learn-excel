# Spesifikasi: produksi di Cloudflare (Containers + D1 + R2 + Email Service)

> Status: **Draf, menunggu persetujuan pemilik.** Keputusan: [ADR 0009](../adr/0009-produksi-di-cloudflare-containers-d1.md), menggantikan [ADR 0006](../adr/0006-hosting-satu-kontainer-dengan-disk.md).
> Fakta platform di bawah dicek dari dokumentasi Cloudflare pada 2026-12-07. Harga dan batas bisa berubah; cek ulang sebelum deploy.

## Tujuan

Menjalankan aplikasi FastAPI yang sudah ada di Cloudflare tanpa server yang harus dirawat sendiri. Data tidak boleh hilang saat kontainer tidur, restart, atau di-deploy ulang.

## Masalah yang diselesaikan

Disk Cloudflare Containers tidak permanen: setiap kali instance bangun lagi, disk kembali seperti isi image. SQLite di `/data` (rancangan ADR 0006) akan hilang. Karena itu:

| Data | Sekarang | Di Cloudflare |
| --- | --- | --- |
| Tabel (pengguna, progres, percobaan, peristiwa, laporan, ...) | SQLite di disk | **D1**, diakses kontainer lewat Worker |
| File lampiran laporan (≤ 5 MB) | kolom BLOB `laporan.file` | **R2**; batas baris D1 2 MB tidak cukup |
| Email link masuk | SMTP pihak ketiga | **Cloudflare Email Service** lewat SMTP `smtp.mx.cloudflare.net:465` |
| HTTPS, domain | Caddy | Cloudflare (Caddy tidak dipakai) |
| Cadangan DB | `scripts/cadangkan_db.py` | D1 Time Travel (30 hari di paket berbayar) + ekspor berkala |

## Arsitektur

```
Pengunjung ──HTTPS──► Worker "belajar-excel" (TypeScript, kecil)
                        │  meneruskan semua permintaan ke satu instance kontainer
                        ▼
                      Container (Durable Object "Aplikasi", nama tetap "utama")
                        image = Dockerfile yang sudah ada (FastAPI + uvicorn)
                        │  http://d1.internal/...   http://r2.internal/...
                        ▼            (outbound intercept, tidak keluar ke internet)
                      WorkerEntrypoint "Gudang"  ──binding──►  D1 "belajar-excel"
                                                  ──binding──►  R2 "belajar-excel-lampiran"
                        │  smtp.mx.cloudflare.net:465 (internet keluar, hanya untuk email)
```

- **Satu instance saja**, dipanggil dengan nama tetap. Pembatas laju di memori (`app/batas.py`) tetap benar karena semua permintaan sampai ke proses yang sama; hitungannya hilang saat instance tidur, dan itu dapat diterima.
- **Ukuran instance:** mulai dari `basic` (1/4 vCPU, 1 GiB, disk 4 GB) karena openpyxl memuat seluruh workbook ke memori. Ukur pemakaian memori saat menilai file 5 MB; turun ke `lite` (256 MiB) hanya bila hasil ukur aman.
- **Tidur:** instance tidur setelah 30 menit tanpa permintaan. Cold start 1–3 detik.
- **Rahasia** (`APP_SECRET`, token SMTP) disimpan sebagai secret Worker dan diteruskan ke kontainer sebagai variabel lingkungan. Kode Python tidak pernah memegang token API Cloudflare; akses D1/R2 cukup lewat host internal.

## Perubahan di aplikasi Python

### Lapisan database (`app/db.py`)

- `db()` tetap jadi satu-satunya pintu. Penggerak dipilih dengan `DB_DRIVER`:
  - `sqlite` (bawaan; dev lokal dan tes): seperti sekarang.
  - `d1`: kelas koneksi kecil yang meniru bagian `sqlite3` yang dipakai (`execute`, `fetchone`, `fetchall`, `lastrowid`, `rowcount`, baris yang bisa diakses lewat nama kolom dan indeks). Setiap `execute` mengirim `POST http://d1.internal/query` dengan JSON `{"sql": ..., "params": [...]}`.
- **Setiap pernyataan langsung tersimpan (autocommit).** D1 tidak punya transaksi interaktif. Kode tidak boleh bergantung pada rollback banyak pernyataan:
  - pemakaian token masuk diubah menjadi `insert ... on conflict do nothing` lalu memeriksa `rowcount` (atomik, tidak bisa dipakai dua kali);
  - pembuatan pengguna memakai `insert ... on conflict(email) do nothing` lalu `select`.
- `pragma journal_mode`, `busy_timeout`, dan `foreign_keys` hanya untuk SQLite (D1 menegakkan foreign key secara bawaan).
- Skema dijalankan sebagai migrasi D1 (`migrations/0001_awal.sql`), bukan `executescript` saat start. Isinya sama dengan `SKEMA`, ditambah perubahan kolom lampiran di bawah.

### Lampiran laporan (`app/lampiran.py`, baru)

- Kolom `laporan.file blob` diganti `laporan.file_kunci text`, berisi kunci objek `laporan/<id>.xlsx`.
- Penggerak mengikuti `DB_DRIVER`: lokal menyimpan di `data/lampiran/`; `d1` memakai `PUT/GET/DELETE http://r2.internal/<kunci>`.
- Pembersihan 90 hari (ADR 0007) menghapus objeknya, lalu mengosongkan `file_kunci`. Keputusan ADR 0007 tidak berubah, hanya tempat simpannya.

### Lain-lain

- `/healthz` memeriksa D1 (`select 1`) lewat penggerak yang aktif.
- `APP_DB` dan `scripts/cadangkan_db.py` tetap untuk dev lokal dan VPS; dokumen deploy menyebut keduanya tidak dipakai di Cloudflare.
- `ip_klien()` membaca header `CF-Connecting-IP` yang diteruskan Worker.

## Kontrak Worker "Gudang"

| Permintaan dari kontainer | Jawaban |
| --- | --- |
| `POST d1.internal/query` `{sql, params}` | `{"columns": [...], "rows": [[...]], "meta": {"last_row_id", "changes"}}`, dari `stmt.raw({columnNames: true})` |
| `PUT r2.internal/<kunci>` (badan = byte file) | `204` |
| `GET r2.internal/<kunci>` | byte file, atau `404` |
| `DELETE r2.internal/<kunci>` | `204` |

- Galat SQL dijawab `400 {"error": ...}`, lalu dimunculkan sebagai `sqlite3.DatabaseError` di Python supaya penanganan galat yang ada tetap jalan.
- Kunci R2 harus diawali `laporan/`; selain itu ditolak.
- Host lain dari kontainer tidak dicegat. Internet keluar hanya perlu untuk SMTP.

## Berkas baru

- `cloudflare/` berisi Worker TypeScript (`src/index.ts`: kelas Container, entrypoint `Gudang`, handler fetch), `package.json`, dan konfigurasi deploy.
  - CLI: `cf` bila sudah mendukung Containers; bila belum, Wrangler. Dicek saat implementasi dan dicatat di sini.
- `migrations/0001_awal.sql`.
- `app/d1.py` (penggerak D1) dan `app/lampiran.py`.

## Biaya perkiraan (harga 2026-12-07)

- Workers Paid: **US$5/bulan**, sudah termasuk 25 GiB-jam memori, 375 vCPU-menit, dan 200 GB-jam disk per bulan untuk Containers.
- Instance `basic` yang menyala terus 730 jam memakai sekitar 730 GiB-jam memori dan 2.920 GB-jam disk, sehingga ada tambahan kira-kira US$6–7/bulan. Bila tidur saat sepi, tambahannya jauh lebih kecil.
- D1 dan R2 untuk skala MVP (≤ ribuan pengguna) masih dalam kuota paket berbayar.
- Email Service: harga belum dicek; sedang beta, dan kuota harian akun baru kecil.

## Risiko dan hal yang belum pasti

- **Lokasi:** dokumentasi tidak menjamin kontainer berjalan di Asia. D1 bisa diberi petunjuk lokasi `apac`. Setiap kueri melewati Worker, jadi latensi per halaman bertambah beberapa milidetik per kueri. Halaman dengan banyak kueri (progres, metrik) perlu diukur.
- **Email Service masih beta,** dan domain wajib memakai DNS Cloudflare. Bila kuota awal terlalu kecil, SMTP pihak lain tetap bisa dipakai tanpa ubah kode.
- **Tidak ada jaminan durasi hidup instance.** Semua data sudah di D1/R2, jadi aman; yang hilang hanya hitungan batas laju.

## Tes

- Semua tes yang ada tetap berjalan dengan `DB_DRIVER=sqlite`.
- Tes baru menjalankan server HTTP palsu yang meniru kontrak "Gudang" di atas SQLite sementara. Seluruh tes web dijalankan ulang dengan `DB_DRIVER=d1` terhadap server palsu itu, termasuk lampiran laporan.
- Tes token masuk dipakai dua kali tetap ditolak di kedua penggerak.
- Worker: tes kecil untuk kontrak `/query` dan penolakan kunci R2 di luar `laporan/`.
- Uji asap `scripts/uji_asap.py` dijalankan ke domain produksi setelah deploy.

## Kriteria selesai

- [ ] Tes Python lulus dengan kedua penggerak.
- [ ] Worker dan kontainer berjalan di lingkungan pratinjau dengan D1, R2, dan Email Service sungguhan.
- [ ] Data tetap ada setelah instance dihentikan paksa lalu dibangunkan.
- [ ] Uji asap lulus di domain produksi.
- [ ] `deploy.md`, roadmap, CHANGELOG, dan README diperbarui.

## Yang dikerjakan pemilik (bukan Claude)

- Membuat akun Cloudflare, berlangganan Workers Paid, dan menambahkan domain ke DNS Cloudflare.
- Login CLI (`cf`/Wrangler) di laptop sendiri.
- Menyetujui pembuatan D1, R2, dan onboarding Email Sending, serta setiap deploy.
- Mengisi secret (`APP_SECRET`, token SMTP) sendiri.

## Di luar cakupan

- Lebih dari satu instance kontainer, dan pembatas laju yang disimpan di luar memori.
- Memindahkan penilaian ke Python Worker tanpa kontainer.
