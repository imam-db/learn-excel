# 0009. Produksi di Cloudflare: Containers untuk aplikasi, D1 untuk data, R2 untuk lampiran

- Status: Diusulkan
- Tanggal: 2026-12-07
- Menggantikan: [0006](0006-hosting-satu-kontainer-dengan-disk.md)

## Konteks

ADR 0006 memilih satu kontainer dengan disk persisten di VPS. Pemilik produk memilih tidak merawat server sendiri dan ingin memakai Cloudflare Containers.

Disk Cloudflare Containers tidak permanen. Setiap kali instance bangun dari tidur, disk kembali seperti isi image. Karena itu SQLite di disk tidak bisa menjadi tempat data. Selain itu:
- satu baris D1 maksimal 2 MB, sedangkan lampiran laporan bisa sampai 5 MB;
- kode di dalam kontainer bisa memakai binding Worker (D1, R2) lewat *outbound intercept* ke `WorkerEntrypoint`, tanpa token API.

Rincian: [specs/cloudflare.md](../specs/cloudflare.md).

## Keputusan

- Aplikasi FastAPI yang ada tetap berjalan sebagai image Docker di **Cloudflare Containers**: satu instance bernama tetap, dengan Worker TypeScript kecil di depannya.
- Data tabel pindah ke **D1**. Python mengaksesnya lewat host internal `d1.internal` yang dicegat Worker. Setiap pernyataan SQL langsung tersimpan; kode tidak bergantung pada transaksi banyak pernyataan.
- File lampiran laporan pindah ke **R2** (kunci `laporan/<id>.xlsx`). Aturan ADR 0007 (disimpan hanya bila dilaporkan, dihapus setelah 90 hari) tetap berlaku.
- Email link masuk memakai **Cloudflare Email Service** lewat SMTP port 465, yang sudah didukung kode.
- SQLite tetap menjadi penggerak bawaan untuk dev lokal dan tes, dipilih dengan `DB_DRIVER`.

## Pilihan lain yang ditimbang

- **VPS + Docker Compose (ADR 0006), Cloudflare hanya di depan:** tanpa ubah kode, tetapi pemilik harus merawat server.
- **Containers + SQLite dengan cadangan ke R2 atau snapshot:** perubahan kode paling kecil, tetapi data di antara dua cadangan bisa hilang saat instance mati mendadak.
- **Python Worker tanpa kontainer + D1:** lebih murah dan tanpa cold start kontainer, tetapi penilaian openpyxl untuk file 5 MB berisiko melewati batas memori dan CPU Worker, dan aplikasi harus diporting ke runtime Pyodide.
- **Platform kontainer lain dengan volume (Fly.io, Railway):** mendukung disk permanen, tetapi pemilik memilih Cloudflare.

## Akibat

- `app/db.py` mendapat penggerak D1. Kode yang selama ini membaca lalu menulis dalam satu transaksi (token masuk, pembuatan pengguna) diubah menjadi pernyataan atomik tunggal.
- Kolom `laporan.file` (BLOB) diganti `laporan.file_kunci`.
- Muncul kode TypeScript pertama di repo (`cloudflare/`), dan biaya tetap minimal US$5/bulan (Workers Paid).
- Caddy, `docker-compose.yml`, dan `scripts/cadangkan_db.py` tidak dipakai di produksi Cloudflare. Berkas itu tetap disimpan untuk opsi VPS.
- Setiap kueri melewati Worker, jadi latensi bertambah. Lokasi kontainer tidak dijamin di Asia.
- Domain harus memakai DNS Cloudflare (syarat Email Sending).
