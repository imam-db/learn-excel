# 0012. Kunci progres soal menurut urutan, bukan nama lembar

- Status: Diterima
- Tanggal: 2026-12-08

## Konteks

Tabel `soal_lulus` mencatat soal proyek yang sudah lulus per pengguna dengan kolom `lembar`. Sampai fase 1 i18n, isinya nama lembar di file soal (`Soal1` sampai `Soal4`). Jumlah baris per pelajaran dibandingkan dengan jumlah soal untuk menentukan pelajaran dan modul yang selesai.

Mulai fase 2 ([spesifikasi i18n](../specs/i18n.md)), tiap pelajaran bisa punya versi Inggris dan Indonesia. Spesifikasi mengizinkan nama lembar soal berbeda per bahasa (`Task1` di versi Inggris, `Soal1` di versi Indonesia), supaya file latihan versi Inggris tidak memakai kata Indonesia. Progres harus sama di semua bahasa ([ADR 0011](0011-bahasa-sumber-inggris-terjemahan-indonesia.md)). Kalau nama lembar tetap dipakai, pengguna yang mengerjakan `Task1` lalu `Soal1` akan tercatat lulus dua soal padahal satu.

## Keputusan

- Kolom `lembar` di `soal_lulus` berisi kunci soal `Soal<n>`, dengan `n` urutan soal di `kunci.yaml` (mulai 1). Kunci ini sama di semua bahasa dan dibuat oleh `kunci_soal()` di `app/main.py`.
- Urutan soal di `kunci.yaml` sama di semua versi bahasa sebuah pelajaran. `tests/test_kartu.py` memeriksanya (`test_struktur_sama_antarbahasa`).
- Nama lembar di file soal boleh berbeda per bahasa. Nama itu hanya dipakai untuk membaca file unggahan dan menampilkan hasil.
- Skema database tidak berubah. Kunci `Soal<n>` sama dengan nama lembar semua pelajaran Indonesia yang ada, jadi baris lama tetap benar tanpa migrasi.

## Pilihan lain yang ditimbang

- **Nama lembar sama di semua bahasa (`Soal1`)**: tanpa perubahan kode, tetapi file latihan versi Inggris memakai kata Indonesia.
- **Nama lembar Inggris (`Task1`) di semua bahasa**: konsisten dengan bahasa sumber, tetapi baris lama di `soal_lulus` harus dimigrasi. Pengguna Indonesia juga melihat nama lembar Inggris.
- **Kolom baru berisi nomor soal (integer)**: lebih bersih, tetapi butuh migrasi skema D1 dan pengisian ulang data, padahal nilainya setara dengan `Soal<n>`.

## Akibat

- Menyisipkan, menghapus, atau menukar urutan soal di sebuah pelajaran menggeser progres pengguna yang sudah ada. Soal baru ditambahkan di akhir. Mengubah urutan berarti perubahan data yang harus direncanakan.
- Kolom `lembar` di `soal_lulus` tidak lagi selalu sama dengan nama lembar di file. Namanya dibiarkan agar skema tidak berubah; artinya dicatat di sini dan di `kunci_soal()`.
- Tabel `percobaan` dan `laporan` tetap menyimpan nama lembar asli hasil penilaian, karena keduanya untuk dibaca manusia.
