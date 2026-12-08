# 0010. Akun email ditunda; progres disimpan anonim per browser

- Status: Diterima
- Tanggal: 2026-12-07

## Konteks

Login magic link (ADR 0004, [web-mvp.md](../specs/web-mvp.md)) butuh layanan pengiriman email: akun penyedia, verifikasi domain, dan kuota. Satu-satunya fungsi email saat ini adalah login, sedangkan login hanya dipakai untuk menyimpan progres. Pemilik produk memutuskan akun dan email baru dibuat bersama paket Pro berbayar.

## Keputusan

- Login email dimatikan secara bawaan. Kodenya tetap ada dan bisa dinyalakan dengan `AKUN_EMAIL=1`.
- Pengunjung yang pertama kali menyimpan progres (unggah jawaban yang dinilai, atau maju di kartu) mendapat baris `pengguna` tanpa email dan cookie sesi `sesi` yang berlaku 365 hari. Progres terikat ke browser itu.
- Halaman admin dibuka dengan `ADMIN_TOKEN` lewat HTTP Basic. `ADMIN_EMAILS` tetap berlaku bila `AKUN_EMAIL=1`.
- Saat akun email dinyalakan nanti, login dari browser yang punya progres anonim menempelkan email ke baris anonim itu, sehingga progresnya tidak hilang.

Rincian: [specs/progres-anonim.md](../specs/progres-anonim.md).

## Pilihan lain yang ditimbang

- **Tetap login email lewat Cloudflare Email Service:** progres ikut lintas perangkat, tetapi butuh onboarding domain dan layanan yang masih beta, untuk fitur yang belum mendesak.
- **Login Google (OAuth):** tanpa mengirim email, tetapi perlu proyek Google Cloud, dan pengguna tanpa akun Google tidak bisa menyimpan progres.
- **Progres hanya di `localStorage` (tanpa server):** paling sederhana, tetapi analitik per pengguna (modul selesai, percobaan) hilang, dan progres tidak bisa digabung ke akun nanti.

## Akibat

- Progres hilang bila pengguna menghapus cookie atau berganti browser/perangkat. Hal ini dijelaskan di halaman Progres.
- Kolom `pengguna.email` menjadi boleh kosong. Database SQLite lokal yang lama dibangun ulang otomatis saat start.
- Tabel `pengguna` bisa berisi banyak baris anonim. Pembuatannya dibatasi per IP.
- Variabel SMTP tidak lagi wajib di produksi selama `AKUN_EMAIL` mati; `ADMIN_TOKEN` menjadi wajib.
