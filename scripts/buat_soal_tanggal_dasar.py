"""Membuat file soal dan kunci penilaian untuk pelajaran Tanggal adalah angka.

Jalankan dari akar repo:
    python scripts/buat_soal_tanggal_dasar.py [--bahasa en|id|semua]

Hasil:
    content/modul-tanggal-waktu/01-dasar/<bahasa>/soal.xlsx  (diunduh pengguna)
    content/modul-tanggal-waktu/01-dasar/<bahasa>/kunci.yaml (aturan penilaian, TIDAK dibagikan)

Data: 8 faktur dengan tanggal bayar dari mutasi bank (tahun/bulan/tanggal terpisah).
Spesifikasi: docs/specs/pelajaran-tanggal-dasar.md. Tanggal sebagai nomor seri: ADR 0015.
"""
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soal_umum import jalankan  # noqa: E402

# faktur, tanggal faktur, termin (hari), tanggal bayar
FAKTUR = [
    ("INV-101", date(2025, 12, 18), 30, date(2026, 1, 20)),
    ("INV-102", date(2026, 1, 5), 14, date(2026, 1, 16)),
    ("INV-103", date(2026, 1, 31), 30, date(2026, 3, 2)),
    ("INV-104", date(2026, 2, 10), 30, date(2026, 3, 20)),
    ("INV-105", date(2026, 2, 27), 14, date(2026, 3, 11)),
    ("INV-106", date(2026, 3, 2), 30, date(2026, 3, 30)),
    ("INV-107", date(2026, 3, 16), 14, date(2026, 4, 6)),
    ("INV-108", date(2026, 3, 25), 7, date(2026, 4, 3)),
]
PELANGGAN = {
    "en": ["Harbor Foods", "Bluepeak Ltd", "Cedar & Co", "Delta Print", "Evergreen Cafe", "Fjord Logistics", "Granite Labs", "Helio Studio"],
    "id": ["CV Maju Jaya", "PT Sinar Abadi", "Toko Berkah", "UD Sumber Rezeki", "PT Cahaya Timur", "CV Karya Mandiri", "Toko Sejahtera", "PT Nusa Indah"],
}
HEADER = {
    "en": ["Invoice", "Customer", "Invoice date", "Terms (days)", "Paid year", "Paid month", "Paid day"],
    "id": ["Faktur", "Pelanggan", "Tgl faktur", "Termin (hari)", "Bayar: tahun", "Bayar: bulan", "Bayar: tgl"],
}


def data(b: str) -> list[list]:
    return [[f, p, t, n, d.year, d.month, d.day] for (f, t, n, d), p in zip(FAKTUR, PELANGGAN[b])]


