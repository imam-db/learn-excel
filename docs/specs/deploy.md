# Spesifikasi: deploy produksi

> Status: **opsi cadangan.** Produksi utama sekarang Cloudflare ([cloudflare.md](cloudflare.md), [ADR 0009](../adr/0009-produksi-di-cloudflare-containers-d1.md)). Langkah VPS di bawah tetap berlaku bila suatu saat pindah ke VPS; sejak [ADR 0010](../adr/0010-akun-email-ditunda-progres-anonim.md) SMTP hanya wajib bila `AKUN_EMAIL=1`, dan `ADMIN_TOKEN` wajib. Tanggal: 2026-12-07.
>
> - Induk: [mvp.md](mvp.md).
> - Keputusan hosting: [ADR 0006](../adr/0006-hosting-satu-kontainer-dengan-disk.md).
> - Yang masih harus diputuskan pemilik produk: penyedia VPS atau platform, nama domain, dan penyedia SMTP.

## Tujuan

Menjalankan web MVP di internet dengan HTTPS, email tautan masuk sungguhan, dan data yang aman dari kehilangan. Tujuannya uji dengan ≥ 20 pengguna (lihat [roadmap](../roadmap.md)).

## Yang disiapkan di repo

| Berkas | Isi |
| --- | --- |
| [Dockerfile](../../Dockerfile) | Image `python:3.12-slim`, dependensi terkunci, pengguna non-root, volume `/data`, `HEALTHCHECK` ke `/healthz`, uvicorn 1 worker dengan `--proxy-headers` |
| [.dockerignore](../../.dockerignore) | Hanya `app/`, `grader/`, `content/`, dan skrip cadangan yang masuk image. Tes, dokumen, data lokal, dan `.env` tidak ikut |
| [docker-compose.yml](../../docker-compose.yml) + [deploy/Caddyfile](../../deploy/Caddyfile) | Aplikasi + Caddy (HTTPS otomatis, batas badan permintaan 6 MB). Port aplikasi tidak dibuka ke luar |
| [.env.contoh](../../.env.contoh) | Semua variabel lingkungan beserta penjelasannya. Disalin ke `.env`, yang diabaikan git dan Docker |
| [requirements.txt](../../requirements.txt) / [requirements-dev.txt](../../requirements-dev.txt) | Dependensi jalan (versi dikunci) dipisah dari dependensi tes (pytest, httpx) |
| [scripts/cadangkan_db.py](../../scripts/cadangkan_db.py) | Cadangan SQLite yang aman saat aplikasi berjalan, ditambah `integrity_check` |
| [scripts/uji_asap.py](../../scripts/uji_asap.py) | Uji asap situs yang sudah dideploy (langkah 6) |

## Pengaman produksi di aplikasi

- **Penjaga konfigurasi.** Dengan `APP_ENV=produksi` (bawaan di Dockerfile), aplikasi gagal start dan menyebutkan apa yang kurang bila salah satu syarat berikut tidak terpenuhi:
  - `APP_SECRET` minimal 32 karakter;
  - `APP_BASE_URL` memakai `https://`;
  - `SMTP_HOST` terisi;
  - `SMTP_FROM` berisi alamat yang benar.

  Tanpa penjaga ini, `APP_SECRET` yang lupa diisi akan diam-diam membuat aplikasi berjalan dalam mode dev. Di mode dev, tautan masuk tampil di halaman dan cookie tidak `Secure`.
- **Header keamanan** di setiap respons:
  - `X-Content-Type-Options`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`;
  - `Content-Security-Policy`: sumber hanya situs sendiri, tanpa frame. Skrip sebaris masih diizinkan karena dipakai template. Pengecualiannya Cloudflare Web Analytics: skrip dari `https://static.cloudflareinsights.com` (disisipkan otomatis oleh Cloudflare) dan pengiriman data ke `https://cloudflareinsights.com`;
  - `Strict-Transport-Security` saat bukan mode dev.
