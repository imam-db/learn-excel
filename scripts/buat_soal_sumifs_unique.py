"""Membuat file soal dan kunci penilaian untuk pelajaran SUMIFS + UNIQUE vs PivotTable.

Jalankan dari akar repo:
    python scripts/buat_soal_sumifs_unique.py [--bahasa en|id|semua]

Hasil:
    content/modul-migrasi-365/03-sumifs-unique-pivot/<bahasa>/soal.xlsx  (diunduh pengguna)
    content/modul-migrasi-365/03-sumifs-unique-pivot/<bahasa>/kunci.yaml (aturan penilaian, TIDAK dibagikan)

Laporan ringkas yang dulu dibuat dengan PivotTable (atau SUMIF dengan daftar yang diketik manual)
dibuat ulang dengan rumus: UNIQUE untuk daftar, SUMIFS dengan kriteria berupa array.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soal_umum import jalankan  # noqa: E402

HEADER = ["Wilayah", "Produk", "Bulan", "Nilai"]
DATA = [
    ["Jawa Barat", "Kopi", "Jan", 4500000],
    ["Jawa Timur", "Teh", "Jan", 2100000],
    ["Bali", "Kopi", "Jan", 3200000],
    ["Jawa Barat", "Gula", "Jan", 1800000],
    ["Jawa Timur", "Kopi", "Jan", 3900000],
    ["Bali", "Teh", "Jan", 1500000],
    ["Jawa Barat", "Teh", "Feb", 2400000],
    ["Jawa Timur", "Gula", "Feb", 2000000],
    ["Bali", "Kopi", "Feb", 3600000],
    ["Jawa Barat", "Kopi", "Feb", 5100000],
    ["Jawa Timur", "Teh", "Feb", 2300000],
    ["Bali", "Gula", "Feb", 1200000],
]


def unik(kol):
    out = []
    for r in DATA:
        if r[kol] not in out:
            out.append(r[kol])
    return out


def total(**syarat):
    kol = {"wilayah": 0, "produk": 1, "bulan": 2}
    return sum(r[3] for r in DATA if all(r[kol[k]] == v for k, v in syarat.items()))


WILAYAH, PRODUK, BULAN = unik(0), unik(1), unik(2)

SOAL = [
    {
        "lembar": "Soal1",
        "judul": "Soal 1 — Total per wilayah",
        "tugas": "Dulu laporan ini dibuat dengan PivotTable. Buat ulang dengan SATU rumus: kolom pertama daftar wilayah (tanpa dobel), kolom kedua total Nilai tiap wilayah.",
        "petunjuk": "HSTACK(UNIQUE(Data!A2:A13);SUMIFS(Data!D2:D13;Data!A2:A13;UNIQUE(Data!A2:A13))).",
        "header": ["Wilayah", "Total"],
        "kolom_angka": [2],
        "hasil": [[w, total(wilayah=w)] for w in WILAYAH],
        "urutan_penting": False,
        "wajib_fungsi": ["UNIQUE", "SUMIFS"],
        "pesan_lulus": "Ubah satu angka di Data: laporan ini langsung ikut berubah, tanpa Refresh.",
    },
    {
        "lembar": "Soal2",
        "judul": "Soal 2 — Produk terlaris",
        "tugas": "Tampilkan daftar produk dan total Nilainya, urut dari total TERBESAR.",
        "petunjuk": "Bungkus tabel dua kolom dengan SORT, urutkan kolom ke-2 menurun: SORT(HSTACK(UNIQUE(...);SUMIFS(...));2;-1).",
        "header": ["Produk", "Total"],
        "kolom_angka": [2],
        "hasil": sorted(([p, total(produk=p)] for p in PRODUK), key=lambda r: -r[1]),
        "urutan_penting": True,
        "wajib_fungsi": ["SUMIFS", "SORT"],
        "pesan_lulus": "Peringkat produk yang selalu mutakhir.",
    },
    {
        "lembar": "Soal3",
        "judul": "Soal 3 — Februari per wilayah",
        "tugas": "Tampilkan daftar wilayah dan total Nilai bulan Feb saja untuk tiap wilayah.",
        "petunjuk": "Tambahkan pasangan kriteria kedua: SUMIFS(Data!D2:D13;Data!A2:A13;UNIQUE(Data!A2:A13);Data!C2:C13;\"Feb\").",
        "header": ["Wilayah", "Feb"],
        "kolom_angka": [2],
        "hasil": [[w, total(wilayah=w, bulan="Feb")] for w in WILAYAH],
        "urutan_penting": False,
        "wajib_fungsi": ["UNIQUE", "SUMIFS"],
        "pesan_lulus": "Dua syarat sekaligus, tetap satu rumus.",
    },
    {
        "lembar": "Soal4",
        "judul": "Soal 4 — Matriks wilayah × bulan",
        "tugas": "Buat isi tabel silang seperti PivotTable: baris = wilayah (urutan seperti di data: Jawa Barat, Jawa Timur, Bali), kolom = bulan (Jan, Feb), isi = total Nilai. Hasilnya 3 baris × 2 kolom.",
        "petunjuk": "Kriteria wilayah tegak (UNIQUE), kriteria bulan mendatar (TRANSPOSE(UNIQUE(...))): SUMIFS(Data!D2:D13;Data!A2:A13;UNIQUE(Data!A2:A13);Data!C2:C13;TRANSPOSE(UNIQUE(Data!C2:C13))).",
        "header": BULAN,
        "kolom_angka": [1, 2],
        "hasil": [[total(wilayah=w, bulan=b) for b in BULAN] for w in WILAYAH],
        "urutan_penting": True,
        "wajib_fungsi": ["SUMIFS"],
        "pesan_lulus": "Tabel silang dari satu rumus: inilah PivotTable versi rumus.",
    },
]

assert SOAL[3]["hasil"] == [[6300000, 7500000], [6000000, 4300000], [4700000, 4800000]]

if __name__ == "__main__":
    jalankan(
        "modul-migrasi-365/03-sumifs-unique-pivot",
        id_pelajaran="migrasi-365-03-sumifs-unique-pivot",
        skrip="scripts/buat_soal_sumifs_unique.py",
        id=dict(
            judul="SUMIFS + UNIQUE vs PivotTable",
            modul_label="Modul 3 · Migrasi ke 365 · Pelajaran 3",
            header=HEADER,
            data=DATA,
            kolom_angka=[4],
            lebar_kolom=[12, 9, 7, 12],
            soal=SOAL,
            contoh="Total Nilai Bali:   =SUMIFS(Data!D2:D13; Data!A2:A13; \"Bali\")",
        ),
    )
