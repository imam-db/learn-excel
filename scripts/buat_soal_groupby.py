"""Membuat file soal dan kunci penilaian untuk pelajaran GROUPBY & PIVOTBY.

Jalankan dari akar repo:
    python scripts/buat_soal_groupby.py [--bahasa en|id|semua]

Hasil:
    content/modul-rumus-lanjutan/02-groupby/<bahasa>/soal.xlsx  (diunduh pengguna)
    content/modul-rumus-lanjutan/02-groupby/<bahasa>/kunci.yaml (aturan penilaian, TIDAK dibagikan)

Data: 12 baris penjualan (wilayah, produk, kuartal, unit); tiap kombinasi muncul tepat sekali,
jadi tabel silang PIVOTBY tidak punya sel kosong. Spesifikasi: docs/specs/pelajaran-groupby.md.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soal_umum import jalankan  # noqa: E402

WILAYAH = {"en": ["North", "South", "West"], "id": ["Jakarta", "Bandung", "Surabaya"]}
PRODUK = {"en": ["Coffee", "Tea"], "id": ["Kopi", "Teh"]}
JUDUL = {"en": ["Region", "Product", "Quarter", "Units"], "id": ["Kota", "Produk", "Kuartal", "Unit"]}
# (wilayah, produk, kuartal, unit); indeks ke WILAYAH/PRODUK
BARIS = [(0, 0, "Q1", 120), (1, 1, "Q1", 80), (2, 0, "Q2", 150), (0, 1, "Q2", 60),
         (1, 0, "Q1", 100), (2, 1, "Q1", 90), (0, 0, "Q2", 140), (1, 1, "Q2", 70),
         (2, 0, "Q1", 130), (0, 1, "Q1", 50), (1, 0, "Q2", 110), (2, 1, "Q2", 95)]


def data_lembar(b):
    return [[WILAYAH[b][w], PRODUK[b][p], q, u] for w, p, q, u in BARIS]


def total_per(rows, kunci):
    hasil = {}
    for r in rows:
        hasil[kunci(r)] = hasil.get(kunci(r), 0) + r[3]
    return hasil


def soal(b: str) -> list[dict]:
    en = b == "en"
    s = "," if en else ";"
    wilayah, produk, kuartal, unit = JUDUL[b]
    rows = data_lembar(b)
    lembar = "Task" if en else "Soal"
    per_wil = total_per(rows, lambda r: r[0])
    per_wp = total_per(rows, lambda r: (r[0], r[1]))
    per_wq = total_per(rows, lambda r: (r[0], r[2]))
    per_q = total_per(rows, lambda r: r[2])
    total = sum(r[3] for r in rows)
    kuartal_urut = sorted(per_q)

    def j(n, a, c):
        return f"{lembar} {n} — {a if en else c}"

    return [
        {
            "lembar": f"{lembar}1",
            "judul": j(1, "Units by region", f"Unit per {wilayah.lower()}"),
            "tugas": ("Show the total units for each region, with a Total row at the bottom."
                      if en else "Tampilkan total unit setiap kota, dengan baris Total di bawah."),
            "petunjuk": f"GROUPBY(Data!A2:A13{s} Data!D2:D13{s} SUM)",
            "header": [wilayah, unit],
            "kolom_angka": [2],
            "hasil": [[w, per_wil[w]] for w in sorted(per_wil)] + [["Total", total]],
            "urutan_penting": True,
            "wajib_fungsi": ["GROUPBY"],
            "pesan_lulus": ("A summary that updates itself: no PivotTable to refresh."
                            if en else "Rekap yang ikut berubah sendiri: tidak ada PivotTable yang harus di-refresh."),
        },
        {
            "lembar": f"{lembar}2",
            "judul": j(2, "Region and product", "Kota dan produk"),
            "tugas": ("Show the total units for each region and product, without a Total row."
                      if en else "Tampilkan total unit untuk setiap kota dan produk, tanpa baris Total."),
            "petunjuk": (f"Select two columns as row_fields, and set total_depth to 0: GROUPBY(Data!A2:B13{s} Data!D2:D13{s} SUM{s} {s} 0)"
                         if en else f"Pilih dua kolom sebagai row_fields, dan isi total_depth dengan 0: GROUPBY(Data!A2:B13{s} Data!D2:D13{s} SUM{s} {s} 0)"),
            "header": [wilayah, produk, unit],
            "kolom_angka": [3],
            "hasil": [[w, p, per_wp[(w, p)]] for w, p in sorted(per_wp)],
            "urutan_penting": True,
            "wajib_fungsi": ["GROUPBY"],
            "pesan_lulus": ("Two grouping columns: one row per combination."
                            if en else "Dua kolom kelompok: satu baris untuk setiap kombinasi."),
        },
        {
            "lembar": f"{lembar}3",
            "judul": j(3, "Ranking", "Peringkat"),
            "tugas": ("Show the total units for each region, largest total first, without a Total row."
                      if en else "Tampilkan total unit setiap kota, total terbesar di atas, tanpa baris Total."),
            "petunjuk": (f"sort_order -2 sorts by the second column, descending: GROUPBY(Data!A2:A13{s} Data!D2:D13{s} SUM{s} {s} 0{s} -2)"
                         if en else f"sort_order -2 mengurutkan menurut kolom kedua, menurun: GROUPBY(Data!A2:A13{s} Data!D2:D13{s} SUM{s} {s} 0{s} -2)"),
            "header": [wilayah, unit],
            "kolom_angka": [2],
            "hasil": [[w, t] for w, t in sorted(per_wil.items(), key=lambda x: -x[1])],
            "urutan_penting": True,
            "wajib_fungsi": ["GROUPBY"],
            "pesan_lulus": ("Group, total, and sort in one formula."
                            if en else "Kelompokkan, jumlahkan, dan urutkan dalam satu rumus."),
        },
        {
            "lembar": f"{lembar}4",
            "judul": j(4, "Region by quarter", "Kota per kuartal"),
            "tugas": ("Build a cross table: regions down the side, quarters across the top, total units in each cell, with totals."
                      if en else "Buat tabel silang: kota ke bawah, kuartal ke samping, total unit di setiap sel, dengan total."),
            "petunjuk": f"PIVOTBY(Data!A2:A13{s} Data!C2:C13{s} Data!D2:D13{s} SUM)",
            "header": [f"{wilayah} / {kuartal}", "", "", ""],
            "kolom_angka": [2, 3, 4],
            "hasil": ([[None, *kuartal_urut, "Total"]]
                      + [[w, *[per_wq[(w, q)] for q in kuartal_urut], per_wil[w]] for w in sorted(per_wil)]
                      + [["Total", *[per_q[q] for q in kuartal_urut], total]]),
            "urutan_penting": True,
            "wajib_fungsi": ["PIVOTBY"],
            "pesan_lulus": ("A cross table from one formula. Add a row of data and it grows on its own."
                            if en else "Tabel silang dari satu rumus. Tambah satu baris data, tabelnya ikut membesar."),
        },
    ]


if __name__ == "__main__":
    jalankan(
        "modul-rumus-lanjutan/02-groupby",
        id_pelajaran="rumus-lanjutan-02-groupby",
        skrip="scripts/buat_soal_groupby.py",
        id=dict(
            judul="GROUPBY & PIVOTBY",
            modul_label="Modul 4 · Rumus lanjutan · Pelajaran 2",
            header=JUDUL["id"],
            data=data_lembar("id"),
            kolom_angka=[4],
            lebar_kolom=[16, 10, 10, 8],
            soal=soal("id"),
            contoh="Total unit per produk:   =GROUPBY(Data!B2:B13; Data!D2:D13; SUM)",
        ),
        en=dict(
            judul="GROUPBY & PIVOTBY",
            modul_label="Module 4 · Advanced formulas · Lesson 2",
            header=JUDUL["en"],
            data=data_lembar("en"),
            kolom_angka=[4],
            lebar_kolom=[16, 10, 10, 8],
            soal=soal("en"),
            contoh="Total units by product:   =GROUPBY(Data!B2:B13, Data!D2:D13, SUM)",
        ),
    )