- **Batas laju** di memori ([app/batas.py](../../app/batas.py)). Bila terlampaui, aplikasi membalas 429 dengan pesan berbahasa Indonesia.

  | Rute | Batas | Melindungi dari |
  | --- | --- | --- |
  | `POST /masuk` | 5 per email per 15 menit, 10 per IP per 15 menit | Pengeboman email dan pemborosan kuota SMTP |
  | `POST …/nilai` | 30 per IP per 5 menit | Beban CPU penilai |
- **Kegagalan SMTP** tidak menjadi galat 500. Pengguna mendapat halaman 503 "gagal dikirim, coba lagi", dan detailnya masuk log.
- **SQLite:**
  - mode WAL, sehingga pembaca tidak menunggu penulis;
  - `busy_timeout` 10 detik;
  - `jti` tautan masuk yang sudah kedaluwarsa dibersihkan saat verifikasi.
- **`GET /healthz`** mengembalikan `{"ok": true}` bila aplikasi hidup dan database bisa dibaca. Dipakai `HEALTHCHECK` Docker dan pemantau luar.
- **`HEAD`** dijawab seperti `GET` tanpa badan di semua halaman (pemantau uptime dan pemeriksa tautan sering memakai HEAD). Pengecualian: `/login/verify` tetap 405, supaya token masuk sekali pakai tidak habis oleh pemindai tautan email. HEAD ke `/pro` tidak dicatat sebagai `klik_pro`.
- **SMTP** mendukung port 587 (STARTTLS) dan 465 (TLS langsung).
- **File unggahan** hanya diproses di memori dan tidak disimpan. Yang disimpan hanya hasil penilaian.

## Langkah deploy (VPS + Docker Compose)

Langkah 1–3 dikerjakan pemilik produk, karena membuat akun, membayar, dan mengubah DNS.

1. **Siapkan server.** Sewa VPS kecil (1 vCPU, 1–2 GB, region Jakarta/Singapura), pasang Docker, dan buka hanya port 22, 80, dan 443.
2. **Siapkan domain.** Arahkan DNS `A` (dan `AAAA` bila ada) ke IP VPS.
3. **Siapkan SMTP transaksional.** Daftar di penyedia SMTP transaksional, verifikasi domain, lalu pasang SPF dan DKIM (dan DMARC) di DNS. Catat host, port, user, dan sandi SMTP.
4. Di server, ambil kode lalu salin `.env.contoh` ke `.env`. Isi nilainya:
   - `APP_SECRET`, dibuat dengan `python -c "import secrets; print(secrets.token_urlsafe(48))"`;
   - `APP_BASE_URL`;
   - `DOMAIN`;
   - semua variabel `SMTP_*`;
   - `ADMIN_EMAILS`.

   Lindungi berkasnya dengan `chmod 600 .env`. Bila `.env` disunting di Windows, simpan dengan akhir baris LF, karena CRLF menambahkan karakter `\r` ke setiap nilai.
5. Jalankan `docker compose up -d --build`. Caddy akan mengambil sertifikat HTTPS sendiri.
6. **Uji asap.** Jalankan dari laptop pengembang (bukan dari server, karena butuh `tests/data/excel365/`):

   ```sh
   python scripts/uji_asap.py https://<domain>
   ```

   [scripts/uji_asap.py](../../scripts/uji_asap.py) hanya memakai pustaka standar Python. Skrip ini memeriksa:
   - `/healthz`, halaman utama, satu pelajaran, referensi, `robots.txt`, berkas statis, dan 404;
   - `sitemap.xml` memakai `APP_BASE_URL` yang benar;
   - HSTS, cookie `Secure`, dan `http://` yang dialihkan ke `https://`;
   - header keamanan;
   - satu jawaban Excel 365 asli yang diunggah lalu dinilai lulus.

   Kode keluar 0 berarti semua lolos. Yang masih manual:
   - minta tautan masuk, pastikan email sampai ke kotak masuk (bukan spam) dan bisa dipakai masuk;
   - `/admin/metrik` terbuka untuk email admin.

   Bagian ini sekaligus menjadi uji pertama untuk hal yang belum bisa diuji di laptop: `docker build`, Caddy dan HTTPS, serta SMTP sungguhan.
