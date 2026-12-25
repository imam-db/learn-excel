# Spesifikasi: produksi di Cloudflare (Containers + D1 + R2)

> Status: **Hidup di https://learnexcel.vvizh.com sejak 2026-12-08.** Akun email ditunda: [ADR 0010](../adr/0010-akun-email-ditunda-progres-anonim.md), jadi Email Service belum dipakai. Keputusan: [ADR 0009](../adr/0009-produksi-di-cloudflare-containers-d1.md), menggantikan [ADR 0006](../adr/0006-hosting-satu-kontainer-dengan-disk.md).
> Fakta platform di bawah dicek dari dokumentasi Cloudflare pada 2026-12-07. Harga dan batas bisa berubah; cek ulang sebelum deploy.

## Tujuan

Menjalankan aplikasi FastAPI yang sudah ada di Cloudflare tanpa server yang harus dirawat sendiri. Data tidak boleh hilang saat kontainer tidur, restart, atau di-deploy ulang.

## Masalah yang diselesaikan

Disk Cloudflare Containers tidak permanen: setiap kali instance bangun lagi, disk kembali seperti isi image. SQLite di `/data` (rancangan ADR 0006) akan hilang. Karena itu:

| Data | Sekarang | Di Cloudflare |
| --- | --- | --- |
| Tabel (pengguna, progres, percobaan, peristiwa, laporan, ...) | SQLite di disk | **D1**, diakses kontainer lewat Worker |
| File lampiran laporan (≤ 5 MB) | kolom BLOB `laporan.file` | **R2**; batas baris D1 2 MB tidak cukup |
| Email link masuk | SMTP pihak ketiga | **Belum dipakai** (ADR 0010). Bila akun email dinyalakan: Cloudflare Email Service lewat SMTP `smtp.mx.cloudflare.net:465`, dan kontainer perlu `enableInternet: true` |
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
                        (tanpa akses internet keluar: enableInternet false)
