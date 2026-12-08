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
    )
