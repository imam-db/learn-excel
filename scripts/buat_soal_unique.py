"""Membuat file soal dan kunci penilaian untuk pelajaran UNIQUE.

Jalankan dari akar repo:
    python scripts/buat_soal_unique.py [--bahasa en|id|semua]

Hasil:
    content/modul-dynamic-arrays/04-unique/<bahasa>/soal.xlsx  (diunduh pengguna)
    content/modul-dynamic-arrays/04-unique/<bahasa>/kunci.yaml (aturan penilaian, TIDAK dibagikan)
"""
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soal_umum import jalankan  # noqa: E402

HEADER = ["Pelanggan", "Kota", "Produk", "Nilai"]
DATA = [
    ["Toko Makmur", "Bandung", "Kopi Arabika", 1250000],
    ["Warung Bu Sri", "Semarang", "Teh Melati", 480000],
    ["Toko Makmur", "Bandung", "Gula Aren", 620000],
    ["CV Sinar Jaya", "Surabaya", "Kopi Robusta", 2100000],
    ["Kedai Pak Darto", "Yogyakarta", "Kopi Arabika", 950000],
    ["Warung Bu Sri", "Semarang", "Kopi Robusta", 540000],
    ["Toko Berkah", "Bandung", "Madu Hutan", 780000],
    ["CV Sinar Jaya", "Surabaya", "Teh Melati", 1600000],
    ["Toko Makmur", "Bandung", "Kopi Arabika", 1100000],
    ["Koperasi Tani Maju", "Malang", "Gula Aren", 1350000],
    ["Kedai Pak Darto", "Yogyakarta", "Madu Hutan", 400000],
    ["UD Sentosa", "Bandung", "Kopi Robusta", 860000],
]


def unik(nilai):
    """Seperti UNIQUE: urutan kemunculan pertama dipertahankan."""
    return list(dict.fromkeys(nilai))


kota = unik(r[1] for r in DATA)
jumlah_pelanggan = Counter(r[0] for r in DATA)
jumlah_kota = Counter(r[1] for r in DATA)

SOAL = [
    {
        "lembar": "Soal1",
        "judul": "Soal 1 — Daftar kota",
        "tugas": "Tampilkan daftar kota pelanggan tanpa ada yang dobel.",
        "petunjuk": "UNIQUE(array). Kota ada di kolom B: Data!B2:B13.",
        "header": ["Kota"],
        "kolom_angka": [],
        "hasil": [[k] for k in kota],
        "urutan_penting": False,
        "wajib_fungsi": ["UNIQUE"],
        "pesan_lulus": "Satu rumus, daftar kota yang selalu mutakhir.",
    },
    {
        "lembar": "Soal2",
        "judul": "Soal 2 — Daftar produk A ke Z",
        "tugas": "Tampilkan daftar produk yang pernah terjual, tanpa dobel, diurutkan dari A ke Z.",
        "petunjuk": "Bungkus UNIQUE dengan SORT: SORT(UNIQUE(Data!C2:C13)).",
        "header": ["Produk"],
        "kolom_angka": [],
        "hasil": [[p] for p in sorted(unik(r[2] for r in DATA))],
        "urutan_penting": True,
        "wajib_fungsi": ["UNIQUE", "SORT"],
        "pesan_lulus": "Daftar produk rapi, siap jadi pilihan dropdown.",
    },
    {
        "lembar": "Soal3",
        "judul": "Soal 3 — Pelanggan sekali beli",
        "tugas": "Tampilkan pelanggan yang hanya bertransaksi satu kali (calon target promo pembelian ulang).",
        "petunjuk": "Argumen ketiga UNIQUE, exactly_once, diisi TRUE: UNIQUE(Data!A2:A13;;TRUE).",
        "header": ["Pelanggan"],
        "kolom_angka": [],
        "hasil": [[p] for p in unik(r[0] for r in DATA) if jumlah_pelanggan[p] == 1],
        "urutan_penting": False,
        "wajib_fungsi": ["UNIQUE"],
        "pesan_lulus": "Ini beda \"tanpa dobel\" dan \"muncul tepat sekali\".",
    },
    {
        "lembar": "Soal4",
        "judul": "Soal 4 — Rekap transaksi per kota",
        "tugas": "Buat tabel dua kolom: kota (tanpa dobel) dan jumlah transaksinya, dengan satu rumus.",
        "petunjuk": "Gabungkan dua array berdampingan dengan HSTACK: daftar UNIQUE kota, dan COUNTIF(Data!B2:B13; daftar kota itu).",
        "header": ["Kota", "Transaksi"],
        "kolom_angka": [],
        "hasil": [[k, jumlah_kota[k]] for k in kota],
        "urutan_penting": False,
        "wajib_fungsi": ["UNIQUE", "COUNTIF"],
        "pesan_lulus": "Rekap kecil tanpa PivotTable, dan ikut bertambah bila ada kota baru.",
    },
]

assert len(SOAL[2]["hasil"]) == 3 and len(kota) == 5

