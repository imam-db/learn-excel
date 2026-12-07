# 0008. Identitas visual "Peta Jalur Komuter" dengan font Overpass yang di-host sendiri

- Status: Diterima
- Tanggal: 2026-12-07

## Konteks

Tampilan web MVP masih generik: kartu putih dengan bayangan, aksen hijau, label huruf kapital di atas judul, ikon glyph (✓, ▶, 🎉). Tampilan seperti ini terasa seperti templat buatan AI dan tidak membedakan produk. Hijau juga terlalu dekat dengan warna Excel, padahal produk tidak boleh terkesan resmi dari Microsoft.

Kurikulum sudah punya struktur yang jelas: modul berisi pelajaran berurutan, dan progres bisa dihitung per pelajaran. Struktur ini cocok digambar sebagai peta.

## Keputusan

- Tampilan diganti total dengan dunia visual **Peta Jalur Komuter**. Modul menjadi jalur berwarna (vermilion, teal, kuning peron), pelajaran menjadi stasiun, progres menjadi stasiun yang sudah dilewati. Header berupa papan stasiun gelap.
- Huruf memakai **Overpass** dan **Overpass Mono** (lisensi SIL OFL 1.1), di-host sendiri di `app/static/font/` sebagai woff2 variabel.
- Token, komponen, dan aturannya dicatat di [DESIGN.md](../../DESIGN.md) dan diterapkan di `app/static/gaya.css`.

## Pilihan lain yang ditimbang

- **Merapikan tampilan lama**: lebih cepat, tetapi kesan templat tetap ada.
- **Arah visual lain** (lembar kerja/kertas grafik, papan tulis kelas): lembar kerja terlalu dekat dengan tampilan Excel sendiri; papan tulis kurang cocok untuk navigasi kurikulum.
- **Google Fonts lewat CDN**: lebih mudah, tetapi melanggar CSP `'self'` yang dipasang saat persiapan deploy dan mengirim data pengunjung ke pihak ketiga.
- **Font sistem saja**: tanpa berkas tambahan, tetapi karakter visual hilang dan berbeda antar perangkat.

## Akibat

- Nama kelas yang dipakai JavaScript (`kartu.js`, mesin rumus) tetap; alias token lama (`--bg`, `--ink`, `--accent`, ...) dipertahankan supaya gaya lama yang tersisa tidak rusak.
- Setiap modul baru otomatis mendapat warna jalur dari urutannya (`app/konten.py`). Lebih dari tiga modul akan mengulang warna sampai `--j4` dan seterusnya ditambahkan.
- Ukuran unduhan bertambah sekitar 61 KB untuk dua berkas font (di-cache browser).
- Lisensi font disimpan di `app/static/font/OFL.txt` dan harus ikut bila font diganti versi.
- Nama "Belajar Excel 365" masih nama kerja; bila merek resmi dibuat, logo SVG di header diganti tanpa mengubah sistem jalur.
