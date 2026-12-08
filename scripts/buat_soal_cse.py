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

# ---------- versi Inggris (docs/specs/i18n.md): kasus global, USD ----------
HEADER_EN = ["Rep", "Region", "Qty", "Price"]
DATA_EN = [
    ["Alex", "Northeast", 12, 15],
    ["Ben", "Midwest", 8, 20],
    ["Sara", "Northeast", 15, 12],
    ["Tom", "West", 5, 30],
    ["Alex", "West", 10, 15],
    ["Ben", "Northeast", 7, 20],
    ["Sara", "Midwest", 20, 12],
    ["Tom", "Midwest", 9, 30],
    ["Alex", "Midwest", 6, 15],
    ["Sara", "West", 11, 12],
]

SOAL_EN = [
    {
        "lembar": "Task1",
        "judul": "Task 1 — Total sales",
        "tugas": "Old formula: {=SUM(Data!C2:C11*Data!D2:D11)}, entered with Ctrl+Shift+Enter. Rewrite it the Excel 365 way: type the formula without { } and just press Enter.",
        "petunjuk": "You don't type the curly braces. Just =SUM(Data!C2:C11*Data!D2:D11) and Enter.",
        "header": ["Total sales"],
        "kolom_angka": [1],
        "hasil": [[sum(nilai(r) for r in DATA_EN)]],
        "urutan_penting": True,
        "wajib_fungsi": ["SUM"],
        "pesan_lulus": "In Excel 365, every formula can calculate arrays without Ctrl+Shift+Enter.",
    },
    {
        "lembar": "Task2",
        "judul": "Task 2 — Largest Midwest order",
        "tugas": "Old formula: {=MAX(IF(Data!B2:B11=\"Midwest\",Data!C2:C11*Data!D2:D11))}. Rewrite it with FILTER: the largest order value (Qty × Price) in the Midwest.",
        "petunjuk": "Filter the values first, then take the maximum: MAX(FILTER(Data!C2:C11*Data!D2:D11,Data!B2:B11=\"Midwest\")).",
        "header": ["Largest"],
        "kolom_angka": [1],
        "hasil": [[max(nilai(r) for r in DATA_EN if r[1] == "Midwest")]],
        "urutan_penting": True,
        "wajib_fungsi": ["MAX", "FILTER"],
        "pesan_lulus": "MAX(IF(...)) without Ctrl+Shift+Enter, and easier to read.",
    },
    {
        "lembar": "Task3",
        "judul": "Task 3 — Number of reps",
        "tugas": "Old formula: {=SUM(1/COUNTIF(Data!A2:A11,Data!A2:A11))} counts how many different reps there are. Rewrite it with UNIQUE.",
        "petunjuk": "Get the unique list, then count its rows: ROWS(UNIQUE(Data!A2:A11)).",
        "header": ["Reps"],
        "kolom_angka": [],
        "hasil": [[len({r[0] for r in DATA_EN})]],
        "urutan_penting": True,
        "wajib_fungsi": ["UNIQUE"],
        "pesan_lulus": "Anyone who reads this formula understands it right away.",
    },
    {
        "lembar": "Task4",
        "judul": "Task 4 — West orders",
        "tugas": "Old formula: =IFERROR(INDEX(Data!A$2:A$11,SMALL(IF(Data!$B$2:$B$11=\"West\",ROW(Data!$B$2:$B$11)-1),ROW(1:1))),\"\") with Ctrl+Shift+Enter, then copied right and down. Replace it with ONE formula that shows every West order (all columns).",
        "petunjuk": "FILTER(Data!A2:D11,Data!B2:B11=\"West\"). The result spills by itself, no copying.",
        "header": HEADER_EN,
        "kolom_angka": [4],
        "hasil": [r for r in DATA_EN if r[1] == "West"],
        "urutan_penting": False,
        "wajib_fungsi": ["FILTER"],
        "pesan_lulus": "One short formula replaces dozens of copies of a long one.",
    },
]

assert SOAL_EN[0]["hasil"] == [[1692]] and SOAL_EN[1]["hasil"] == [[270]]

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
        en=dict(
            judul="CSE formulas → dynamic arrays",
            modul_label="Module 3 · Migrating to 365 · Lesson 2",
            header=HEADER_EN,
            data=DATA_EN,
            kolom_angka=[4],
            lebar_kolom=[9, 13, 7, 9],
            soal=SOAL_EN,
            contoh="Total qty:   =SUM(Data!C2:C11)",
        ),
    )