# ---------- versi Inggris (docs/specs/i18n.md): kasus global, USD ----------
HEADER_EN = ["Customer", "City", "Product", "Value"]
DATA_EN = [
    ["Maple Grocery", "Boston", "Arabica Coffee", 1250],
    ["Rosa's Deli", "Seattle", "Jasmine Tea", 480],
    ["Maple Grocery", "Boston", "Palm Sugar", 620],
    ["Bright Star Foods", "Denver", "Robusta Coffee", 2100],
    ["Dan's Coffee Bar", "Portland", "Arabica Coffee", 950],
    ["Rosa's Deli", "Seattle", "Robusta Coffee", 540],
    ["Harbor Mart", "Boston", "Wild Honey", 780],
    ["Bright Star Foods", "Denver", "Jasmine Tea", 1600],
    ["Maple Grocery", "Boston", "Arabica Coffee", 1100],
    ["Green Valley Co-op", "Austin", "Palm Sugar", 1350],
    ["Dan's Coffee Bar", "Portland", "Wild Honey", 400],
    ["Summit Supply", "Boston", "Robusta Coffee", 860],
]
kota_en = unik(r[1] for r in DATA_EN)
jumlah_pelanggan_en = Counter(r[0] for r in DATA_EN)
jumlah_kota_en = Counter(r[1] for r in DATA_EN)

SOAL_EN = [
    {
        "lembar": "Task1",
        "judul": "Task 1 — List of cities",
        "tugas": "Show the list of customer cities with no duplicates.",
        "petunjuk": "UNIQUE(array). Cities are in column B: Data!B2:B13.",
        "header": ["City"],
        "kolom_angka": [],
        "hasil": [[k] for k in kota_en],
        "urutan_penting": False,
        "wajib_fungsi": ["UNIQUE"],
        "pesan_lulus": "One formula, a city list that's always up to date.",
    },
    {
        "lembar": "Task2",
        "judul": "Task 2 — Products from A to Z",
        "tugas": "Show the list of products that have been sold, with no duplicates, sorted A to Z.",
        "petunjuk": "Wrap UNIQUE in SORT: SORT(UNIQUE(Data!C2:C13)).",
        "header": ["Product"],
        "kolom_angka": [],
        "hasil": [[p] for p in sorted(unik(r[2] for r in DATA_EN))],
        "urutan_penting": True,
        "wajib_fungsi": ["UNIQUE", "SORT"],
        "pesan_lulus": "A tidy product list, ready to be a dropdown.",
    },
    {
        "lembar": "Task3",
        "judul": "Task 3 — One-time customers",
        "tugas": "Show the customers who bought only once (good targets for a repeat-purchase offer).",
        "petunjuk": "UNIQUE's third argument, exactly_once, set to TRUE: UNIQUE(Data!A2:A13,,TRUE).",
        "header": ["Customer"],
        "kolom_angka": [],
        "hasil": [[p] for p in unik(r[0] for r in DATA_EN) if jumlah_pelanggan_en[p] == 1],
        "urutan_penting": False,
        "wajib_fungsi": ["UNIQUE"],
        "pesan_lulus": "That's the difference between \"no duplicates\" and \"exactly once\".",
    },
    {
        "lembar": "Task4",
        "judul": "Task 4 — Orders per city",
        "tugas": "Build a two-column table: city (no duplicates) and its number of orders, with one formula.",
        "petunjuk": "Put two arrays side by side with HSTACK: the UNIQUE list of cities, and COUNTIF(Data!B2:B13, that list of cities).",
        "header": ["City", "Orders"],
        "kolom_angka": [],
        "hasil": [[k, jumlah_kota_en[k]] for k in kota_en],
        "urutan_penting": False,
        "wajib_fungsi": ["UNIQUE", "COUNTIF"],
        "pesan_lulus": "A small summary without a PivotTable, and it grows when a new city appears.",
    },
]

assert len(SOAL_EN[2]["hasil"]) == 3 and len(kota_en) == 5

if __name__ == "__main__":
    jalankan(
        "modul-dynamic-arrays/04-unique",
        id_pelajaran="dynamic-arrays-04-unique",
        skrip="scripts/buat_soal_unique.py",
        id=dict(
            judul="UNIQUE",
            modul_label="Modul 2 · Dynamic arrays · Pelajaran 4",
            header=HEADER,
            data=DATA,
            kolom_angka=[4],
            lebar_kolom=[20, 14, 16, 14],
            soal=SOAL,
            contoh="Daftar pelanggan tanpa dobel:   =UNIQUE(Data!A2:A13)",
        ),
        en=dict(
            judul="UNIQUE",
            modul_label="Module 2 · Dynamic arrays · Lesson 4",
            header=HEADER_EN,
            data=DATA_EN,
            kolom_angka=[4],
            lebar_kolom=[20, 12, 16, 10],
            soal=SOAL_EN,
            contoh="List of customers with no duplicates:   =UNIQUE(Data!A2:A13)",
        ),
    )
