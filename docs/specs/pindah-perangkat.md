# Spesifikasi: pindah perangkat (kode sekali pakai)

> Status: selesai — 2026-12-19. Keputusan: [ADR 0016](../adr/0016-pindah-perangkat-dengan-kode-sekali-pakai.md). Induk: [progres-anonim.md](progres-anonim.md) (ADR 0010).

## Tujuan

Progres anonim terikat pada satu browser (cookie `sesi`). Pengguna yang mulai di HP lalu mengerjakan proyek di laptop tercatat sebagai dua pengguna. Akibatnya progresnya terpecah, dan angka uji pengguna di `/admin/metrik` kacau ([rencana-uji-pengguna.md](../rencana-uji-pengguna.md)).

Fitur ini memindahkan progres ke perangkat lain **tanpa email dan tanpa akun**.

## Alur

1. **Perangkat asal** (yang sudah punya progres) membuka **Progres** → bagian **"Lanjutkan di perangkat lain"** → tombol **"Buat kode"**.
2. Halaman menampilkan **kode 8 karakter** (`ABCD-2345`) dan **tautan** `/<bahasa>/continue?code=ABCD2345`, berlaku **30 menit** dan hanya **sekali pakai**. Ada tombol salin tautan.
3. **Perangkat tujuan** membuka tautan itu, atau membuka `/continue` dan mengetik kodenya, lalu menekan **"Lanjutkan di sini"**.
4. Perangkat tujuan kini memakai pengguna yang sama dengan perangkat asal. Progres yang sudah ada di perangkat tujuan **digabungkan** ke situ, lalu pengguna diarahkan ke Progres dengan pesan berhasil.

GET `/continue` **tidak pernah** memakai kode. Pratinjau tautan di WhatsApp atau Telegram membuka URL secara otomatis, dan kode sekali pakai akan habis bila GET ikut memakainya. Pemakaian kode hanya lewat POST dengan CSRF.

## Aturan

| Hal | Aturan |
| --- | --- |
| Siapa yang bisa membuat kode | Pengguna anonim yang sudah punya sesi. Tanpa sesi: bagian ini menjelaskan bahwa belum ada progres untuk dipindahkan. Pengguna ber-email (bila `AKUN_EMAIL=1`) tidak melihat bagian ini; cukup masuk dengan email di perangkat lain |
| Bentuk kode | 8 karakter dari `23456789ABCDEFGHJKMNPQRSTUVWXYZ` (tanpa 0/O, 1/I/L), dibuat dengan `secrets`. Masukan dinormalkan: huruf besar, selain huruf dan angka dibuang |
| Masa berlaku | 30 menit sejak dibuat; satu kali pakai |
| Batas | Membuat: 10 per IP per jam. Memakai (benar atau salah): 10 per IP per 15 menit |
| Tujuan ber-email | Ditolak dengan pesan; tidak ada yang berubah |
| Kode milik pengguna yang sama | Berhasil tanpa penggabungan |
| Kode salah, kedaluwarsa, atau sudah dipakai | Formulir tampil lagi dengan pesan yang sesuai (400) |

## Penyimpanan (tanpa migrasi skema)

- Membuat kode: `catat(c, "kode_pindah", uid, kode=<kode>)`. Pencarian kode memakai `nama='kode_pindah' and data=<json>` (indeks `idx_peristiwa_nama`).
- Sekali pakai: `insert into token_terpakai values ('pindah:<kode>', now) on conflict(jti) do nothing`. Bila `rowcount = 0`, kode sudah dipakai. Satu pernyataan atomik, aman di D1 tanpa transaksi (sama seperti token masuk).
- Penggabungan dari pengguna tujuan `T` ke pengguna asal `A`. Setiap pernyataan idempoten, jadi kegagalan di tengah tidak merusak data:
  1. `kartu_progres`: salin baris `T` ke `A`; bila bentrok, ambil `sampai` terbesar.
  2. `soal_lulus`: salin baris `T` ke `A`, yang sudah ada diabaikan.
  3. `percobaan`, `peristiwa`, `laporan`: `pengguna_id` dari `T` diganti `A`.
  4. Hapus baris `kartu_progres` dan `soal_lulus` milik `T`. Baris `pengguna` `T` dibiarkan; tanpa sesi, baris itu tidak terpakai.
- Dicatat: `catat(c, "pindah_perangkat", A, gabung=<T atau null>)`.

## Teks

- **Progres**, bagian baru (hanya pengguna anonim):
  - judul "Continue on another device";
  - isi "Make a one-time code, then open the link or type the code on your other device. Progress already on that device is added to this one.";
  - tombol "Make a code".
- **Setelah membuat kode:**
  - kode besar;
  - kolom tautan hanya-baca dengan tombol "Copy link";
  - "Valid for 30 minutes, once. Anyone with this code can see and continue your progress."
- **Halaman pelajaran:** di bawah "Your progress is saved in this browser." ditambah tautan "Switch devices?" ke `/progress#pindah`.
- **`/continue`:**
  - judul "Continue your progress here";
  - kolom kode, tombol "Continue here";
  - catatan "Progress already in this browser is added to it."
- **Pesan:**
  - "That code doesn't exist or has expired. Make a new one on your other device."
  - "That code has already been used. Make a new one on your other device."
  - "This browser is signed in with an email. Sign in with that email on your other device instead."
- **Berhasil (Progres):** "Done: this browser now continues your progress."

Semua teks lewat `_()` dan diterjemahkan ke `id`.

## Tes

- Membuat kode butuh sesi dan CSRF; kode 8 karakter dari alfabet yang benar; tautan muncul di halaman.
- GET `/continue?code=…` tidak memakai kode; POST memakainya, memasang cookie `sesi` milik pengguna asal, dan progres asal tampil di perangkat tujuan.
- Penggabungan: kartu mengambil nilai terbesar, soal lulus digabung, percobaan dan umpan balik pindah pemilik; tidak ada baris tersisa untuk `T`.
- Kode kedua kali ditolak; kode kedaluwarsa (waktu dimundurkan) ditolak; kode salah ditolak; batas percobaan per IP.
- Tujuan ber-email ditolak (dengan `AKUN_EMAIL=1`).
- Semua tes jalan dengan penggerak SQLite dan D1 tiruan.

## Kriteria selesai

- [x] Alur berjalan di `/en/` dan `/id/`, dicek di browser (desktop dan ukuran HP).
- [x] Semua tes lulus; teks baru diterjemahkan.
- [x] Rencana uji pengguna menyebut fitur ini sebagai jalan keluar bila peserta terlanjur mulai di HP.

Tambahan saat dikerjakan: GET `/progress/transfer` mengalihkan ke Progres (tautan ganti bahasa dari halaman hasil), dan kalimat di Progres untuk pengguna anonim kini menunjuk ke bagian ini, bukan lagi "progres tidak ikut bila pindah perangkat".
