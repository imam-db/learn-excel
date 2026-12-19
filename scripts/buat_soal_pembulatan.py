"""Membuat file soal dan kunci penilaian untuk pelajaran Pembulatan & angka.

Jalankan dari akar repo:
    python scripts/buat_soal_pembulatan.py [--bahasa en|id|semua]

Hasil:
    content/modul-angka-keuangan/01-pembulatan/<bahasa>/soal.xlsx  (diunduh pengguna)
    content/modul-angka-keuangan/01-pembulatan/<bahasa>/kunci.yaml (aturan penilaian, TIDAK dibagikan)

Data: 8 baris pesanan toko (barang, jumlah, harga satuan, diskon, isi per dus).
Versi id memakai rupiah (dibulatkan ke rupiah penuh), versi en memakai dolar (dibulatkan ke sen).
Spesifikasi: docs/specs/pelajaran-pembulatan.md.
"""
import math
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soal_umum import jalankan  # noqa: E402

# jumlah, harga id (rupiah), harga en (dolar), diskon, isi per dus
BARIS = [
    (50, 52625, 9.79, 0.075, 12),
    (20, 9375, 4.85, 0.05, 24),
    (47, 30875, 6.45, 0.125, 6),
    (36, 103750, 23.19, 0.1, 12),
    (39, 15875, 2.65, 0.15, 24),
    (53, 20350, 6.45, 0, 6),
    (23, 62375, 14.85, 0.075, 12),
    (32, 25250, 7.85, 0.125, 6),
]
BARANG = {
    "id": ["Kopi bubuk 250 g", "Teh celup isi 25", "Gula aren cair", "Madu hutan 500 ml",
           "Keripik singkong", "Sambal botol", "Kacang mete 250 g", "Dodol garut"],
    "en": ["Ground coffee 250 g", "Tea bags, 25 pack", "Palm syrup", "Wild honey 500 ml",
           "Cassava chips", "Chili sauce", "Cashews 250 g", "Coconut fudge"],
}
HEADER = {
    "en": ["Item", "Qty", "Unit price", "Discount", "Per box"],
    "id": ["Barang", "Jumlah", "Harga satuan", "Diskon", "Isi per dus"],
}
# id: rupiah penuh, kelipatan harga Rp500; en: sen, kelipatan $0.05
DIGIT = {"id": 0, "en": 2}
KELIPATAN = {"id": 500, "en": 0.05}


def harga(b, row):
    return row[1] if b == "id" else row[2]


def bulat(x: float, k: int) -> float:
    """ROUND Excel: setengah menjauhi nol pada 15 digit bermakna."""
    d = Decimal(format(x, ".15g")).quantize(Decimal(1).scaleb(-k), rounding=ROUND_HALF_UP)
    return float(d)


def kelipatan_atas(x: float, k: float) -> float:
    return float(Decimal(str(math.ceil(round(x / k, 9)))) * Decimal(str(k)))


def data(b: str) -> list[list]:
    return [[BARANG[b][i], r[0], harga(b, r), r[3], r[4]] for i, r in enumerate(BARIS)]


def mentah(b):
    return [r[0] * harga(b, r) * (1 - r[3]) for r in BARIS]