def soal(b: str) -> list[dict]:
    en = b == "en"
    s = "," if en else ";"
    lembar = "Task" if en else "Soal"
    tempo = [t + timedelta(days=n) for _, t, n, _ in FAKTUR]

    def j(n, a, c):
        return f"{lembar} {n} — {a if en else c}"

    return [
        {
            "lembar": f"{lembar}1",
            "judul": j(1, "Due date", "Jatuh tempo"),
            "tugas": ("Show the due date of each invoice: the invoice date plus the terms in days."
                      if en else "Tampilkan jatuh tempo setiap faktur: tanggal faktur ditambah termin dalam hari."),
            "petunjuk": ("A date is a number of days, so just add: Data!C2:C9+Data!D2:D9"
                         if en else "Tanggal adalah jumlah hari, jadi cukup dijumlah: Data!C2:C9+Data!D2:D9"),
            "header": ["Due date" if en else "Jatuh tempo"],
            "kolom_angka": [],
            "format": {1: "tanggal"},
            "hasil": [[d] for d in tempo],
            "urutan_penting": True,
            "wajib_fungsi": [],
            "pesan_lulus": ("No calendar needed: Excel counts the days for you."
                            if en else "Tanpa kalender: Excel menghitung harinya untukmu."),
        },
        {
            "lembar": f"{lembar}2",
            "judul": j(2, "Payment date", "Tanggal bayar"),
            "tugas": ("The bank export split each payment date into year, month, and day. Turn them back into one real date."
                      if en else "Ekspor mutasi bank memecah tanggal bayar menjadi tahun, bulan, dan tanggal. Satukan kembali menjadi tanggal sungguhan."),
            "petunjuk": f"DATE(Data!E2:E9{s} Data!F2:F9{s} Data!G2:G9)",
            "header": ["Paid on" if en else "Tgl bayar"],
            "kolom_angka": [],
            "format": {1: "tanggal"},
            "hasil": [[d] for *_, d in FAKTUR],
            "urutan_penting": True,
            "wajib_fungsi": ["DATE"],
            "pesan_lulus": ("DATE builds a date from its parts, and each part can be a whole column."
                            if en else "DATE menyusun tanggal dari bagian-bagiannya, dan tiap bagian boleh satu kolom utuh."),
        },
        {
            "lembar": f"{lembar}3",
            "judul": j(3, "Days late", "Hari terlambat"),
            "tugas": ("How many days after the due date was each invoice paid? Paid early gives a negative number."
                      if en else "Berapa hari setelah jatuh tempo setiap faktur dibayar? Bila dibayar lebih awal, hasilnya negatif."),
            "petunjuk": (f"Payment date minus due date: DATE(Data!E2:E9{s} Data!F2:F9{s} Data!G2:G9)-(Data!C2:C9+Data!D2:D9). If Excel shows dates, set the cells to General."
                         if en else f"Tanggal bayar dikurangi jatuh tempo: DATE(Data!E2:E9{s} Data!F2:F9{s} Data!G2:G9)-(Data!C2:C9+Data!D2:D9). Bila Excel menampilkan tanggal, ubah format selnya ke General (Umum)."),
            "header": ["Days late" if en else "Hari terlambat"],
            "kolom_angka": [1],
            "hasil": [[(d - t).days - n] for _, t, n, d in FAKTUR],
            "urutan_penting": True,
            "wajib_fungsi": ["DATE"],
            "pesan_lulus": ("A date minus a date is a number of days."
                            if en else "Tanggal dikurangi tanggal menghasilkan jumlah hari."),
        },
        {
            "lembar": f"{lembar}4",
            "judul": j(4, "Invoice year and month", "Tahun dan bulan faktur"),
            "tugas": ("Show the year and the month (as a number) of each invoice date, side by side in two columns."
                      if en else "Tampilkan tahun dan bulan (berupa angka) setiap tanggal faktur, berdampingan dalam dua kolom."),
            "petunjuk": f"HSTACK(YEAR(Data!C2:C9){s} MONTH(Data!C2:C9))",
            "header": ["Year", "Month"] if en else ["Tahun", "Bulan"],
            "kolom_angka": [],
            "hasil": [[t.year, t.month] for _, t, _, _ in FAKTUR],
            "urutan_penting": True,
            "wajib_fungsi": ["YEAR", "MONTH"],
            "pesan_lulus": ("YEAR and MONTH return plain numbers you can filter and group by."
                            if en else "YEAR dan MONTH menghasilkan angka biasa yang bisa dipakai untuk menyaring dan mengelompokkan."),
        },
    ]


if __name__ == "__main__":
    jalankan(
        "modul-tanggal-waktu/01-dasar",
        id_pelajaran="tanggal-waktu-01-dasar",
        skrip="scripts/buat_soal_tanggal_dasar.py",
        id=dict(
            judul="Tanggal adalah angka",
            modul_label="Modul 5 · Tanggal & waktu · Pelajaran 1",
            header=HEADER["id"],
            data=data("id"),
            kolom_angka=[],
            lebar_kolom=[10, 20, 13, 13, 13, 13, 12],
            format={"C": "tanggal"},
            soal=soal("id"),
            contoh="Tanggal 30 hari setelah faktur:   =Data!C2:C9+30",
        ),
        en=dict(
            judul="Dates are numbers",
            modul_label="Module 5 · Dates & times · Lesson 1",
            header=HEADER["en"],
            data=data("en"),
            kolom_angka=[],
            lebar_kolom=[10, 18, 13, 13, 11, 11, 10],
            format={"C": "tanggal"},
            soal=soal("en"),
            contoh="The date 30 days after the invoice:   =Data!C2:C9+30",
        ),
    )
