# 0003. Penilai ditulis dengan Python + openpyxl

- Status: Diterima
- Tanggal: 2026-12-05

## Konteks

ADR 0002 menetapkan penilaian lewat unggah `.xlsx`. Spesifikasi MVP masih menyisakan pertanyaan apakah penilai ditulis dengan Python atau JavaScript. Penilai harus membaca teks rumus dan nilai tersimpan, serta mengenali rumus dynamic array (`<f t="array" ref="…">`) supaya area spill diketahui.

## Keputusan

Penilai ditulis dengan **Python** memakai **openpyxl** (pustaka `grader/`). Kunci dibaca dari `kunci.yaml` (PyYAML). Skrip pembuat soal juga Python, jadi pembuat soal dan penilai memakai satu bahasa.

## Pilihan lain yang ditimbang

- **JavaScript (SheetJS / ExcelJS)**: satu bahasa dengan frontend web dan bisa jalan di fungsi serverless JS. Tetapi edisi gratis SheetJS terbatas untuk metadata rumus array, dan skrip soal sudah ditulis dengan Python.
- **Menghitung ulang dengan LibreOffice**: tidak perlu, karena Excel sudah menyimpan hasilnya. LibreOffice juga tidak mendukung semua fungsi 365.

## Akibat

- Penilai berjalan sebagai layanan Python kecil (mis. FastAPI) di belakang web; frontend boleh memakai bahasa lain.
- openpyxl membaca `ArrayFormula.ref` untuk area spill. Bila atribut itu tidak ada, penilai memindai area dari sel jangkar.
- Tes saat ini memakai file tiruan yang meniru XML Excel 365. File asli dari Excel desktop dan Excel for the web tetap wajib ditambahkan ke `tests/fixtures/`.
