"""Membuat file soal dan kunci penilaian untuk pelajaran BYROW, BYCOL, REDUCE & SCAN.

Jalankan dari akar repo:
    python scripts/buat_soal_byrow.py [--bahasa en|id|semua]

Hasil:
    content/modul-rumus-lanjutan/03-byrow/<bahasa>/soal.xlsx  (diunduh pengguna)
    content/modul-rumus-lanjutan/03-byrow/<bahasa>/kunci.yaml (aturan penilaian, TIDAK dibagikan)

Data: unit terjual per sales per bulan (8 sales × Jan–Apr). Spesifikasi: docs/specs/pelajaran-byrow.md.
"""
import sys
from itertools import accumulate
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soal_umum import jalankan  # noqa: E402

SALES = {"en": ["Alex", "Bella", "Chloe", "David", "Emma", "Felix", "Grace", "Henry"],
         "id": ["Andi", "Bunga", "Citra", "Dedi", "Eka", "Fajar", "Gita", "Hadi"]}
BULAN = ["Jan", "Feb", "Mar", "Apr"]
UNIT = [[42, 38, 51, 47], [35, 40, 33, 45], [50, 55, 48, 60], [28, 31, 36, 30],
        [44, 39, 41, 52], [33, 37, 45, 40], [58, 49, 53, 57], [25, 30, 28, 35]]
JUDUL = {"en": "Rep", "id": "Sales"}
TARGET = 40


def data_lembar(b):
    return [[nama, *u] for nama, u in zip(SALES[b], UNIT)]


def soal(b: str) -> list[dict]:
    en = b == "en"
    s = "," if en else ";"
    lembar = "Task" if en else "Soal"
    per_bulan = [sum(kol) for kol in zip(*UNIT)]

    def j(n, a, c):
        return f"{lembar} {n} — {a if en else c}"

    return [
        {
            "lembar": f"{lembar}1",
            "judul": j(1, "Total per rep", "Total per sales"),
            "tugas": ("Show the total units for each rep (one number per row, Jan to Apr)."
                      if en else "Tampilkan total unit setiap sales (satu angka per baris, Jan sampai Apr)."),
            "petunjuk": f"BYROW(Data!B2:E9{s} LAMBDA(r{s} SUM(r)))",
            "header": ["Total"],
            "kolom_angka": [1],
            "hasil": [[sum(u)] for u in UNIT],
            "urutan_penting": True,
            "wajib_fungsi": ["BYROW"],
            "pesan_lulus": ("One formula for every row: no copying down."
                            if en else "Satu rumus untuk semua baris: tanpa menyalin ke bawah."),
        },
        {
            "lembar": f"{lembar}2",
            "judul": j(2, "Months on target", "Bulan sesuai target"),
            "tugas": (f"For each rep, count the months with at least {TARGET} units."
                      if en else f"Untuk setiap sales, hitung jumlah bulan dengan penjualan minimal {TARGET} unit."),
            "petunjuk": (f"Inside the LAMBDA, r>={TARGET} gives TRUE/FALSE for each month; -- turns them into 1/0: BYROW(Data!B2:E9{s} LAMBDA(r{s} SUM(--(r>={TARGET}))))"
                         if en else f"Di dalam LAMBDA, r>={TARGET} memberi TRUE/FALSE per bulan; -- mengubahnya jadi 1/0: BYROW(Data!B2:E9{s} LAMBDA(r{s} SUM(--(r>={TARGET}))))"),
            "header": ["Months" if en else "Bulan"],
            "kolom_angka": [1],
            "hasil": [[sum(1 for x in u if x >= TARGET)] for u in UNIT],
            "urutan_penting": True,
            "wajib_fungsi": ["BYROW"],
            "pesan_lulus": ("Any calculation that returns one value per row works inside BYROW."
                            if en else "Hitungan apa pun yang menghasilkan satu nilai per baris bisa dipakai di BYROW."),
        },
        {
            "lembar": f"{lembar}3",
            "judul": j(3, "Total per month", "Total per bulan"),
            "tugas": ("Show the total units for each month (one number per column)."
                      if en else "Tampilkan total unit setiap bulan (satu angka per kolom)."),
            "petunjuk": f"BYCOL(Data!B2:E9{s} LAMBDA(c{s} SUM(c)))",
            "header": BULAN,
            "kolom_angka": [1, 2, 3, 4],
            "hasil": [per_bulan],
            "urutan_penting": True,
            "wajib_fungsi": ["BYCOL"],
            "pesan_lulus": ("BYCOL is BYROW turned sideways." if en else "BYCOL adalah BYROW yang diputar ke samping."),
        },
        {
            "lembar": f"{lembar}4",
            "judul": j(4, "Running total", "Total berjalan"),
            "tugas": ("Show the team's running total: Jan, then Jan+Feb, then Jan+Feb+Mar, then all four months."
                      if en else "Tampilkan total berjalan tim: Jan, lalu Jan+Feb, lalu Jan+Feb+Mar, lalu keempat bulan."),
            "petunjuk": (f"SCAN adds up step by step. Feed it the monthly totals: SCAN(0{s} BYCOL(Data!B2:E9{s} LAMBDA(c{s} SUM(c))){s} LAMBDA(a{s} v{s} a+v))"
                         if en else f"SCAN menjumlah langkah demi langkah. Beri total per bulan: SCAN(0{s} BYCOL(Data!B2:E9{s} LAMBDA(c{s} SUM(c))){s} LAMBDA(a{s} v{s} a+v))"),
            "header": BULAN,
            "kolom_angka": [1, 2, 3, 4],
            "hasil": [list(accumulate(per_bulan))],
            "urutan_penting": True,
            "wajib_fungsi": ["SCAN", "BYCOL"],
            "pesan_lulus": ("A running total without a helper column."
                            if en else "Total berjalan tanpa kolom bantu."),
        },
    ]


if __name__ == "__main__":
    jalankan(
        "modul-rumus-lanjutan/03-byrow",
        id_pelajaran="rumus-lanjutan-03-byrow",
        skrip="scripts/buat_soal_byrow.py",
        id=dict(
            judul="BYROW, BYCOL, REDUCE & SCAN",
            modul_label="Modul 4 · Rumus lanjutan · Pelajaran 3",
            header=[JUDUL["id"], *BULAN],
            data=data_lembar("id"),
            kolom_angka=[2, 3, 4, 5],
            lebar_kolom=[12, 8, 8, 8, 8],
            soal=soal("id"),
            contoh="Penjualan terbesar setiap sales:   =BYROW(Data!B2:E9; LAMBDA(r; MAX(r)))",
        ),
        en=dict(
            judul="BYROW, BYCOL, REDUCE & SCAN",
            modul_label="Module 4 · Advanced formulas · Lesson 3",
            header=[JUDUL["en"], *BULAN],
            data=data_lembar("en"),
            kolom_angka=[2, 3, 4, 5],
            lebar_kolom=[12, 8, 8, 8, 8],
            soal=soal("en"),
            contoh="Each rep's best month:   =BYROW(Data!B2:E9, LAMBDA(r, MAX(r)))",
        ),
    )