7. **Cadangan harian.** Jalankan lewat cron di server:

   ```sh
   docker compose exec -T app python scripts/cadangkan_db.py /data/cadangan/app-$(date +%F).db
   ```

   Salin hasilnya ke luar server, lalu hapus cadangan yang lebih tua dari 14 hari. Simpan cadangan di tempat yang sama rahasianya dengan server, karena isinya mencakup email pengguna dan file yang dilampirkan di laporan nilai ([ADR 0007](../adr/0007-file-jawaban-disimpan-hanya-saat-dilaporkan.md)). Coba pulihkan satu kali sebelum mengundang pengguna.
8. **Pemantauan.** Pasang pemantau uptime luar ke `/healthz`. Log dibaca dengan `docker compose logs -f app`.

**Memperbarui aplikasi:** `git pull && docker compose up -d --build`. Jeda yang terjadi hanya beberapa detik, dan data tetap aman di volume `data`.

**Platform kontainer terkelola** (pilihan lain di ADR 0006):

- pakai Dockerfile yang sama;
- pasang volume persisten di `/data`;
- isi variabel dari `.env.contoh` sebagai secret platform;
- biarkan jumlah instans tetap 1;
- arahkan health check ke `/healthz`.

## Tes

- `tests/test_web.py`:
  - `/healthz` dan header keamanan;
  - produksi tanpa konfigurasi menolak start;
  - produksi lengkap mengirim HSTS dan cookie `Secure`;
  - batas laju per email (permintaan ke-6 mendapat 429);
  - SMTP gagal menghasilkan 503, bukan 500.
- Uji isi image tanpa Docker, karena Docker tidak terpasang di mesin pengembang saat ini. Yang dijalankan:
  - salinan berkas yang di-`COPY` Dockerfile, venv bersih dari `requirements.txt`;
  - perintah uvicorn yang sama dengan `APP_ENV=produksi`.

  Hasil yang diperiksa:
  - konfigurasi kosong membuat aplikasi gagal start dengan pesan lengkap;
  - `/healthz`, halaman, sitemap, dan berkas statis membalas 200, dengan HSTS terpasang;
  - jawaban Excel 365 asli dinilai 3 dari 3;
  - SMTP mati menghasilkan 503, dan permintaan masuk ke-6 mendapat 429;
  - database dalam mode WAL;
  - skrip cadangan menghasilkan berkas yang lolos `integrity_check`.
- **Belum diuji:**
  - `docker build` / `docker compose up` sungguhan;
  - Caddy dan HTTPS;
  - pengiriman email lewat SMTP sungguhan.

  Semuanya dikerjakan pada langkah 5–6 di server. `scripts/uji_asap.py` sudah dicoba ke server lokal mode produksi lewat http: 11 dari 12 cek lolos. Satu-satunya yang gagal adalah cek sitemap, dan itu memang diharapkan karena lokal dipanggil lewat http sedangkan `APP_BASE_URL` https.

## Kriteria selesai

- [x] Image, compose, dan contoh konfigurasi tersedia; rahasia tidak masuk git maupun image.
- [x] Aplikasi menolak start di produksi bila konfigurasi wajib kurang.
- [x] Healthcheck, header keamanan, batas laju, kegagalan SMTP yang ramah, dan cadangan DB tersedia.
- [ ] `docker compose up` berjalan di server dengan HTTPS.
- [ ] Email tautan masuk sampai ke kotak masuk (lolos SPF/DKIM).
- [ ] Cadangan harian berjalan dan sudah dicoba dipulihkan.

## Di luar cakupan

- Lebih dari satu instans.
- Postgres.
- CDN.
- Penyimpanan berkas unggahan.
- CI/CD otomatis: deploy masih manual lewat `git pull`. Repo belum punya remote.
