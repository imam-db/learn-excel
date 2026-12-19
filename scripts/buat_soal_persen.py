"""Membuat file soal dan kunci penilaian untuk pelajaran Persen & pertumbuhan.

Jalankan dari akar repo:
    python scripts/buat_soal_persen.py [--bahasa en|id|semua]

Hasil:
    content/modul-angka-keuangan/02-persen/<bahasa>/soal.xlsx  (diunduh pengguna)
    content/modul-angka-keuangan/02-persen/<bahasa>/kunci.yaml (aturan penilaian, TIDAK dibagikan)

Data: penjualan 8 cabang, bulan lalu, bulan ini (sudah termasuk pajak), dan target bulan ini.
Satu cabang baru buka bulan ini (bulan lalu 0), jadi pertumbuhan butuh IFERROR.
Versi id: rupiah, PPN 11%; versi en: dolar, pajak penjualan 10%.
Spesifikasi: docs/specs/pelajaran-persen.md.
"""
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soal_umum import jalankan  # noqa: E402

DATA = {
    "id": [
        ["Bandung", 184250000, 196730000, 190000000],
        ["Bekasi", 142600000, 138150000, 150000000],
        ["Bogor", 97300000, 104880000, 100000000],
        ["Depok", 121900000, 125470000, 130000000],
        ["Jakarta Barat", 268400000, 281910000, 280000000],
        ["Jakarta Selatan", 305750000, 296320000, 320000000],
        ["Medan", 0, 58640000, 75000000],
        ["Surabaya", 210500000, 233780000, 225000000],
    ],
    "en": [
        ["Austin", 48250, 51730, 50000],
        ["Berlin", 39600, 37840, 41000],
        ["Dublin", 22150, 24380, 23000],
        ["Lisbon", 30900, 31460, 33000],
        ["Melbourne", 66800, 70215, 70000],
        ["Osaka", 74300, 71960, 78000],
        ["Toronto", 0, 14870, 18000],
        ["Warsaw", 52700, 58935, 56000],
    ],
}
HEADER = {
    "en": ["Branch", "Last month", "This month", "Target"],
    "id": ["Cabang", "Bulan lalu", "Bulan ini", "Target"],
}
PAJAK = {"id": 11, "en": 10}      # persen, sudah termasuk di "Bulan ini"
DIGIT = {"id": 0, "en": 2}
BARU = {"id": "Baru", "en": "New"}


def bulat(x: float, k: int) -> float:
    """ROUND Excel: setengah menjauhi nol pada 15 digit bermakna."""
    return float(Decimal(format(x, ".15g")).quantize(Decimal(1).scaleb(-k), rounding=ROUND_HALF_UP))


def tumbuh(b):
    return [[r[2] / r[1] - 1] if r[1] else [BARU[b]] for r in DATA[b]]


def porsi(b):
    total = sum(r[2] for r in DATA[b])
    return [[r[2] / total] for r in DATA[b]]


def capai(b):
    return [[r[0], r[2] / r[3]] for r in DATA[b] if r[2] >= r[3]]


def pajak_mentah(b):
    p = PAJAK[b]
    return [r[2] - r[2] / (1 + p / 100) for r in DATA[b]]


def pajak(b):
    return [[bulat(x, DIGIT[b])] for x in pajak_mentah(b)]


