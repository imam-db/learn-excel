# 0015. Tanggal disimpan sebagai nomor seri Excel; tampilan diatur terpisah

- Status: Diterima (2026-12-11)
- Tanggal: 2026-12-09

## Konteks

Modul "Tanggal & waktu" ([spesifikasi](../specs/modul-tanggal.md)) adalah modul pertama yang datanya berisi tanggal dan jam. Sampai sekarang tidak ada bagian sistem yang mengenal tanggal:

- **Mesin rumus** (`app/static/mesin-rumus.js`) hanya mengenal angka, teks, boolean, dan kode error.
- **Data kartu** (`kartu.yaml`): YAML membaca `2026-01-15` sebagai objek `date`. Objek itu tidak bisa dikirim lewat `tojson` ke halaman, dan tidak sama dengan nilai yang dibaca openpyxl dari `soal.xlsx` (`datetime`).
- **Penilai** (`grader/penilai.py`): openpyxl mengembalikan `datetime` untuk sel berformat tanggal dan angka biasa untuk sel tanpa format. Dua jawaban yang di Excel sama persis (45672 dan 15/01/2026) saat ini dianggap berbeda.

Di Excel, tanggal adalah angka: jumlah hari sejak 30-12-1899 (sistem 1900), dan jam adalah pecahan hari. Format sel hanya mengubah tampilan.

## Keputusan

1. **Nilai = nomor seri Excel di semua lapisan.** Tanggal adalah angka bulat (sistem 1900; seri 1 = 1-1-1900, seri 60 = 29-2-1900 fiktif dipertahankan seperti Excel), jam adalah pecahan hari. Mesin rumus menghitung dengan angka biasa; tidak ada tipe nilai baru.
2. **Tampilan dipisah dari nilai.**
   - Data: `kartu.yaml` boleh menulis tanggal ISO (`2026-01-15`) dan jam (`"08:30"`). Saat dimuat (`app/konten.py`), nilainya diubah ke nomor seri dan format tiap kolom dicatat di kunci baru `format` (`tanggal`, `jam`, `tanggal_jam`), mis. `format: {B: tanggal}`.
   - Hasil rumus: mesin menebak format tampilan untuk **seluruh** hasil tumpah, mengikuti aturan format otomatis Excel: fungsi luar yang menghasilkan tanggal (DATE, EDATE, EOMONTH, WORKDAY, TODAY, …) atau operasi `+`/`-`/MIN/MAX/SORT/FILTER/… yang rujukan pertamanya berformat tanggal.
3. **Penilai membandingkan nomor seri.** `datetime`/`date`/`time` dari openpyxl diubah ke nomor seri sebelum dibandingkan. Jawaban yang benar lolos apa pun format selnya.
4. **Kunci jawaban menulis tanggal sebagai ISO** (`2026-01-31`, jam `"17:30"`) supaya terbaca orang. Penilai dan tes mengubahnya ke nomor seri.
5. **TODAY() dan NOW() tidak dipakai di soal yang dinilai**, karena hasilnya berubah setiap hari. Soal memakai sel "Tanggal laporan" tetap di lembar Data. Di kartu, TODAY boleh dicontohkan.

## Pilihan lain yang ditimbang

- **Tipe nilai tanggal tersendiri di mesin** (objek `{tanggal: …}`). Tampilan lebih mudah, tetapi setiap fungsi yang berhitung (`num`, `compare`, SUM, SORT, …) harus mengenal tipe baru, dan perilakunya menyimpang dari Excel (di Excel, `=A2+1` dan `=SUM(A2:A3)` atas tanggal itu sah).
- **Tanggal sebagai teks ISO di mana-mana.** Mudah dibaca, tetapi selisih hari, EOMONTH, dan pengurutan harus selalu mengubah teks; tidak sesuai dengan cara Excel bekerja dan dengan isi pelajaran (bahwa tanggal adalah angka).
- **Format per sel ikut tiap fungsi** (matriks format sejajar `d`). Lebih presisi untuk HSTACK kolom campuran, tetapi seluruh fungsi array harus ikut menyalin matriks itu. Excel sendiri memberi satu format untuk seluruh hasil tumpah, jadi presisi itu tidak dibutuhkan.

## Akibat

- Positif: hitungan tanggal di mesin sama dengan Excel tanpa kasus khusus; penilai adil terhadap format sel; pelajaran bisa menunjukkan "tanggal adalah angka" secara nyata.
- Negatif: tampilan hasil di lembar latihan bergantung pada tebakan format; untuk rumus yang tidak tertebak, angka seri yang tampil. Kartu harus menyebut ini bila relevan.
- Perlu dikerjakan: konversi di `app/konten.py`, `scripts/soal_umum.py` (tulis tanggal dengan format sel), `grader/penilai.py` (`_norm`), `tests/test_kartu.py` (bandingkan data kartu dengan `soal.xlsx` dalam nomor seri), mesin rumus (fungsi tanggal + tebakan format + tampilan per bahasa).
