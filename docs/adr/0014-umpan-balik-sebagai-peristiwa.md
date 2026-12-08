# 0014. Umpan balik pelajaran disimpan sebagai peristiwa, tanpa analitik pihak ketiga

- Status: Diterima
- Tanggal: 2026-12-09

## Konteks

Tahap 1 roadmap ditutup dengan uji bersama ≥ 20 pengguna. Untuk itu tim perlu tahu tiga hal per pelajaran: seberapa jelas menurut pengguna, di kartu mana pengguna berhenti, dan soal proyek mana yang paling sering gagal. Dua yang terakhir sudah tersimpan (`kartu_progres.sampai` dan `percobaan.detail`); yang belum ada hanya pendapat pengguna.

Skema D1 di produksi diubah lewat migrasi yang dijalankan manual dengan CLI (`cf d1 migrations apply`), terpisah dari deploy otomatis Workers Builds. Kode yang memakai tabel baru akan gagal bila ter-deploy sebelum migrasinya dijalankan.

## Keputusan

- Umpan balik (nilai kejelasan 1–5 dan komentar opsional ≤ 500 karakter) disimpan sebagai baris `peristiwa` bernama `umpan_balik` dengan data `{pelajaran, nilai, komentar}`. Tidak ada tabel atau migrasi baru.
- Pengirimnya diikat ke pengguna anonim yang sama dengan progres (ADR 0010). Bila pengguna mengirim lagi untuk pelajaran yang sama, laporan memakai kiriman terakhirnya.
- Tidak ada email, nama, alamat IP, atau user agent yang disimpan bersama umpan balik. Formulir mengingatkan agar komentar tidak berisi data pribadi. Komentar hanya dibaca tim lewat `/admin/metrik`.
- Laporan berhenti di kartu mana dan soal mana yang gagal dihitung dari data yang sudah ada, tanpa pelacakan tambahan dan tanpa layanan analitik pihak ketiga (selain Cloudflare Web Analytics yang sudah ada, yang tidak terkait per pengguna).

Rincian: [specs/uji-pengguna.md](../specs/uji-pengguna.md).

## Pilihan lain yang ditimbang

- **Tabel `umpan_balik` baru:** query lebih rapi dan bisa diberi indeks, tetapi butuh migrasi D1 manual yang harus dijalankan sebelum deploy. Untuk puluhan sampai ratusan baris, tabel `peristiwa` sudah cukup; bila volumenya besar, data bisa dipindah ke tabel sendiri lewat ADR baru.
- **Formulir pihak ketiga (Google Forms dan sejenisnya):** cepat dibuat, tetapi tidak terkait pelajaran dan progres, membawa pengguna keluar situs, dan mengirim data ke pihak lain.
- **Analitik produk pihak ketiga (rekaman sesi, heatmap):** detail, tetapi berlebihan untuk 20 pengguna dan bertentangan dengan janji produk soal data minimal.
- **Peristiwa per kartu (setiap kartu dibuka/dijawab):** lebih detail daripada `kartu_progres`, tetapi menambah banyak tulisan ke D1 dan belum diperlukan; `sampai` sudah menunjukkan titik berhenti.

## Akibat

- Bisa di-deploy tanpa mengubah skema produksi.
- `peristiwa.data` berupa JSON, jadi laporan membaca dan mengolahnya di Python, bukan dengan agregasi SQL. Cukup untuk skala uji; perlu ditinjau bila peristiwa mencapai puluhan ribu baris.
- Komentar bebas bisa saja berisi data pribadi meski sudah diingatkan. Tim menghapusnya manual bila ada.
