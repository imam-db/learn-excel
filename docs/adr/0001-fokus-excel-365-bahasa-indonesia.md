# 0001. Fokus khusus Excel 365, berbahasa Indonesia, berbasis latihan

- Status: Digantikan oleh 0011
- Tanggal: 2026-12-05

## Konteks

Pasar kursus Excel sudah ramai (platform global, YouTube, platform lokal). Hampir semuanya versi-netral, berbasis video, dan materi fitur Excel 365 tercecer serta kebanyakan berbahasa Inggris. Pemilik proyek ingin platform yang terkhusus untuk Excel 365.

## Keputusan

1. Seluruh materi mengajarkan **cara kerja Excel 365** (dynamic arrays, XLOOKUP, LET/LAMBDA, Power Query, dst.). Cara lama hanya muncul di modul "Migrasi ke 365".
2. Bahasa utama **Indonesia**, dengan kasus kerja Indonesia.
3. Format belajar **berbasis latihan yang dinilai otomatis**, video hanya pendukung.

## Pilihan lain yang ditimbang

- **Excel umum (semua versi)** — pasar lebih luas, tetapi tidak ada pembeda dari pesaing dan materi harus mengakomodasi fitur yang tidak ada di versi lama.
- **Kursus video** — cepat dibuat, tetapi pasif dan sama dengan pesaing.
- **Bahasa Inggris** — pasar global, tetapi bersaing langsung dengan pemain besar.

## Akibat

- Pengguna Excel 2016/2019 tanpa langganan diarahkan ke Excel for the web (gratis dengan akun Microsoft).
- Materi harus ditinjau berkala karena fitur 365 terus bertambah; tiap pelajaran mencantumkan tanggal tinjau dan prasyarat versi.
- Perlu mekanisme penilaian otomatis sejak MVP (lihat ADR 0002).