def soal(b: str) -> list[dict]:
    en = b == "en"
    s = "," if en else ";"
    lembar = "Task" if en else "Soal"
    k, kel = DIGIT[b], KELIPATAN[b]
    baris = [bulat(x, k) for x in mentah(b)]
    rak = [kelipatan_atas(harga(b, r) * (1 - r[3]), kel) for r in BARIS]
    dus = [math.ceil(r[0] / r[4]) for r in BARIS]
    angka = {"kolom_angka": [1]} if not en else {"kolom_angka": [], "format": {1: "desimal"}}

    def j(n, a, c):
        return f"{lembar} {n} — {a if en else c}"

    return [
        {
            "lembar": f"{lembar}1",
            "judul": j(1, "Line totals", "Total per baris"),
            "tugas": ("Show the total of each order line: Qty × Unit price, minus the discount, rounded to cents (2 decimals)."
                      if en else "Tampilkan total setiap baris pesanan: Jumlah × Harga satuan, dikurangi diskon, dibulatkan ke rupiah penuh (tanpa desimal)."),
            "petunjuk": (f"ROUND(Data!B2:B9*Data!C2:C9*(1-Data!D2:D9){s} {k})"),
            "header": ["Total"],
            **angka,
            "hasil": [[x] for x in baris],
            "urutan_penting": True,
            "toleransi": 0.001,  # selisih satu sen/rupiah harus terdeteksi
            "wajib_fungsi": ["ROUND"],
            "pesan_lulus": ("Rounding each line keeps the invoice in whole cents."
                            if en else "Membulatkan setiap baris membuat faktur berisi rupiah penuh."),
        },
        {
            "lembar": f"{lembar}2",
            "judul": j(2, "Shelf price", "Harga rak"),
            "tugas": ("The shelf price is the unit price after discount, rounded UP to a multiple of $0.05. Show it for every item."
                      if en else "Harga rak adalah harga satuan setelah diskon, dibulatkan KE ATAS ke kelipatan Rp500. Tampilkan untuk setiap barang."),
            "petunjuk": f"CEILING(Data!C2:C9*(1-Data!D2:D9){s} {kel})",
            "header": ["Shelf price" if en else "Harga rak"],
            **angka,
            "hasil": [[x] for x in rak],
            "urutan_penting": True,
            "toleransi": 0.001,  # selisih satu sen/rupiah harus terdeteksi
            "wajib_fungsi": ["CEILING"],
            "pesan_lulus": ("CEILING rounds up to any multiple, not just to decimal places."
                            if en else "CEILING membulatkan ke atas ke kelipatan apa pun, bukan hanya ke jumlah desimal."),
        },
        {
            "lembar": f"{lembar}3",
            "judul": j(3, "Boxes to ship", "Dus yang dikirim"),
            "tugas": ("Goods ship in full boxes only. Show how many boxes each line needs (a part box counts as a whole box)."
                      if en else "Barang hanya dikirim dalam dus utuh. Tampilkan berapa dus yang dibutuhkan setiap baris (sisa sebagian tetap dihitung satu dus)."),
            "petunjuk": f"ROUNDUP(Data!B2:B9/Data!E2:E9{s} 0)",
            "header": ["Boxes" if en else "Dus"],
            "kolom_angka": [],
            "hasil": [[x] for x in dus],
            "urutan_penting": True,
            "toleransi": 0.001,  # selisih satu sen/rupiah harus terdeteksi
            "wajib_fungsi": ["ROUNDUP"],
            "pesan_lulus": ("ROUNDUP always goes away from zero, so 2.1 boxes becomes 3."
                            if en else "ROUNDUP selalu menjauhi nol, jadi 2,1 dus menjadi 3."),
        },
        {
            "lembar": f"{lembar}4",
            "judul": j(4, "Invoice total", "Total faktur"),
            "tugas": ("Show the invoice total in one cell: the sum of the line totals, each rounded to cents first, exactly as the lines on the invoice."
                      if en else "Tampilkan total faktur dalam satu sel: jumlah total per baris yang masing-masing sudah dibulatkan ke rupiah penuh, persis seperti baris di faktur."),
            "petunjuk": f"SUM(ROUND(Data!B2:B9*Data!C2:C9*(1-Data!D2:D9){s} {k}))",
            "header": ["Total"],
            **angka,
            "hasil": [[bulat(sum(baris), k)]],
            "urutan_penting": True,
            "toleransi": 0.001,  # selisih satu sen/rupiah harus terdeteksi
            "wajib_fungsi": ["SUM", "ROUND"],
            "pesan_lulus": ("Round first, then add: the total matches the invoice lines."
                            if en else "Bulatkan dulu, baru jumlahkan: totalnya cocok dengan baris faktur."),
        },
    ]


if __name__ == "__main__":
    if "--periksa" in sys.argv:
        for b in ("id", "en"):
            k = DIGIT[b]
            m = mentah(b)
            print(b, "mentah", [format(x, ".6f") for x in m])
            print(b, "baris", [bulat(x, k) for x in m])
            print(b, "SUM(ROUND)", bulat(sum(bulat(x, k) for x in m), k), "ROUND(SUM)", bulat(sum(m), k))
            print(b, "rak", [kelipatan_atas(harga(b, r) * (1 - r[3]), KELIPATAN[b]) for r in BARIS])
            print(b, "dus", [math.ceil(r[0] / r[4]) for r in BARIS])
            seri = [x * 10 ** k for x in m]
            print(b, "dekat .5?", [round(abs(x - math.floor(x) - 0.5), 6) for x in seri])
        sys.exit()
    jalankan(
        "modul-angka-keuangan/01-pembulatan",
        id_pelajaran="angka-keuangan-01-pembulatan",
        skrip="scripts/buat_soal_pembulatan.py",
        id=dict(
            judul="Pembulatan & angka",
            modul_label="Modul 6 · Angka & keuangan · Pelajaran 1",
            header=HEADER["id"],
            data=data("id"),
            kolom_angka=[3],
            lebar_kolom=[20, 9, 14, 9, 11],
            format={"D": "persen"},
            soal=soal("id"),
            contoh="Harga setelah diskon:   =Data!C2:C9*(1-Data!D2:D9)",
        ),
        en=dict(
            judul="Rounding & numbers",
            modul_label="Module 6 · Numbers & money · Lesson 1",
            header=HEADER["en"],
            data=data("en"),
            kolom_angka=[],
            lebar_kolom=[20, 7, 11, 10, 9],
            format={"D": "persen"},
            soal=soal("en"),
            contoh="Price after discount:   =Data!C2:C9*(1-Data!D2:D9)",
        ),
    )
