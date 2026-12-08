"""Membuat file soal dan kunci penilaian untuk pelajaran migrasi VLOOKUP → XLOOKUP.

Jalankan dari akar repo:
    python scripts/buat_soal_vlookup_xlookup.py [--bahasa en|id|semua]

Hasil:
    content/modul-migrasi-365/01-vlookup-ke-xlookup/<bahasa>/soal.xlsx  (diunduh pengguna)
    content/modul-migrasi-365/01-vlookup-ke-xlookup/<bahasa>/kunci.yaml (aturan penilaian, TIDAK dibagikan)

Setiap soal menunjukkan rumus lama (VLOOKUP, INDEX/MATCH, IFERROR) yang harus diganti XLOOKUP.
Lembar Data: daftar barang toko (A:D, kode TIDAK urut) dan tabel diskon berjenjang (F:G).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soal_umum import jalankan  # noqa: E402

HEADER = ["Kode", "Barang", "Kategori", "Harga", None, "Min belanja", "Diskon %"]
BARANG = [
    ["B-104", "Beras 5 kg", "Sembako", 72000],
    ["B-101", "Minyak goreng 2 L", "Sembako", 38000],
    ["M-203", "Kopi bubuk", "Minuman", 25000],
    ["B-102", "Gula pasir 1 kg", "Sembako", 17000],
    ["M-201", "Teh celup", "Minuman", 9000],
    ["K-301", "Sabun mandi", "Kebersihan", 5000],
    ["M-202", "Susu UHT", "Minuman", 6500],
    ["K-302", "Deterjen 1 kg", "Kebersihan", 22000],
    ["B-103", "Tepung terigu", "Sembako", 13000],
    ["K-303", "Pasta gigi", "Kebersihan", 12000],
]
DISKON = [[0, 0], [100000, 5], [250000, 10], [500000, 15]]
DATA = [b + [None] + (DISKON[i] if i < len(DISKON) else [None, None]) for i, b in enumerate(BARANG)]
cari = {b[0]: b for b in BARANG}


def diskon(belanja):
    return max((d for d in DISKON if d[0] <= belanja), key=lambda d: d[0])[1]


SOAL = [
    {
        "lembar": "Soal1",
        "judul": "Soal 1 — Harga barang",
        "tugas": "Rumus lama: =VLOOKUP(\"B-102\";Data!A2:D11;4;FALSE). Tulis ulang dengan XLOOKUP: tampilkan harga barang B-102.",
        "petunjuk": "Ganti nomor kolom 4 dengan kolomnya langsung: XLOOKUP(\"B-102\";Data!A2:A11;Data!D2:D11).",
        "header": ["Harga"],
        "kolom_angka": [1],
        "hasil": [[cari["B-102"][3]]],
        "urutan_penting": True,
        "wajib_fungsi": ["XLOOKUP"],
        "pesan_lulus": "Tanpa nomor kolom: sisipkan kolom baru di Data, rumus ini tetap benar.",
    },
    {
        "lembar": "Soal2",
        "judul": "Soal 2 — Cari kode dari nama",
        "tugas": "Rumus lama: =INDEX(Data!A2:A11;MATCH(\"Susu UHT\";Data!B2:B11;0)), karena VLOOKUP tidak bisa mengambil kolom di kirinya. Tulis ulang dengan XLOOKUP: tampilkan kode barang Susu UHT.",
        "petunjuk": "Cari di kolom Barang, ambil dari kolom Kode: XLOOKUP(\"Susu UHT\";Data!B2:B11;Data!A2:A11).",
        "header": ["Kode"],
        "kolom_angka": [],
        "hasil": [[next(b[0] for b in BARANG if b[1] == "Susu UHT")]],
        "urutan_penting": True,
        "wajib_fungsi": ["XLOOKUP"],
        "pesan_lulus": "Satu fungsi menggantikan pasangan INDEX/MATCH.",
    },
    {
        "lembar": "Soal3",
        "judul": "Soal 3 — Kode yang belum ada",
        "tugas": "Rumus lama: =IFERROR(VLOOKUP(\"M-299\";Data!A2:D11;2;FALSE);\"Tidak ada\"). Tulis ulang dengan XLOOKUP tanpa IFERROR.",
        "petunjuk": "Pakai argumen keempat XLOOKUP (if_not_found): XLOOKUP(\"M-299\";Data!A2:A11;Data!B2:B11;\"Tidak ada\").",
        "header": ["Barang"],
        "kolom_angka": [],
        "hasil": [["Tidak ada"]],
        "urutan_penting": True,
        "wajib_fungsi": ["XLOOKUP"],
        "pesan_lulus": "if_not_found hanya menangkap \"tidak ketemu\", bukan semua error seperti IFERROR.",
    },
    {
        "lembar": "Soal4",
        "judul": "Soal 4 — Diskon belanja",
        "tugas": "Rumus lama: =VLOOKUP(300000;Data!F2:G5;2;TRUE). Tulis ulang dengan XLOOKUP: tampilkan diskon (%) untuk belanja 300.000.",
        "petunjuk": "TRUE di VLOOKUP berarti pencocokan perkiraan. Di XLOOKUP: match_mode -1 (persis atau lebih kecil): XLOOKUP(300000;Data!F2:F5;Data!G2:G5;;-1).",
        "header": ["Diskon %"],
        "kolom_angka": [1],
        "hasil": [[diskon(300000)]],
        "urutan_penting": True,
        "wajib_fungsi": ["XLOOKUP"],
        "pesan_lulus": "Dengan match_mode -1, tabel diskon tidak wajib diurutkan.",
    },
]

assert diskon(300000) == 10

# ---------- versi Inggris (docs/specs/i18n.md): kasus global, USD ----------
# Huruf kode dipetakan dengan urutan yang sama (B<K<M menjadi B<C<D), supaya jebakan
# pencocokan perkiraan pada kode tidak urut memberi hasil yang sama dengan versi Indonesia.
HEADER_EN = ["Code", "Item", "Category", "Price", None, "Min spend", "Discount %"]
BARANG_EN = [
    ["B-104", "Rice 10 lb", "Basics", 18],
    ["B-101", "Cooking oil 2 qt", "Basics", 9],
    ["D-203", "Ground coffee", "Drinks", 8],
    ["B-102", "Sugar 4 lb", "Basics", 4],
    ["D-201", "Tea bags", "Drinks", 3],
    ["C-301", "Bar soap", "Cleaning", 2],
    ["D-202", "Whole milk", "Drinks", 5],
    ["C-302", "Laundry detergent", "Cleaning", 12],
    ["B-103", "Flour 5 lb", "Basics", 6],
    ["C-303", "Toothpaste", "Cleaning", 7],
]
DISKON_EN = [[0, 0], [25, 5], [50, 10], [100, 15]]
DATA_EN = [b + [None] + (DISKON_EN[i] if i < len(DISKON_EN) else [None, None]) for i, b in enumerate(BARANG_EN)]
cari_en = {b[0]: b for b in BARANG_EN}


def diskon_en(belanja):
    return max((d for d in DISKON_EN if d[0] <= belanja), key=lambda d: d[0])[1]


SOAL_EN = [
    {
        "lembar": "Task1",
        "judul": "Task 1 — Item price",
        "tugas": "Old formula: =VLOOKUP(\"B-102\",Data!A2:D11,4,FALSE). Rewrite it with XLOOKUP: show the price of item B-102.",
        "petunjuk": "Replace column number 4 with the column itself: XLOOKUP(\"B-102\",Data!A2:A11,Data!D2:D11).",
        "header": ["Price"],
        "kolom_angka": [1],
        "hasil": [[cari_en["B-102"][3]]],
        "urutan_penting": True,
        "wajib_fungsi": ["XLOOKUP"],
        "pesan_lulus": "No column number: insert a new column in Data and this formula stays correct.",
    },
    {
        "lembar": "Task2",
        "judul": "Task 2 — Find a code from a name",
        "tugas": "Old formula: =INDEX(Data!A2:A11,MATCH(\"Whole milk\",Data!B2:B11,0)), because VLOOKUP can't return a column to its left. Rewrite it with XLOOKUP: show the item code for Whole milk.",
        "petunjuk": "Search the Item column, return from the Code column: XLOOKUP(\"Whole milk\",Data!B2:B11,Data!A2:A11).",
        "header": ["Code"],
        "kolom_angka": [],
        "hasil": [[next(b[0] for b in BARANG_EN if b[1] == "Whole milk")]],
        "urutan_penting": True,
        "wajib_fungsi": ["XLOOKUP"],
        "pesan_lulus": "One function replaces the INDEX/MATCH pair.",
    },
    {
        "lembar": "Task3",
        "judul": "Task 3 — A code that doesn't exist yet",
        "tugas": "Old formula: =IFERROR(VLOOKUP(\"D-299\",Data!A2:D11,2,FALSE),\"Not found\"). Rewrite it with XLOOKUP, without IFERROR.",
        "petunjuk": "Use XLOOKUP's fourth argument (if_not_found): XLOOKUP(\"D-299\",Data!A2:A11,Data!B2:B11,\"Not found\").",
        "header": ["Item"],
        "kolom_angka": [],
        "hasil": [["Not found"]],
        "urutan_penting": True,
        "wajib_fungsi": ["XLOOKUP"],
        "pesan_lulus": "if_not_found only catches \"not found\", not every error like IFERROR does.",
    },
    {
        "lembar": "Task4",
        "judul": "Task 4 — Spend discount",
        "tugas": "Old formula: =VLOOKUP(60,Data!F2:G5,2,TRUE). Rewrite it with XLOOKUP: show the discount (%) for a $60 purchase.",
        "petunjuk": "TRUE in VLOOKUP means approximate match. In XLOOKUP: match_mode -1 (exact or next smaller): XLOOKUP(60,Data!F2:F5,Data!G2:G5,,-1).",
        "header": ["Discount %"],
        "kolom_angka": [1],
        "hasil": [[diskon_en(60)]],
        "urutan_penting": True,
        "wajib_fungsi": ["XLOOKUP"],
        "pesan_lulus": "With match_mode -1, the discount table doesn't have to be sorted.",
    },
]

assert diskon_en(60) == 10

if __name__ == "__main__":
    jalankan(
        "modul-migrasi-365/01-vlookup-ke-xlookup",
        id_pelajaran="migrasi-365-01-vlookup-ke-xlookup",
        skrip="scripts/buat_soal_vlookup_xlookup.py",
        id=dict(
            judul="VLOOKUP → XLOOKUP",
            modul_label="Modul 3 · Migrasi ke 365 · Pelajaran 1",
            header=HEADER,
            data=DATA,
            kolom_angka=[4, 6],
            lebar_kolom=[9, 19, 12, 10, 4, 13, 10],
            soal=SOAL,
            contoh="Nama barang B-101:   =XLOOKUP(\"B-101\"; Data!A2:A11; Data!B2:B11)",
        ),
        en=dict(
            judul="VLOOKUP → XLOOKUP",
            modul_label="Module 3 · Migrating to 365 · Lesson 1",
            header=HEADER_EN,
            data=DATA_EN,
            kolom_angka=[4, 6],
            lebar_kolom=[9, 19, 12, 10, 4, 13, 12],
            soal=SOAL_EN,
            contoh="Item name for B-101:   =XLOOKUP(\"B-101\", Data!A2:A11, Data!B2:B11)",
        ),
    )