def soal(b: str) -> list[dict]:
    en = b == "en"
    s = "," if en else ";"
    lembar = "Task" if en else "Soal"
    p = PAJAK[b]

    def j(n, a, c):
        return f"{lembar} {n} — {a if en else c}"

    return [
        {
            "lembar": f"{lembar}1",
            "judul": j(1, "Growth on last month", "Pertumbuhan dari bulan lalu"),
            "tugas": (f'Show each branch\'s growth this month compared with last month, as a percentage. A branch that is new this month (last month 0) shows the text "{BARU[b]}".'
                      if en else f'Tampilkan pertumbuhan penjualan setiap cabang bulan ini dibanding bulan lalu, dalam persen. Cabang yang baru buka bulan ini (bulan lalu 0) menampilkan teks "{BARU[b]}".'),
            "petunjuk": f'IFERROR(Data!C2:C9/Data!B2:B9-1{s} "{BARU[b]}")',
            "header": ["Growth" if en else "Pertumbuhan"],
            "kolom_angka": [],
            "format": {1: "persen"},
            "hasil": tumbuh(b),
            "urutan_penting": True,
            "toleransi": 0.0001,  # 0,01% — persen harus tepat
            "wajib_fungsi": ["IFERROR"],
            "pesan_lulus": ("Growth is always measured against the old value: new ÷ old − 1."
                            if en else "Pertumbuhan selalu diukur dari nilai lama: baru ÷ lama − 1."),
        },
        {
            "lembar": f"{lembar}2",
            "judul": j(2, "Share of total sales", "Porsi dari total penjualan"),
            "tugas": ("Show what share of this month's total sales each branch made, as a percentage."
                      if en else "Tampilkan porsi setiap cabang dari total penjualan bulan ini, dalam persen."),
            "petunjuk": "Data!C2:C9/SUM(Data!C2:C9)",
            "header": ["Share" if en else "Porsi"],
            "kolom_angka": [],
            "format": {1: "persen"},
            "hasil": porsi(b),
            "urutan_penting": True,
            "toleransi": 0.0001,
            "wajib_fungsi": ["SUM"],
            "pesan_lulus": ("The shares add up to 100%. With a spilled range there's no $ to forget."
                            if en else "Semua porsi berjumlah 100%. Dengan rentang yang tumpah, tidak ada $ yang terlupa."),
        },
        {
            "lembar": f"{lembar}3",
            "judul": j(3, "Branches on target", "Cabang yang mencapai target"),
            "tugas": ("List the branches that reached their target this month, with how much of the target they achieved (this month ÷ target) in the second column."
                      if en else "Tampilkan cabang yang mencapai target bulan ini, dengan capaian targetnya (bulan ini ÷ target) di kolom kedua."),
            "petunjuk": f"FILTER(HSTACK(Data!A2:A9{s} Data!C2:C9/Data!D2:D9){s} Data!C2:C9>=Data!D2:D9)",
            "header": ["Branch", "Achieved"] if en else ["Cabang", "Capaian"],
            "kolom_angka": [],
            "format": {2: "persen"},
            "hasil": capai(b),
            "urutan_penting": True,
            "toleransi": 0.0001,
            "wajib_fungsi": ["FILTER"],
            "pesan_lulus": ("Achievement is actual ÷ target; 100% or more means the target was met."
                            if en else "Capaian adalah realisasi ÷ target; 100% atau lebih berarti target tercapai."),
        },
        {
            "lembar": f"{lembar}4",
            "judul": j(4, "Tax inside the sales", "PPN di dalam penjualan"),
            "tugas": (f"This month's sales already include {p}% sales tax. Show the tax inside each branch's sales, rounded to cents."
                      if en else f"Penjualan bulan ini sudah termasuk PPN {p}%. Tampilkan besar PPN di dalam penjualan setiap cabang, dibulatkan ke rupiah penuh."),
            "petunjuk": f"ROUND(Data!C2:C9-Data!C2:C9/(1+{p}%){s} {DIGIT[b]})",
            "header": ["Tax" if en else "PPN"],
            **({"kolom_angka": [], "format": {1: "desimal"}} if en else {"kolom_angka": [1]}),
            "hasil": pajak(b),
            "urutan_penting": True,
            "toleransi": 0.001,
            "wajib_fungsi": ["ROUND"],
            "pesan_lulus": (f"Tax inside a price is price − price ÷ (1 + {p}%), not price × {p}%."
                            if en else f"PPN di dalam harga adalah harga − harga ÷ (1 + {p}%), bukan harga × {p}%."),
        },
    ]


if __name__ == "__main__":
    if "--periksa" in sys.argv:
        for b in ("id", "en"):
            print(b, "tumbuh", tumbuh(b))
            print(b, "porsi", [round(x[0], 5) for x in porsi(b)], "jumlah", sum(x[0] for x in porsi(b)))
            print(b, "capai", capai(b))
            m = pajak_mentah(b)
            print(b, "pajak", pajak(b))
            print(b, "dekat .5?", [round(abs((x * 10 ** DIGIT[b]) % 1 - 0.5), 4) for x in m])
        sys.exit()
    jalankan(
        "modul-angka-keuangan/02-persen",
        id_pelajaran="angka-keuangan-02-persen",
        skrip="scripts/buat_soal_persen.py",
        id=dict(
            judul="Persen & pertumbuhan",
            modul_label="Modul 6 · Angka & keuangan · Pelajaran 2",
            header=HEADER["id"],
            data=DATA["id"],
            kolom_angka=[2, 3, 4],
            lebar_kolom=[18, 14, 14, 14],
            soal=soal("id"),
            contoh="Selisih dari bulan lalu:   =Data!C2:C9-Data!B2:B9",
        ),
        en=dict(
            judul="Percentages & growth",
            modul_label="Module 6 · Numbers & money · Lesson 2",
            header=HEADER["en"],
            data=DATA["en"],
            kolom_angka=[2, 3, 4],
            lebar_kolom=[14, 12, 12, 12],
            soal=soal("en"),
            contoh="Change from last month:   =Data!C2:C9-Data!B2:B9",
        ),
    )
