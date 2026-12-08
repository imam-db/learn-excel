"""Membuat file soal dan kunci penilaian untuk pelajaran Spill & operator #.

Jalankan dari akar repo:
    python scripts/buat_soal_spill.py [--bahasa en|id|semua]

Hasil:
    content/modul-dynamic-arrays/01-spill/<bahasa>/soal.xlsx  (diunduh pengguna)
    content/modul-dynamic-arrays/01-spill/<bahasa>/kunci.yaml (aturan penilaian, TIDAK dibagikan)

Soal 3 dan 4 memakai dua sel kuning: daftar di A5 (sel_bantu), lalu rumus yang merujuknya
dengan operator # (A5#) di sel yang dinilai. Di file Excel, A5# tersimpan sebagai
_xlfn.ANCHORARRAY(A5); penilai menerima keduanya lewat wajib_fungsi ["#"].
"""
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soal_umum import jalankan  # noqa: E402

HEADER = ["Produk", "Kategori", "Harga", "Stok"]
DATA = [
    ["Kopi Sachet", "Minuman", 1500, 240],
    ["Teh Kotak", "Minuman", 4000, 85],
    ["Mi Instan", "Makanan", 3500, 160],
    ["Pulpen", "Alat Tulis", 2500, 8],
    ["Air Mineral", "Minuman", 3000, 120],
    ["Roti Tawar", "Makanan", 15000, 6],
    ["Buku Tulis", "Alat Tulis", 5000, 45],
    ["Biskuit", "Makanan", 9000, 30],
    ["Spidol", "Alat Tulis", 7500, 4],
    ["Susu UHT", "Minuman", 6500, 50],
]
PPN = 0.11
BATAS_STOK = 10

kategori = list(dict.fromkeys(r[1] for r in DATA))
jumlah_kategori = Counter(r[1] for r in DATA)
menipis = [r for r in DATA if r[3] < BATAS_STOK]

SOAL = [
    {
        "lembar": "Soal1",
        "judul": "Soal 1 — Harga setelah PPN",
        "tugas": "Hitung harga setelah PPN 11% untuk SEMUA produk dengan satu rumus, tanpa menarik rumus ke bawah.",
        "petunjuk": "Kalikan seluruh kolom harga sekaligus: Data!C2:C11*(1+11%). Hasilnya tumpah sendiri.",
        "header": ["Harga + PPN"],
        "kolom_angka": [1],
        "hasil": [[round(r[2] * (1 + PPN), 2)] for r in DATA],
        "urutan_penting": True,
        "wajib_fungsi": [],
        "pesan_lulus": "Satu rumus untuk sepuluh baris. Tidak ada lagi tarik rumus ke bawah.",
    },
    {
        "lembar": "Soal2",
        "judul": "Soal 2 — Nilai stok",
        "tugas": "Hitung nilai stok tiap produk (Harga × Stok) dengan satu rumus.",
        "petunjuk": "Dua rentang setinggi sama dikalikan baris per baris: Data!C2:C11*Data!D2:D11.",
        "header": ["Nilai stok"],
        "kolom_angka": [1],
        "hasil": [[r[2] * r[3]] for r in DATA],
        "urutan_penting": True,
        "wajib_fungsi": [],
        "pesan_lulus": "Rentang dikali rentang: hasilnya tumpah setinggi datanya.",
    },
    {
        "lembar": "Soal3",
        "judul": "Soal 3 — Jumlah produk per kategori",
        "tugas": "Di A5, tampilkan daftar kategori tanpa dobel. Di C5, hitung jumlah produk tiap kategori dengan merujuk daftar di A5 memakai operator #.",
        "petunjuk": "A5: =UNIQUE(Data!B2:B11). C5: =COUNTIF(Data!B2:B11; A5#). A5# berarti seluruh hasil spill A5.",
        "sel": "C5",
        "sel_bantu": "A5",
        "header": ["Kategori", None, "Jumlah produk"],
        "kolom_angka": [],
        "hasil": [[jumlah_kategori[k]] for k in kategori],
        "urutan_penting": False,
        "wajib_fungsi": ["#"],
        "pesan_lulus": "Tambah kategori baru di data, dan kedua kolom ikut memanjang.",
    },
    {
        "lembar": "Soal4",
        "judul": "Soal 4 — Berapa produk yang stoknya menipis?",
        "tugas": f"Di A5, tampilkan semua produk dengan Stok di bawah {BATAS_STOK} (semua kolom). Di F5, hitung ada berapa produk di daftar itu dengan merujuk A5#.",
        "petunjuk": f"A5: =FILTER(Data!A2:D11; Data!D2:D11<{BATAS_STOK}). F5: =ROWS(A5#).",
        "sel": "F5",
        "sel_bantu": "A5",
        "header": ["Produk", "Kategori", "Harga", "Stok", None, "Jumlah"],
        "kolom_angka": [3],
        "hasil": [[len(menipis)]],
        "urutan_penting": True,
        "wajib_fungsi": ["#"],
        "pesan_lulus": "Angka ini ikut berubah setiap kali stok berubah.",
    },
]

