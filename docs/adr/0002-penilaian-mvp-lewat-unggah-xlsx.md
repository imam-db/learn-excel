# 0002. Penilaian latihan MVP lewat unggah file .xlsx

- Status: Diterima
- Tanggal: 2026-12-05

## Konteks

Pembeda utama platform adalah latihan yang dinilai otomatis (ADR 0001). Latihan harus mendukung fitur khas Excel 365 seperti dynamic arrays, yang belum tentu didukung mesin rumus di luar Excel.

## Keputusan

Untuk MVP, pengguna **mengunduh file soal, mengerjakannya di Excel 365 atau Excel for the web, lalu mengunggahnya**. Server membaca nilai tersimpan dan teks rumus di file, lalu menilainya dengan aturan per soal. Kelulusan ditentukan oleh **hasil**; pemeriksaan rumus hanya memberi petunjuk kecuali soal mensyaratkannya. File unggahan dihapus setelah dinilai.

## Pilihan lain yang ditimbang

- **Spreadsheet di browser (mis. HyperFormula)** — pengalaman paling mulus, tetapi banyak fungsi 365 belum didukung, dan lisensi untuk penggunaan komersial perlu dicek. Bisa dipakai nanti untuk latihan dasar.
- **Office Add-in (Office.js)** — panel pelajaran berjalan di dalam Excel 365 pengguna dan memeriksa workbook langsung; paling akurat dan jadi pembeda terkuat, tetapi pembangunan dan distribusinya lebih berat. Direncanakan untuk tahap 2.
- **Embed Excel for the web** — memerlukan integrasi akun Microsoft/OneDrive yang lebih rumit untuk MVP.

## Akibat

- Murah dan akurat 100% terhadap Excel 365 karena hasil dihitung oleh Excel sendiri.
- Ada gesekan (unduh–kerjakan–unggah); diukur lewat metrik aktivasi. Bila terlalu tinggi, percepat Office Add-in.
- Perlu tes penilai dengan file dari Excel desktop dan Excel for the web, serta pengamanan unggahan (ukuran, tipe file, zip bomb, tanpa makro).
