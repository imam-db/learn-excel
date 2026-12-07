# DESIGN.md — Peta Jalur Komuter

Sistem desain web Belajar Excel 365 (nama kerja). Keputusan dan alasannya: [ADR 0008](docs/adr/0008-identitas-visual-peta-jalur-komuter.md). Konteks produk: [PRODUCT.md](PRODUCT.md). Implementasi: [app/static/gaya.css](app/static/gaya.css).

## Gagasan

Kurikulum digambar sebagai **jaringan jalur kereta komuter**:

| Dunia nyata | Di produk |
| --- | --- |
| Jalur berwarna | Modul (Fondasi 365, Dynamic arrays, Migrasi ke 365) |
| Stasiun | Pelajaran |
| Kereta yang sudah lewat | Progres (stasiun terisi = lulus) |
| Papan stasiun gelap | Header situs dan bilah navigasi |
| Peta jalur vertikal di peron | Sidebar dan halaman progres |

Bahasa rambu memimpin di **navigasi**. Di **kartu pelajaran dan lembar mini** ia mundur, karena di sana rumus yang memimpin.

## Token

| Token | Nilai | Pakai untuk |
| --- | --- | --- |
| `--kertas` | `#ffffff` | Latar utama |
| `--peron` | `#f1f3f6` | Latar sekunder, footer |
| `--tinta` | `#15171c` | Teks, papan stasiun, tombol utama |
| `--redup` | `#565c68` | Teks sekunder (6,6:1 di kertas) |
| `--garis` / `--garis-2` | `#d5d9e0` / `#b9bfc9` | Garis tipis, batas |
| `--j1` | `#d9481f` vermilion | Jalur 1: Fondasi 365 |
| `--j2` | `#0b7f81` teal | Jalur 2: Dynamic arrays |
| `--j3` | `#e9a100` kuning peron | Jalur 3: Migrasi ke 365 (teks di atasnya: tinta, bukan putih) |
| `--jalur` | salah satu `--jN` | Warna jalur aktif; diset oleh kelas `.jalur-N` |
| `--ok` / `--bad` / `--amber` / `--spill` | hijau / merah / cokelat-kuning / biru | Status penilaian dan sel lembar mini |
| `--r` | `3px` | Radius umum (tombol, lencana, input) |
| `--sans` | Overpass (variabel, self-hosted) | Semua teks |
| `--mono` | Overpass Mono (variabel, self-hosted) | Rumus, alamat sel, angka tabel |
| `--keluar` | `cubic-bezier(.16,1,.3,1)` | Semua transisi |

Nomor jalur modul dihitung di `app/konten.py`: `(nomor_modul - 1) % 3 + 1`. Modul ke-4 dan seterusnya mengulang warna; tambah `--j4` bila modul bertambah.

## Komponen

- **Lencana jalur** (`.lencana-jalur`): pil berwarna jalur dengan titik stasiun di kiri. Dipakai untuk nama modul.
- **Peta jaringan** (`.peta`, `ol.lintas`): beranda. Horizontal di desktop, vertikal di bawah 700px. Penanda "Mulai di sini" / "Anda di sini".
- **Peta strip** (`ol.strip`): sidebar, halaman Belajar, Progres. Garis vertikal warna jalur, stasiun berupa cincin.
- **Bar kemajuan kartu** (`.pm-bar`): stasiun di sepanjang garis; stasiun kini lebih besar.
- **Kartu** (`.kartu`): garis atas 6px warna jalur, sudut persegi. Judul di kiri, jenis kartu (`.k-jenis`) di kanan.
- **Langkah proyek** (`ol.langkah-proyek`): tiga stasiun di satu garis.
- **Tabel tarif** (`.tarif`): halaman Pro, kolom Pro diberi latar peron.
- **Tanda status** (`.ico`, `.tanda`): digambar dengan CSS, bukan glyph unicode. Bulat penuh = lulus, cincin = belum, cincin dicoret merah = salah. Selalu disertai teks `.sr` untuk pembaca layar.

## Aturan

- Garis tebal (4–6px) di tepi blok selalu dengan **sudut persegi**; radius hanya untuk elemen tanpa garis aksen.
- Tidak ada eyebrow (label kecil huruf kapital di atas judul), tidak ada ikon emoji atau glyph unicode. Panah memakai SVG inline 18×18, stroke 2,4.
- Font di-host sendiri (`app/static/font/`) karena CSP hanya mengizinkan `'self'`.
- Tidak memakai logo, warna hijau Excel, atau pola tampilan Microsoft. Footer selalu menyebut "Tidak berafiliasi dengan Microsoft".
- Kontras teks minimal WCAG 2.2 AA. Fokus keyboard memakai outline 3px warna tinta.
- Di bawah 600px tombol boleh membungkus teks; tombol di `.actions` selebar layar.

## Berkas pendukung

- `app/static/font/OFL.txt`: lisensi Overpass.
- `.impeccable/decision/arah-visual.json`: catatan pilihan arah visual.
- Kontrak arah visual: komentar HTML pertama di `<body>` pada `app/templates/base.html`.