assert [r[0] for r in menipis] == ["Pulpen", "Roti Tawar", "Spidol"] and len(kategori) == 3

# ---------- versi Inggris (docs/specs/i18n.md): kasus global, USD ----------
HEADER_EN = ["Product", "Category", "Price", "Stock"]
DATA_EN = [
    ["Coffee Pods", "Drinks", 6, 240],
    ["Iced Tea", "Drinks", 4, 85],
    ["Instant Noodles", "Food", 3, 160],
    ["Pens", "Stationery", 2, 8],
    ["Bottled Water", "Drinks", 3, 120],
    ["Sliced Bread", "Food", 5, 6],
    ["Notebook", "Stationery", 4, 45],
    ["Cookies", "Food", 6, 30],
    ["Markers", "Stationery", 7, 4],
    ["Oat Milk", "Drinks", 5, 50],
]
PAJAK_EN = 0.10
kategori_en = list(dict.fromkeys(r[1] for r in DATA_EN))
jumlah_kategori_en = Counter(r[1] for r in DATA_EN)
menipis_en = [r for r in DATA_EN if r[3] < BATAS_STOK]

SOAL_EN = [
    {
        "lembar": "Task1",
        "judul": "Task 1 — Price with sales tax",
        "tugas": "Calculate the price including 10% sales tax for ALL products with one formula, without dragging it down.",
        "petunjuk": "Multiply the whole price column at once: Data!C2:C11*(1+10%). The result spills by itself.",
        "header": ["Price + tax"],
        "kolom_angka": [],
        "hasil": [[round(r[2] * (1 + PAJAK_EN), 2)] for r in DATA_EN],
        "urutan_penting": True,
        "wajib_fungsi": [],
        "pesan_lulus": "One formula for ten rows. No more dragging formulas down.",
    },
    {
        "lembar": "Task2",
        "judul": "Task 2 — Stock value",
        "tugas": "Calculate the stock value of each product (Price × Stock) with one formula.",
        "petunjuk": "Two ranges of the same height multiply row by row: Data!C2:C11*Data!D2:D11.",
        "header": ["Stock value"],
        "kolom_angka": [1],
        "hasil": [[r[2] * r[3]] for r in DATA_EN],
        "urutan_penting": True,
        "wajib_fungsi": [],
        "pesan_lulus": "Range times range: the result spills as tall as the data.",
    },
    {
        "lembar": "Task3",
        "judul": "Task 3 — Products per category",
        "tugas": "In A5, list the categories with no duplicates. In C5, count the products in each category by referring to the list in A5 with the # operator.",
        "petunjuk": "A5: =UNIQUE(Data!B2:B11). C5: =COUNTIF(Data!B2:B11, A5#). A5# means the whole spill result of A5.",
        "sel": "C5",
        "sel_bantu": "A5",
        "header": ["Category", None, "Products"],
        "kolom_angka": [],
        "hasil": [[jumlah_kategori_en[k]] for k in kategori_en],
        "urutan_penting": False,
        "wajib_fungsi": ["#"],
        "pesan_lulus": "Add a new category to the data, and both columns grow.",
    },
    {
        "lembar": "Task4",
        "judul": "Task 4 — How many products are running low?",
        "tugas": f"In A5, show every product with Stock below {BATAS_STOK} (all columns). In F5, count how many products are in that list by referring to A5#.",
        "petunjuk": f"A5: =FILTER(Data!A2:D11, Data!D2:D11<{BATAS_STOK}). F5: =ROWS(A5#).",
        "sel": "F5",
        "sel_bantu": "A5",
        "header": ["Product", "Category", "Price", "Stock", None, "Count"],
        "kolom_angka": [3],
        "hasil": [[len(menipis_en)]],
        "urutan_penting": True,
        "wajib_fungsi": ["#"],
        "pesan_lulus": "This number changes every time the stock changes.",
    },
]

assert [r[0] for r in menipis_en] == ["Pens", "Sliced Bread", "Markers"] and len(kategori_en) == 3

if __name__ == "__main__":
    jalankan(
        "modul-dynamic-arrays/01-spill",
        id_pelajaran="dynamic-arrays-01-spill",
        skrip="scripts/buat_soal_spill.py",
        id=dict(
            judul="Spill & operator #",
            modul_label="Modul 2 · Dynamic arrays · Pelajaran 1",
            header=HEADER,
            data=DATA,
            kolom_angka=[3],
            lebar_kolom=[16, 14, 12, 10],
            soal=SOAL,
            contoh="Nama produk ditambah kategori:   =Data!A2:A11&\" (\"&Data!B2:B11&\")\"",
        ),
        en=dict(
            judul="Spill & the # operator",
            modul_label="Module 2 · Dynamic arrays · Lesson 1",
            header=HEADER_EN,
            data=DATA_EN,
            kolom_angka=[3],
            lebar_kolom=[16, 12, 10, 10],
            soal=SOAL_EN,
            contoh="Product name plus category:   =Data!A2:A11&\" (\"&Data!B2:B11&\")\"",
        ),
    )
