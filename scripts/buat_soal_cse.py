"""Membuat file soal dan kunci penilaian untuk pelajaran migrasi rumus CSE → dynamic array.

Jalankan dari akar repo:
    python scripts/buat_soal_cse.py [--bahasa en|id|semua]

Hasil:
    content/modul-migrasi-365/02-cse-ke-dynamic-array/<bahasa>/soal.xlsx  (diunduh pengguna)
    content/modul-migrasi-365/02-cse-ke-dynamic-array/<bahasa>/kunci.yaml (aturan penilaian, TIDAK dibagikan)

Setiap soal memberi rumus array lama (Ctrl+Shift+Enter, ditampilkan dengan { }) yang harus
ditulis ulang dengan cara Excel 365: rumus biasa yang diakhiri Enter, FILTER, UNIQUE.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soal_umum import jalankan  # noqa: E402

HEADER = ["Sales", "Wilayah", "Qty", "Harga"]
DATA = [
    ["Rina", "Jawa Barat", 12, 150000],
    ["Budi", "Jawa Timur", 8, 200000],
    ["Sari", "Jawa Barat", 15, 120000],
    ["Tono", "Bali", 5, 300000],
    ["Rina", "Bali", 10, 150000],
    ["Budi", "Jawa Barat", 7, 200000],
    ["Sari", "Jawa Timur", 20, 120000],
    ["Tono", "Jawa Timur", 9, 300000],
    ["Rina", "Jawa Timur", 6, 150000],
    ["Sari", "Bali", 11, 120000],
]
nilai = lambda r: r[2] * r[3]  # noqa: E731

SOAL = [
    {
        "lembar": "Soal1",
        "judul": "Soal 1 — Total penjualan",
        "tugas": "Rumus lama: {=SUM(Data!C2:C11*Data!D2:D11)}, dimasukkan dengan Ctrl+Shift+Enter. Tulis ulang cara Excel 365: ketik rumusnya tanpa { } dan tekan Enter saja.",
        "petunjuk": "Kurung kurawal tidak diketik. Cukup =SUM(Data!C2:C11*Data!D2:D11) lalu Enter.",
        "header": ["Total penjualan"],
        "kolom_angka": [1],
        "hasil": [[sum(nilai(r) for r in DATA)]],
        "urutan_penting": True,
        "wajib_fungsi": ["SUM"],
        "pesan_lulus": "Di Excel 365, semua rumus bisa menghitung array tanpa Ctrl+Shift+Enter.",
    },
    {
        "lembar": "Soal2",
        "judul": "Soal 2 — Transaksi terbesar Jawa Timur",
        "tugas": "Rumus lama: {=MAX(IF(Data!B2:B11=\"Jawa Timur\";Data!C2:C11*Data!D2:D11))}. Tulis ulang dengan FILTER: nilai transaksi (Qty × Harga) terbesar di Jawa Timur.",
        "petunjuk": "Saring dulu nilainya, lalu ambil maksimumnya: MAX(FILTER(Data!C2:C11*Data!D2:D11;Data!B2:B11=\"Jawa Timur\")).",
        "header": ["Terbesar"],
        "kolom_angka": [1],
        "hasil": [[max(nilai(r) for r in DATA if r[1] == "Jawa Timur")]],
        "urutan_penting": True,
        "wajib_fungsi": ["MAX", "FILTER"],
        "pesan_lulus": "MAX(IF(...)) tanpa Ctrl+Shift+Enter dan lebih mudah dibaca.",
    },
    {
        "lembar": "Soal3",
        "judul": "Soal 3 — Jumlah sales",
        "tugas": "Rumus lama: {=SUM(1/COUNTIF(Data!A2:A11;Data!A2:A11))} menghitung berapa sales yang berbeda. Tulis ulang dengan UNIQUE.",
        "petunjuk": "Ambil daftar unik, lalu hitung barisnya: ROWS(UNIQUE(Data!A2:A11)).",
        "header": ["Jumlah sales"],
        "kolom_angka": [],
        "hasil": [[len({r[0] for r in DATA})]],
        "urutan_penting": True,
        "wajib_fungsi": ["UNIQUE"],
        "pesan_lulus": "Siapa pun yang membaca rumus ini langsung paham maksudnya.",
    },
    {
        "lembar": "Soal4",
        "judul": "Soal 4 — Transaksi Bali",
        "tugas": "Rumus lama: =IFERROR(INDEX(Data!A$2:A$11;SMALL(IF(Data!$B$2:$B$11=\"Bali\";ROW(Data!$B$2:$B$11)-1);ROW(1:1)));\"\") dengan Ctrl+Shift+Enter, lalu disalin ke kanan dan ke bawah. Ganti dengan SATU rumus yang menampilkan semua transaksi Bali (semua kolom).",
        "petunjuk": "FILTER(Data!A2:D11;Data!B2:B11=\"Bali\"). Hasilnya tumpah sendiri, tanpa menyalin rumus.",
        "header": HEADER,
        "kolom_angka": [4],
        "hasil": [r for r in DATA if r[1] == "Bali"],
        "urutan_penting": False,
        "wajib_fungsi": ["FILTER"],
        "pesan_lulus": "Satu rumus pendek menggantikan puluhan salinan rumus panjang.",
    },
]

assert SOAL[0]["hasil"] == [[16920000]]

if __name__ == "__main__":
    jalankan(
        "modul-migrasi-365/02-cse-ke-dynamic-array",
        id_pelajaran="migrasi-365-02-cse-ke-dynamic-array",
        skrip="scripts/buat_soal_cse.py",
        id=dict(
            judul="Rumus CSE → dynamic array",
            modul_label="Modul 3 · Migrasi ke 365 · Pelajaran 2",
            header=HEADER,
            data=DATA,
            kolom_angka=[4],
            lebar_kolom=[9, 13, 7, 11],
            soal=SOAL,
            contoh="Total qty:   =SUM(Data!C2:C11)",
        ),
    )
