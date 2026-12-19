# 0016. Pindah perangkat dengan kode sekali pakai

- Status: Diterima
- Tanggal: 2026-12-19

## Konteks

Sejak ADR 0010, progres disimpan per browser lewat sesi anonim, dan login email dimatikan. Undangan uji pengguna dikirim lewat WhatsApp, sehingga banyak peserta mulai di HP lalu mengerjakan proyek di laptop. Akibatnya satu orang menjadi dua pengguna: progresnya terpecah, dan angka H1 di `/admin/metrik` tidak bisa dipercaya. Pengguna sungguhan nanti juga akan mengalami hal yang sama.

Migrasi skema D1 di produksi dijalankan manual lewat CLI Cloudflare, jadi perubahan tabel butuh langkah tambahan dari pemilik.

## Keputusan

- Perangkat asal membuat **kode 8 karakter sekali pakai yang berlaku 30 menit**. Perangkat tujuan memakai kode itu lewat **POST** (bukan GET, karena pratinjau tautan di aplikasi chat membuka URL secara otomatis), lalu mendapat sesi pengguna asal.
- Progres yang sudah ada di perangkat tujuan **digabungkan** ke pengguna asal, supaya satu orang tercatat sebagai satu pengguna.
- **Tanpa tabel baru.** Kode dicatat sebagai peristiwa `kode_pindah`, dan sifat sekali pakai dijaga oleh tabel `token_terpakai` yang sudah ada, dengan satu pernyataan atomik.
- Hanya untuk pengguna anonim. Pengguna ber-email cukup masuk dengan emailnya.

Rincian: [specs/pindah-perangkat.md](../specs/pindah-perangkat.md).

## Pilihan lain yang ditimbang

- **Menyalakan login email (ADR 0010 dibalik).** Menyelesaikan masalah, tetapi menambah gesekan, butuh email yang benar-benar sampai, dan bertentangan dengan alasan ADR 0010.
- **Token bertanda tangan panjang di tautan (tanpa simpanan).** Tidak bisa diketik dari layar HP. Pembatalan dan sekali pakai tetap butuh simpanan.
- **Tabel `kode_pindah` sendiri.** Lebih rapi, tetapi butuh migrasi D1 manual di produksi. Bisa dipindahkan nanti bila tabel `peristiwa` menjadi terlalu besar.
- **Kode QR.** Lebih nyaman dari HP ke laptop, tetapi menambah dependensi. Bisa ditambahkan di atas kode yang sama.
- **Tanpa penggabungan (perangkat tujuan cukup berganti sesi).** Lebih sederhana, tetapi progres di perangkat tujuan hilang dan metrik tetap menghitung dua orang.

## Akibat

- Siapa pun yang memegang kode dalam 30 menit itu bisa melihat dan melanjutkan progres. Risikonya kecil, karena progres anonim tidak berisi data pribadi. Hal ini disebut di halaman.
- Tabel `peristiwa` sekarang juga menyimpan kode yang masih berlaku selama 30 menit. `/admin/metrik` tidak menampilkannya.
- Penggabungan memindahkan `percobaan`, `peristiwa`, dan `laporan` ke pengguna asal. Jumlah baris `pengguna` tidak berkurang; jumlah pengguna sungguhan bisa dikoreksi dengan peristiwa `pindah_perangkat`.
