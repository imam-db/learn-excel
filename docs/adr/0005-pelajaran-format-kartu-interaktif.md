# 0005. Pelajaran berformat kartu interaktif beranimasi (gaya Brilliant) + proyek di Excel asli

- Status: Diterima
- Tanggal: 2026-12-05

## Konteks

Pelajaran FILTER di web MVP berupa satu halaman Markdown panjang dengan satu lembar mini, lalu latihan unggah `.xlsx`. Pemilik proyek ingin gaya belajar seperti Brilliant: langsung mencoba, langkah kecil, umpan balik instan, dan setiap langkah dianimasikan. Excel adalah keterampilan praktik, jadi format ini cocok. Namun latihan di Excel sungguhan tetap penting (ADR 0002), karena simulasi di browser tidak mencakup semua fitur Excel 365.

## Keputusan

1. Setiap pelajaran ditulis sebagai **rangkaian kartu** di `kartu.yaml`, menggantikan `pelajaran.md`. Jenis kartu: `teks`, `langkah` (animasi bertahap), `pilihan`, `ketik` (termasuk "perbaiki rumus" lewat rumus awal), dan `susun` (menyusun rumus dari potongan).
2. Kartu dinilai **langsung di browser** oleh mesin rumus milik sendiri (`app/static/mesin-rumus.js`). Mesin cukup mendukung fungsi yang diajarkan dan bisa ditambah per pelajaran. Jawaban acuan setiap kartu divalidasi otomatis di tes (Node).
3. **Animasi adalah bagian dari format**: perpindahan kartu, umpan balik benar/salah, hasil spill yang muncul bertahap, serta kartu `langkah` yang memperagakan cara kerja rumus (sorot rentang, nilai TRUE/FALSE per sel, baris terpilih, hasil tumpah). Semua animasi menghormati `prefers-reduced-motion`.
4. Setiap pelajaran **ditutup proyek di Excel asli**, memakai alur unduh–kerjakan–unggah dan penilai dari ADR 0002/0003. Pelajaran dianggap selesai bila semua soal proyek lulus; kemajuan kartu dicatat terpisah.
5. Kartu dirender di server (semua isi teks ada di HTML, baik untuk SEO dan tanpa JavaScript), lalu JavaScript mengubahnya menjadi pemutar satu kartu per layar.

## Pilihan lain yang ditimbang

- **Tetap Markdown + lembar mini**: murah, tetapi pasif dan sama dengan blog tutorial biasa.
- **Pustaka spreadsheet siap pakai (mis. HyperFormula)**: cakupan fungsi umum lebih luas, tetapi dukungan dynamic array dan fungsi 365 terbaru belum pasti, ukurannya besar, dan lisensinya perlu dicek. Mesin sendiri lebih kecil dan bisa menjelaskan error dalam bahasa Indonesia.
- **Hanya latihan di browser tanpa Excel asli**: lebih mulus, tetapi tidak membuktikan pengguna bisa memakai Excel sungguhan, dan tidak bisa mencakup Power Query atau Python in Excel.
- **Video animasi**: menarik, tetapi pasif dan mahal diperbarui.

## Akibat

- Biaya pembuatan konten per pelajaran naik. Diimbangi format YAML yang ringkas dan validasi otomatis.
- Mesin rumus menjadi komponen inti yang harus diuji. Tes membandingkan hasilnya dengan kunci jawaban proyek yang dihitung di Python.
- `prototype/` dibekukan; versi mesin yang dipakai dan dikembangkan ada di `app/static/`.
- Topik yang tidak bisa disimulasikan (Power Query, Python in Excel) memakai kartu `teks`/`pilihan` dengan gambar, dan praktiknya lewat proyek Excel asli.