```

- **Satu instance saja**, dipanggil dengan nama tetap. Pembatas laju di memori (`app/batas.py`) tetap benar karena semua permintaan sampai ke proses yang sama; hitungannya hilang saat instance tidur, dan itu dapat diterima.
- **Ukuran instance:** mulai dari `basic` (1/4 vCPU, 1 GiB, disk 4 GB) karena openpyxl memuat seluruh workbook ke memori. Ukur pemakaian memori saat menilai file 5 MB; turun ke `lite` (256 MiB) hanya bila hasil ukur aman.
- **Tidur:** instance tidur setelah 10 menit tanpa permintaan (30 menit sampai 2026-12-25). Cold start 1–3 detik. Memori ditagih selama instance menyala, dan sebagian besar yang membangunkannya adalah perayap mesin pencari: 8–24 Desember 2026 terpakai sekitar 150 GiB-jam. Akibatnya hitungan pembatas laju juga hilang setelah 10 menit sepi.
- **Image baru setelah deploy:** dengan kebijakan `durable-object`, deploy tidak mengganti kontainer yang sedang jalan. Permintaan pertama setelah deploy membandingkan image kontainer (`inspect()`) dengan `images.base`; bila berbeda, kontainer dihentikan (`destroy()`) lalu dinyalakan dengan image baru. Akibatnya permintaan itu kena cold start. Ditambahkan 2026-12-08 setelah deploy i18n fase 1 sempat tetap melayani image lama.
- **Rahasia** (`APP_SECRET`, `ADMIN_TOKEN`) disimpan sebagai secret Worker dan diteruskan ke kontainer sebagai variabel lingkungan saat `start()`. Kode Python tidak pernah memegang token API Cloudflare; akses D1/R2 cukup lewat host internal.
- **Kesiapan:** Worker menunggu `/robots.txt` menjawab 200 (tanpa kueri D1) sebelum meneruskan permintaan pertama.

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
- Kueri baca (`select`/`with`) memakai `raw({columnNames: true})` supaya urutan kolom terjaga; kueri tulis memakai `run()` untuk `last_row_id` dan `changes`.
- Kontainer tidak punya akses internet; host lain tidak bisa dihubungi.

## Berkas

- `cloudflare/worker.ts`: Durable Object `Aplikasi` (pemilik kontainer, API `ctx.container`), entrypoint `D1Gudang` dan `R2Gudang`, dan handler fetch yang meneruskan semua permintaan ke instance `utama`.
- `cloudflare.config.ts`: konfigurasi CLI `cf` (kontainer dengan `schedulingPolicy: "durable-object"`, binding D1 `DB`, R2 `LAMPIRAN`, secret, `APP_BASE_URL`). **Ganti `APP_BASE_URL`** dengan domain produksi sebelum deploy.
- `vite.config.mts`, `package.json`, `tsconfig.json`: build Worker (`@cloudflare/vite-plugin`) dan pemeriksaan tipe (`npm run cek`). Tipe binding dibuat dengan `npm run types` ke `.cloudflare/` (tidak di-commit).
- `migrations/0001_awal.sql`: skema D1. SQLite lokal memakai berkas yang sama (tabel `_migrasi`).
- `app/d1.py` (penggerak D1), `app/lampiran.py` (lampiran R2/lokal), `tests/gudang_palsu.py` (tiruan Worker Gudang untuk tes).

## Langkah deploy (dikerjakan/disetujui pemilik)

Alamat produksi: **https://learnexcel.vvizh.com** (zona `vvizh.com` sudah di DNS Cloudflare; domain utama `vvizh.com` dipakai situs lain, jadi tidak disentuh).

### Jalur utama: Workers Builds (tanpa Docker di laptop)

Image dibangun di server Cloudflare dari repo GitHub privat, karena storage laptop terbatas untuk Docker Desktop.

1. Kode di-push ke repo GitHub privat (branch `main`).
2. **Selesai 2026-12-08:** D1 `belajar-excel` (APAC, tanpa read replica, ID dikunci di `cloudflare.config.ts`) dengan migrasi `0001_awal.sql` terpasang, dan bucket R2 `belajar-excel-lampiran` (APAC). Migrasi berikutnya: `npx cf d1 migrations apply <ID-DATABASE> --dir migrations`.
3. Di dashboard Cloudflare: **Workers & Pages → Create → Import a repository**, pilih repo ini. Nama Worker `belajar-excel`, build command `npx cf build` (bawaan import), deploy command `npx cf deploy --force` (repo menjadi sumber kebenaran; tanpa `--force` deploy dibatalkan bila setelan dashboard berbeda), root directory `/`. Izin GitHub App harus diberikan pemilik sendiri.
4. Di Worker `belajar-excel` → **Settings → Variables and Secrets**: tambahkan secret `APP_SECRET` (≥ 32 karakter acak) dan `ADMIN_TOKEN` (≥ 24 karakter acak). Nilainya hanya diketahui pemilik.
5. Setiap push ke `main` membangun dan men-deploy ulang. Custom domain `learnexcel.vvizh.com` dipasang otomatis dari `domains` di `cloudflare.config.ts`.
6. Uji asap: `python scripts/uji_asap.py https://learnexcel.vvizh.com`.

### Jalur cadangan: deploy dari laptop

Butuh Docker Desktop (atau mesin kompatibel Docker) yang menyala. Langkahnya sama, hanya langkah 3 dan 5 diganti `npx cf deploy` dari laptop. Secret bisa diisi dengan `npx wrangler secret put <NAMA> --name belajar-excel`.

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

- [x] Tes Python lulus dengan kedua penggerak (188 tes, 2026-12-08).
- [x] Worker lolos pemeriksaan tipe dan bundelnya terbangun (`cf deploy --dry-run` sampai tahap image; image butuh Docker).
- [ ] Tes Worker otomatis untuk kontrak `/query` dan penolakan kunci R2. Belum dibuat; kontraknya sekarang diuji lewat tiruan Python.
- [ ] Worker dan kontainer berjalan di lingkungan pratinjau dengan D1, R2, dan Email Service sungguhan.
- [ ] Data tetap ada setelah instance dihentikan paksa lalu dibangunkan.
- [x] Uji asap di domain produksi: 13/15 pada deploy pertama; dua kegagalan (pengalihan http, pola skor di skrip) diperbaiki; 15/15 setelah build `9bad4e1e`.
- [ ] `deploy.md`, roadmap, CHANGELOG, dan README diperbarui.

## Yang dikerjakan pemilik (bukan Claude)

- Membuat akun Cloudflare, berlangganan Workers Paid, dan menambahkan domain ke DNS Cloudflare.
- Memasang Docker Desktop dan login CLI `cf` di laptop sendiri.
- Menyetujui pembuatan D1 dan R2, serta setiap deploy.
- Mengisi secret (`APP_SECRET`, `ADMIN_TOKEN`) sendiri.

## Di luar cakupan

- Lebih dari satu instance kontainer, dan pembatas laju yang disimpan di luar memori.
- Memindahkan penilaian ke Python Worker tanpa kontainer.
