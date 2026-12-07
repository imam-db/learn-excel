# 0007. File jawaban disimpan hanya bila pengguna melaporkan nilai salah

- Status: Diterima
- Tanggal: 2026-12-07

## Konteks

Sejak [mvp.md](../specs/mvp.md), file jawaban yang diunggah hanya dinilai di memori lalu dibuang. Janji "file tidak disimpan setelah dinilai" juga tertulis di halaman pelajaran.

Penilai belum diuji dengan file dari Excel for the web dan versi Excel lain. Bila penilai salah menilai, tim tidak bisa memperbaikinya tanpa melihat file yang menyebabkan masalah. File .xlsx bisa memuat data pribadi:
- nama penyusun di properti file;
- folder simpan, yang berisi nama pengguna Windows;
- isi sel, bila pengguna menulis sesuatu di luar soal.

## Keputusan

- Unggahan untuk **dinilai tetap tidak disimpan**.
- File hanya disimpan bila pengguna **sendiri melampirkannya** di formulir "Laporkan nilai salah" ([spesifikasi](../specs/laporan-nilai.md)). Penjelasan tentang apa yang disimpan, apa yang dihapus, dan berapa lama tampil di formulir itu.
- Sebelum disimpan, nama penyusun, nama pengubah terakhir, dan folder simpan dihapus dari file. Isi sel tidak diubah.
- File disimpan sebagai BLOB di tabel `laporan` (SQLite), sehingga ikut prosedur cadangan yang sama.
- File dihapus otomatis 90 hari setelah laporan masuk. Teks laporan tetap disimpan.
- File hanya bisa diunduh oleh email yang terdaftar di `ADMIN_EMAILS`.

## Pilihan lain yang ditimbang

- **Menyimpan semua unggahan sementara** (mis. 7 hari) supaya bisa diperiksa tanpa diminta. Lebih lengkap, tetapi melanggar janji di halaman dan menyimpan data semua orang demi sedikit kasus. Ditolak.
- **Laporan hanya berupa teks**: paling aman, tetapi sering tidak cukup. Penyebab salah nilai ada di cara file disimpan, dan itu hanya terlihat dari filenya. Ditolak.
- **File disimpan di folder disk, bukan di SQLite**: database lebih ramping, tetapi butuh cadangan dan pembersihan terpisah. Volume laporan diperkirakan kecil. Bisa dipindah nanti lewat ADR baru.

## Akibat

- Database bisa membesar hingga sekitar 5 MB per laporan berfile. Batas laju 5 laporan per IP per jam dan penghapusan 90 hari menahan pertumbuhannya.
- Cadangan database kini bisa berisi file pengguna selama 90 hari. Cadangan harus diperlakukan sama rahasianya dengan database.
- Bila nanti ada halaman kebijakan privasi, ketentuan ini harus dicantumkan di sana.
