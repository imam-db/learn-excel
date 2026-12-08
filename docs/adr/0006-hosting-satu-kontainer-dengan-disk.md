# 0006. Produksi berjalan sebagai satu kontainer dengan disk persisten, bukan serverless

- Status: Digantikan oleh [0009](0009-produksi-di-cloudflare-containers-d1.md)
- Tanggal: 2026-12-07

## Konteks

[mvp.md](../specs/mvp.md) awalnya menulis "hosting: platform serverless murah". Sejak [ADR 0004](0004-web-fastapi-jinja-sqlite.md), aplikasi adalah satu layanan Python dengan database SQLite berupa satu file. Akibatnya:

- File SQLite harus ada di disk yang **bertahan** antar-restart dan antar-deploy. Di platform serverless, disk bersifat sementara dan tiap permintaan bisa dilayani instans yang berbeda.
- SQLite hanya aman ditulis dari **satu mesin**. Pembatas laju login dan unggah ([app/batas.py](../../app/batas.py)) juga disimpan di memori satu proses.
- Penilaian memakai openpyxl. Waktu muat awalnya akan terasa bila tiap permintaan memicu cold start.

Pengguna awal ada di Indonesia. Target tahap ini adalah uji dengan ≥ 20 pengguna dan biaya serendah mungkin.

## Keputusan

- Aplikasi dikemas sebagai **satu image Docker** ([Dockerfile](../../Dockerfile)):
  - menjalankan **satu proses uvicorn dengan satu worker**;
  - berjalan sebagai pengguna non-root;
  - database berada di volume `/data`.
- Target utama adalah **satu VPS kecil** (1 vCPU, 1–2 GB RAM) di region Jakarta atau Singapura, dijalankan dengan [docker-compose.yml](../../docker-compose.yml):
  - kontainer aplikasi;
  - **Caddy** sebagai reverse proxy, yang mengurus HTTPS otomatis.
- Image yang sama juga bisa dipakai di platform kontainer yang menyediakan **volume persisten** (lihat pilihan lain). Penyedia VPS atau platform dipilih pemilik produk dan tidak dikunci di kode.
- Mode produksi diaktifkan dengan `APP_ENV=produksi`. Di mode ini aplikasi **menolak start** bila salah satu syarat berikut tidak terpenuhi:
  - `APP_SECRET` berisi minimal 32 karakter;
  - `APP_BASE_URL` memakai https;
  - `SMTP_HOST` terisi;
  - `SMTP_FROM` berisi alamat pengirim yang benar.

  Dengan begitu, salah konfigurasi tidak diam-diam jatuh ke mode pengembangan.
- Cadangan database dibuat dengan API backup sqlite3 ([scripts/cadangkan_db.py](../../scripts/cadangkan_db.py)) dan disalin ke luar server secara berkala.

## Pilihan lain yang ditimbang

- **Serverless (fungsi atau kontainer tanpa disk)**: murah saat sepi. Ditolak karena tidak cocok dengan SQLite. Memakainya berarti pindah ke database terkelola (Postgres) dan pembatas laju bersama, yaitu pekerjaan tambahan yang belum dibutuhkan untuk 20–1.000 pengguna.
- **Platform kontainer terkelola dengan volume** (PaaS): deploy dari git, HTTPS dan log sudah tersedia, tanpa perlu mengurus server. Kekurangannya:
  - biaya biasanya sedikit di atas VPS termurah;
  - volume sering mengunci aplikasi ke satu instans dan satu region;
  - pilihan region Indonesia terbatas.

  Tetap layak bila tidak ingin mengelola server, karena image-nya sama.
- **Beberapa worker atau instans**: tidak perlu untuk beban tahap ini. Pilihan ini membutuhkan Postgres dan pembatas laju bersama, dan akan dicatat lewat ADR baru bila dibutuhkan.
- **Postgres terkelola sejak awal**: lebih siap untuk skala besar, tetapi menambah biaya dan satu layanan lagi tanpa kebutuhan nyata. Pindah tetap mudah karena SQL-nya sederhana.

## Akibat

- Biaya tetap dan rendah. Satu server yang harus dirawat:
  - pembaruan sistem operasi;
  - pembaruan image;
  - pemantauan `/healthz`.
- Ada titik kegagalan tunggal. Untuk tahap validasi hal ini diterima; jaminannya adalah cadangan harian di luar server.
- Deploy ulang menyebabkan jeda beberapa detik.
- Pengiriman email tautan masuk butuh penyedia SMTP transaksional, serta SPF dan DKIM di domain, supaya email tidak masuk spam.
- [mvp.md](../specs/mvp.md) bagian hosting mengikuti ADR ini. Rincian langkah ada di [specs/deploy.md](../specs/deploy.md).
