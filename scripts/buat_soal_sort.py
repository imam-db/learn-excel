"""Membuat file soal dan kunci penilaian untuk pelajaran SORT & SORTBY.

Jalankan dari akar repo:
    python scripts/buat_soal_sort.py [--bahasa en|id|semua]

Hasil:
    content/modul-dynamic-arrays/03-sort/<bahasa>/soal.xlsx  (diunduh pengguna)
    content/modul-dynamic-arrays/03-sort/<bahasa>/kunci.yaml (aturan penilaian, TIDAK dibagikan)

Semua nilai Realisasi dan persentase capaian dibuat unik supaya urutan jawaban tidak ambigu.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soal_umum import jalankan  # noqa: E402

HEADER = ["Sales", "Cabang", "Target", "Realisasi"]
DATA = [
    ["Andi", "Bandung", 120000000, 132000000],
    ["Bunga", "Jakarta", 150000000, 141000000],
    ["Citra", "Surabaya", 100000000, 118000000],
    ["Dedi", "Bandung", 110000000, 99000000],
    ["Eka", "Jakarta", 160000000, 168000000],
    ["Fajar", "Surabaya", 90000000, 86400000],
    ["Gita", "Bandung", 130000000, 149500000],
    ["Hadi", "Jakarta", 140000000, 112000000],
    ["Intan", "Surabaya", 125000000, 125000000],
    ["Joko", "Bandung", 95000000, 102600000],
]

capaian = lambda r: r[3] / r[2]
assert len({r[3] for r in DATA}) == len(DATA) and len({capaian(r) for r in DATA}) == len(DATA)

SOAL = [
    {
        "lembar": "Soal1",
        "judul": "Soal 1 — Urutkan satu kolom",
        "tugas": "Tampilkan seluruh data sales, diurutkan dari Realisasi terbesar.",
        "petunjuk": "SORT(array; sort_index; sort_order). Realisasi ada di kolom ke-4; -1 berarti urut menurun.",
        "hasil": sorted(DATA, key=lambda r: -r[3]),
        "urutan_penting": True,
        "wajib_fungsi": ["SORT"],
        "pesan_lulus": "Juara penjualan langsung terlihat di atas.",
    },
    {
        "lembar": "Soal2",
        "judul": "Soal 2 — Dua kunci urutan",
        "tugas": "Urutkan data per Cabang (A ke Z). Di dalam tiap cabang, Realisasi terbesar di atas.",
        "petunjuk": "Pakai SORTBY dengan dua pasang kunci: kolom Cabang dengan 1, lalu kolom Realisasi dengan -1.",
        "hasil": sorted(DATA, key=lambda r: (r[1], -r[3])),
        "urutan_penting": True,
        "wajib_fungsi": ["SORTBY"],
        "pesan_lulus": "Rapi per cabang, terurut di dalamnya.",
    },
    {
        "lembar": "Soal3",
        "judul": "Soal 3 — Urutkan menurut hasil hitungan",
        "tugas": "Urutkan data dari persentase capaian (Realisasi ÷ Target) tertinggi, tanpa menambah kolom bantu.",
        "petunjuk": "Kunci urutan SORTBY boleh berupa hitungan: Data!D2:D11/Data!C2:C11.",
        "hasil": sorted(DATA, key=lambda r: -capaian(r)),
        "urutan_penting": True,
        "wajib_fungsi": ["SORTBY"],
        "pesan_lulus": "Inilah kekuatan SORTBY: urutkan menurut apa saja, tanpa kolom bantu.",
    },
    {
        "lembar": "Soal4",
        "judul": "Soal 4 — Tiga teratas",
        "tugas": "Tampilkan hanya 3 sales dengan Realisasi terbesar (semua kolom), urut dari terbesar.",
        "petunjuk": "Urutkan dulu dengan SORT, lalu ambil 3 baris teratas dengan TAKE(…; 3).",
        "hasil": sorted(DATA, key=lambda r: -r[3])[:3],
        "urutan_penting": True,
        "wajib_fungsi": ["TAKE"],
        "pesan_lulus": "Papan peringkat siap dipajang.",
    },
]

# ---------- versi Inggris (docs/specs/i18n.md): kasus global, USD ----------
HEADER_EN = ["Rep", "Branch", "Target", "Actual"]
DATA_EN = [
    ["Alex", "Boston", 120000, 132000],
    ["Bella", "Chicago", 150000, 141000],
    ["Chloe", "Denver", 100000, 118000],
    ["David", "Boston", 110000, 99000],
    ["Emma", "Chicago", 160000, 168000],
    ["Felix", "Denver", 90000, 86400],
    ["Grace", "Boston", 130000, 149500],
    ["Henry", "Chicago", 140000, 112000],
    ["Isla", "Denver", 125000, 125000],
    ["Jack", "Boston", 95000, 102600],
]
assert len({r[3] for r in DATA_EN}) == len(DATA_EN) and len({capaian(r) for r in DATA_EN}) == len(DATA_EN)

SOAL_EN = [
    {
        "lembar": "Task1",
        "judul": "Task 1 — Sort by one column",
        "tugas": "Show all the sales rep data, sorted from the largest Actual.",
        "petunjuk": "SORT(array, sort_index, sort_order). Actual is the 4th column; -1 means descending order.",
        "hasil": sorted(DATA_EN, key=lambda r: -r[3]),
        "urutan_penting": True,
        "wajib_fungsi": ["SORT"],
        "pesan_lulus": "The top seller is right there at the top.",
    },
    {
        "lembar": "Task2",
        "judul": "Task 2 — Two sort keys",
        "tugas": "Sort the data by Branch (A to Z). Within each branch, put the largest Actual on top.",
        "petunjuk": "Use SORTBY with two pairs of keys: the Branch column with 1, then the Actual column with -1.",
        "hasil": sorted(DATA_EN, key=lambda r: (r[1], -r[3])),
        "urutan_penting": True,
        "wajib_fungsi": ["SORTBY"],
        "pesan_lulus": "Grouped by branch, sorted within each.",
    },
    {
        "lembar": "Task3",
        "judul": "Task 3 — Sort by a calculation",
        "tugas": "Sort the data from the highest attainment (Actual ÷ Target), without adding a helper column.",
        "petunjuk": "A SORTBY key can be a calculation: Data!D2:D11/Data!C2:C11.",
        "hasil": sorted(DATA_EN, key=lambda r: -capaian(r)),
        "urutan_penting": True,
        "wajib_fungsi": ["SORTBY"],
        "pesan_lulus": "That's the power of SORTBY: sort by anything, no helper column.",
    },
    {
        "lembar": "Task4",
        "judul": "Task 4 — Top three",
        "tugas": "Show only the 3 reps with the largest Actual (all columns), largest first.",
        "petunjuk": "Sort first with SORT, then take the top 3 rows with TAKE(…, 3).",
        "hasil": sorted(DATA_EN, key=lambda r: -r[3])[:3],
        "urutan_penting": True,
        "wajib_fungsi": ["TAKE"],
        "pesan_lulus": "The leaderboard is ready to go up on the wall.",
    },
]

if __name__ == "__main__":
    jalankan(
        "modul-dynamic-arrays/03-sort",
        id_pelajaran="dynamic-arrays-03-sort",
        skrip="scripts/buat_soal_sort.py",
        id=dict(
            judul="SORT & SORTBY",
            modul_label="Modul 2 · Dynamic arrays · Pelajaran 3",
            header=HEADER,
            data=DATA,
            kolom_angka=[3, 4],
            lebar_kolom=[14, 14, 16, 16],
            soal=SOAL,
            contoh="Mengurutkan nama sales dari A ke Z:   =SORT(Data!A2:D11; 1; 1)",
        ),
        en=dict(
            judul="SORT & SORTBY",
            modul_label="Module 2 · Dynamic arrays · Lesson 3",
            header=HEADER_EN,
            data=DATA_EN,
            kolom_angka=[3, 4],
            lebar_kolom=[12, 12, 12, 12],
            soal=SOAL_EN,
            contoh="Sorting rep names from A to Z:   =SORT(Data!A2:D11, 1, 1)",
        ),
    )
