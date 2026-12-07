# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Pekerja kantor Indonesia yang sudah memakai Microsoft 365 di pekerjaan, tetapi masih bekerja dengan cara Excel lama (VLOOKUP, rumus Ctrl+Shift+Enter, salin-tempel manual). Persona utama:
- staf admin/kantor;
- keuangan/akuntansi;
- analis data pemula;
- HR;
- mahasiswa dan pencari kerja.

Mereka belajar di sela pekerjaan, sering dari laptop kantor dengan Excel terbuka di jendela lain. Sebagian membuka dari ponsel untuk membaca pelajaran, lalu mengerjakan proyek di laptop. Bahasa: Indonesia.

## Product Purpose

Tempat termudah bagi pekerja Indonesia untuk menguasai cara kerja Excel 365 yang modern lewat latihan singkat yang dinilai otomatis, dengan kasus kerja Indonesia. Berhasil berarti pengguna menyelesaikan pelajaran, lalu jawabannya di Excel asli dinilai lulus.

## Positioning

Satu-satunya platform berbahasa Indonesia yang fokus Excel 365 dengan latihan yang dinilai otomatis.
- Pelajarannya berupa kartu interaktif dengan lembar mini yang benar-benar menghitung rumus di browser.
- Proyeknya dikerjakan di Excel asli lalu diunggah untuk diperiksa, baik hasilnya maupun fungsi yang dipakai.
- Cara lama hanya diajarkan di modul "Migrasi ke 365".

## Operating Context

- **Alur:** kurikulum (modul → pelajaran) → kartu pelajaran (penjelasan, animasi, lembar mini, kuis, rumus yang diketik) → unduh soal .xlsx → kerjakan di Excel 365 desktop atau Excel for the web → unggah → hasil per soal dengan pesan perbaikan.
- **Halaman lain:** referensi 37 fungsi 365, progres pengguna, daftar tunggu Pro, halaman admin (metrik, laporan nilai salah).
- **Masuk:** magic link lewat email, tanpa kata sandi.

## Capabilities and Constraints

- Server-rendered: FastAPI + Jinja2, JavaScript biasa tanpa framework, satu CSS (`app/static/gaya.css`).
- Mesin rumus di browser (`app/static/mesin-rumus.js`) dan lembar mini (`lembar-mini.js`) harus tetap berfungsi.
- Halaman harus bisa dibaca tanpa JavaScript, kecuali kartu interaktif.
- CSP hanya mengizinkan sumber dari situs sendiri. Font dan aset harus di-host sendiri, tanpa CDN.
- Nama produk masih nama kerja, "Belajar Excel 365"; logo dan warna resmi belum ada.

## Brand Commitments

- Tidak boleh memakai logo, warna khas, atau tampilan Microsoft/Excel, dan produk tidak boleh terkesan resmi dari Microsoft.
- Suara: bahasa Indonesia yang lugas dan ramah seperti rekan kerja senior. Hindari jargon tanpa penjelasan, dan hindari hype.

## Evidence on Hand

- 12 pelajaran lengkap: kartu di `content/**/kartu.yaml`, soal `.xlsx`, kunci penilaian.
- 37 entri referensi fungsi.
- Penilai yang diuji dengan file Excel 365 asli.

Belum ada: testimoni, jumlah pengguna, logo, harga Pro final. Jangan dikarang.

## Product Principles

1. **Praktik dulu, bukan menonton.** Setiap layar mengarah ke mengetik rumus atau mengerjakan file.
2. **Cara 365 sebagai standar.** Cara lama ditampilkan hanya sebagai pembanding di modul migrasi.
3. **Umpan balik yang menjelaskan.** Pesan salah memberi tahu apa yang perlu diubah, bukan sekadar "salah".
4. **Konteks kerja Indonesia.** Data, nama, dan kasus diambil dari kantor, toko, dan UMKM Indonesia.

## Accessibility & Inclusion

Target WCAG 2.2 AA: kontras teks, fokus keyboard yang terlihat, dan `prefers-reduced-motion` untuk animasi kartu. Banyak pengguna memakai laptop kantor berlayar kecil (1366×768) dan ponsel kelas menengah.
