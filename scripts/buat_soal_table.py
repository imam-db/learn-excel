"""Membuat file soal dan kunci penilaian untuk pelajaran Table & structured references.

Jalankan dari akar repo:
    python scripts/buat_soal_table.py [--bahasa en|id|semua]

Hasil:
    content/modul-fondasi-365/01-table/<bahasa>/soal.xlsx  (diunduh pengguna)
    content/modul-fondasi-365/01-table/<bahasa>/kunci.yaml (aturan penilaian, TIDAK dibagikan)

Data di lembar Data adalah Excel Table sungguhan bernama "Penjualan", jadi rumus seperti
=SUM(Penjualan[Qty]) langsung berjalan. Semua soal mewajibkan rujukan berstruktur ("[]").
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soal_umum import jalankan  # noqa: E402

TABEL = "Penjualan"
HEADER = ["Faktur", "Kota", "Produk", "Qty", "Harga"]
DATA = [
    ["F-001", "Bandung", "Kopi Arabika", 12, 85000],
    ["F-002", "Jakarta", "Teh Hijau", 30, 25000],
    ["F-003", "Surabaya", "Kopi Robusta", 18, 70000],
    ["F-004", "Bandung", "Gula Aren", 25, 30000],
    ["F-005", "Jakarta", "Kopi Arabika", 8, 85000],
    ["F-006", "Medan", "Kopi Robusta", 15, 70000],
    ["F-007", "Surabaya", "Teh Hijau", 40, 25000],
    ["F-008", "Bandung", "Kopi Robusta", 10, 70000],
    ["F-009", "Medan", "Gula Aren", 20, 30000],
    ["F-010", "Jakarta", "Gula Aren", 22, 30000],
]

SOAL = [
    {
        "lembar": "Soal1",
        "judul": "Soal 1 — Total qty",
        "tugas": "Hitung total Qty seluruh penjualan dengan rujukan tabel (bukan alamat sel seperti D2:D11).",
        "petunjuk": "Nama tabel, lalu nama kolom dalam kurung siku: SUM(Penjualan[Qty]).",
        "header": ["Total qty"],
        "kolom_angka": [],
        "hasil": [[sum(r[3] for r in DATA)]],
        "urutan_penting": True,
        "wajib_fungsi": ["[]", "SUM"],
        "pesan_lulus": "Rumus ini tetap benar walau Table bertambah ratusan baris.",
    },
    {
        "lembar": "Soal2",
        "judul": "Soal 2 — Nilai tiap transaksi",
        "tugas": "Tampilkan nilai tiap transaksi (Qty × Harga) untuk semua baris dengan satu rumus.",
        "petunjuk": "Kalikan dua kolom tabel: Penjualan[Qty]*Penjualan[Harga]. Hasilnya tumpah sebanyak baris Table.",
        "header": ["Nilai"],
        "kolom_angka": [1],
        "hasil": [[r[3] * r[4]] for r in DATA],
        "urutan_penting": True,
        "wajib_fungsi": ["[]"],
        "pesan_lulus": "Tambah baris di Table, hasil ini ikut memanjang.",
    },
    {
        "lembar": "Soal3",
        "judul": "Soal 3 — Transaksi Jakarta",
        "tugas": "Tampilkan semua transaksi kota Jakarta (semua kolom).",
        "petunjuk": "FILTER seluruh Table: FILTER(Penjualan; Penjualan[Kota]=\"Jakarta\"). Nama tabel saja berarti seluruh isinya.",
        "header": HEADER,
        "kolom_angka": [5],
        "hasil": [r for r in DATA if r[1] == "Jakarta"],
        "urutan_penting": False,
        "wajib_fungsi": ["[]", "FILTER"],
        "pesan_lulus": "Rumus yang mudah dibaca: siapa pun langsung paham maksudnya.",
    },
    {
        "lembar": "Soal4",
        "judul": "Soal 4 — Daftar kota A ke Z",
        "tugas": "Tampilkan daftar kota tanpa dobel, urut A ke Z, dari kolom Kota di Table.",
        "petunjuk": "SORT(UNIQUE(Penjualan[Kota])).",
        "header": ["Kota"],
        "kolom_angka": [],
        "hasil": [[k] for k in sorted({r[1] for r in DATA})],
        "urutan_penting": True,
        "wajib_fungsi": ["[]", "UNIQUE"],
        "pesan_lulus": "Kota baru di Table langsung masuk daftar ini.",
    },
]

# ---------- versi Inggris (docs/specs/i18n.md): kasus global, USD ----------
TABEL_EN = "Sales"
HEADER_EN = ["Invoice", "City", "Product", "Qty", "Price"]
DATA_EN = [
    ["INV-001", "Boston", "Arabica Coffee", 12, 17],
    ["INV-002", "Chicago", "Green Tea", 30, 5],
    ["INV-003", "Denver", "Robusta Coffee", 18, 14],
    ["INV-004", "Boston", "Palm Sugar", 25, 6],
    ["INV-005", "Chicago", "Arabica Coffee", 8, 17],
    ["INV-006", "Austin", "Robusta Coffee", 15, 14],
    ["INV-007", "Denver", "Green Tea", 40, 5],
    ["INV-008", "Boston", "Robusta Coffee", 10, 14],
    ["INV-009", "Austin", "Palm Sugar", 20, 6],
    ["INV-010", "Chicago", "Palm Sugar", 22, 6],
]

SOAL_EN = [
    {
        "lembar": "Task1",
        "judul": "Task 1 — Total quantity",
        "tugas": "Calculate the total Qty of all sales with a table reference (not a cell address like D2:D11).",
        "petunjuk": "Table name, then the column name in square brackets: SUM(Sales[Qty]).",
        "header": ["Total qty"],
        "kolom_angka": [],
        "hasil": [[sum(r[3] for r in DATA_EN)]],
        "urutan_penting": True,
        "wajib_fungsi": ["[]", "SUM"],
        "pesan_lulus": "This formula stays correct even when the Table grows by hundreds of rows.",
    },
    {
        "lembar": "Task2",
        "judul": "Task 2 — Value of each sale",
        "tugas": "Show the value of each sale (Qty × Price) for every row with one formula.",
        "petunjuk": "Multiply two table columns: Sales[Qty]*Sales[Price]. The result spills as many rows as the Table has.",
        "header": ["Value"],
        "kolom_angka": [1],
        "hasil": [[r[3] * r[4]] for r in DATA_EN],
        "urutan_penting": True,
        "wajib_fungsi": ["[]"],
        "pesan_lulus": "Add a row to the Table and this result grows with it.",
    },
    {
        "lembar": "Task3",
        "judul": "Task 3 — Chicago sales",
        "tugas": "Show every sale from Chicago (all columns).",
        "petunjuk": "FILTER the whole Table: FILTER(Sales, Sales[City]=\"Chicago\"). The table name on its own means all of its data.",
        "header": HEADER_EN,
        "kolom_angka": [5],
        "hasil": [r for r in DATA_EN if r[1] == "Chicago"],
        "urutan_penting": False,
        "wajib_fungsi": ["[]", "FILTER"],
        "pesan_lulus": "A formula anyone can read at a glance.",
    },
    {
        "lembar": "Task4",
        "judul": "Task 4 — Cities from A to Z",
        "tugas": "List the cities with no duplicates, sorted A to Z, from the City column of the Table.",
        "petunjuk": "SORT(UNIQUE(Sales[City])).",
        "header": ["City"],
        "kolom_angka": [],
        "hasil": [[k] for k in sorted({r[1] for r in DATA_EN})],
        "urutan_penting": True,
        "wajib_fungsi": ["[]", "UNIQUE"],
        "pesan_lulus": "A new city in the Table joins this list straight away.",
    },
]

assert sum(r[3] * r[4] for r in DATA_EN) == 1694  # dipakai di kartu "Build the formula"

if __name__ == "__main__":
    jalankan(
        "modul-fondasi-365/01-table",
        id_pelajaran="fondasi-365-01-table",
        skrip="scripts/buat_soal_table.py",
        id=dict(
            judul="Table & structured references",
            modul_label="Modul 1 · Fondasi 365 · Pelajaran 1",
            header=HEADER,
            data=DATA,
            kolom_angka=[5],
            lebar_kolom=[10, 12, 15, 8, 11],
            soal=SOAL,
            contoh="Jumlah baris data di Table:   =ROWS(Penjualan)",
            tabel=TABEL,
        ),
        en=dict(
            judul="Table & structured references",
            modul_label="Module 1 · Foundations 365 · Lesson 1",
            header=HEADER_EN,
            data=DATA_EN,
            kolom_angka=[5],
            lebar_kolom=[10, 12, 16, 8, 11],
            soal=SOAL_EN,
            contoh="Number of data rows in the Table:   =ROWS(Sales)",
            tabel=TABEL_EN,
        ),
    )
