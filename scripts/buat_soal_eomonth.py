"""Membuat file soal dan kunci penilaian untuk pelajaran EDATE, EOMONTH & deret tanggal.

Jalankan dari akar repo:
    python scripts/buat_soal_eomonth.py [--bahasa en|id|semua]

Hasil:
    content/modul-tanggal-waktu/02-eomonth/<bahasa>/soal.xlsx  (diunduh pengguna)
    content/modul-tanggal-waktu/02-eomonth/<bahasa>/kunci.yaml (aturan penilaian, TIDAK dibagikan)

Data: 8 kontrak sewa. Spesifikasi: docs/specs/pelajaran-eomonth.md. Tanggal sebagai nomor seri: ADR 0015.
"""
import calendar
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soal_umum import jalankan  # noqa: E402

# kontrak, tanggal mulai, lama (bulan)
KONTRAK = [
    ("L-01", date(2025, 4, 15), 12),
    ("L-02", date(2025, 7, 1), 24),
    ("L-03", date(2025, 10, 31), 6),
    ("L-04", date(2025, 11, 20), 12),
    ("L-05", date(2026, 1, 31), 2),
    ("L-06", date(2026, 2, 1), 12),
    ("L-07", date(2026, 3, 10), 3),
    ("L-08", date(2026, 5, 15), 12),
]
PENYEWA = {
    "en": ["Brightline Dental", "Copperleaf Books", "Northgate Gym", "Parkside Florist", "Quayside Pop-up", "Riverbend Tailors", "Sunlit Yoga", "Tidewater Deli"],
    "id": ["Klinik Gigi Senyum", "Toko Buku Pelita", "Gym Prima", "Toko Bunga Melati", "Bazar Kilat", "Penjahit Rapi", "Studio Yoga Damai", "Warung Sari Rasa"],
}
SEWA = {
    "en": [1200, 950, 1500, 800, 2000, 1100, 1750, 900],
    "id": [4500000, 3500000, 6000000, 2750000, 8000000, 4000000, 7000000, 3250000],
}
HEADER = {
    "en": ["Contract", "Tenant", "Start date", "Months", "Monthly rent"],
    "id": ["Kontrak", "Penyewa", "Tgl mulai", "Lama (bulan)", "Sewa/bulan"],
}
BARIS_JADWAL = 5  # indeks KONTRAK untuk L-06 (baris 7 di lembar Data)


def edate(d: date, n: int) -> date:
    """Seperti EDATE di Excel: tanggal yang melebihi panjang bulan tujuan menjadi akhir bulan itu."""
    b = d.month - 1 + n
    y, m = d.year + b // 12, b % 12 + 1
    return date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


def akhir_bulan(d: date) -> date:
    return date(d.year, d.month, calendar.monthrange(d.year, d.month)[1])


def data(b: str) -> list[list]:
    return [[k, p, t, n, s] for (k, t, n), p, s in zip(KONTRAK, PENYEWA[b], SEWA[b])]


def soal(b: str) -> list[dict]:
    en = b == "en"
    s = "," if en else ";"
    lembar = "Task" if en else "Soal"
    akhir = [edate(t, n) - timedelta(days=1) for _, t, n in KONTRAK]
    _, t6, n6 = KONTRAK[BARIS_JADWAL]

    def j(n, a, c):
        return f"{lembar} {n} — {a if en else c}"

    return [
        {
            "lembar": f"{lembar}1",
            "judul": j(1, "End date", "Tanggal akhir"),
            "tugas": ("Show the end date of each contract: the day before the same date, the given number of months later. A 12-month lease from 15 Apr 2025 ends on 14 Apr 2026."
                      if en else "Tampilkan tanggal akhir setiap kontrak: sehari sebelum tanggal yang sama, sekian bulan kemudian. Sewa 12 bulan sejak 15 Apr 2025 berakhir 14 Apr 2026."),
            "petunjuk": f"EDATE(Data!C2:C9{s} Data!D2:D9)-1",
            "header": ["End date" if en else "Tgl akhir"],
            "kolom_angka": [],
            "format": {1: "tanggal"},
            "hasil": [[d] for d in akhir],
            "urutan_penting": True,
            "wajib_fungsi": ["EDATE"],
            "pesan_lulus": ("EDATE counts whole months, whatever their length."
                            if en else "EDATE menghitung bulan utuh, berapa pun panjang bulannya."),
        },
        {
            "lembar": f"{lembar}2",
            "judul": j(2, "First bill", "Tagihan pertama"),
            "tugas": ("Rent is billed from the 1st of the month after the start date. Show that first billing date for each contract."
                      if en else "Sewa ditagih mulai tanggal 1 bulan setelah tanggal mulai. Tampilkan tanggal tagihan pertama itu untuk setiap kontrak."),
            "petunjuk": (f"The end of the start month, plus one day: EOMONTH(Data!C2:C9{s} 0)+1"
                         if en else f"Akhir bulan tanggal mulai, ditambah satu hari: EOMONTH(Data!C2:C9{s} 0)+1"),
            "header": ["First bill" if en else "Tagihan pertama"],
            "kolom_angka": [],
            "format": {1: "tanggal"},
            "hasil": [[akhir_bulan(t) + timedelta(days=1)] for _, t, _ in KONTRAK],
            "urutan_penting": True,
            "wajib_fungsi": ["EOMONTH"],
            "pesan_lulus": ("EOMONTH(date, 0)+1 is always the 1st of the next month."
                            if en else "EOMONTH(tanggal; 0)+1 selalu tanggal 1 bulan berikutnya."),
        },
        {
            "lembar": f"{lembar}3",
            "judul": j(3, "Billing schedule", "Jadwal tagihan"),
            "tugas": ("Contract L-06 (row 7 of Data) is billed on the same day of every month, starting on its start date. List all its billing dates, one per month for the whole contract, with one formula."
                      if en else "Kontrak L-06 (baris 7 lembar Data) ditagih pada tanggal yang sama setiap bulan, mulai tanggal mulainya. Tampilkan semua tanggal tagihannya, satu per bulan selama masa kontrak, dengan satu rumus."),
            "petunjuk": (f"SEQUENCE makes the month offsets 0, 1, 2, …: EDATE(Data!C7{s} SEQUENCE(Data!D7{s}{s} 0))"
                         if en else f"SEQUENCE membuat pergeseran bulan 0, 1, 2, …: EDATE(Data!C7{s} SEQUENCE(Data!D7{s}{s} 0))"),
            "header": ["Bill date" if en else "Tgl tagihan"],
            "kolom_angka": [],
            "format": {1: "tanggal"},
            "hasil": [[edate(t6, i)] for i in range(n6)],
            "urutan_penting": True,
            "wajib_fungsi": ["EDATE", "SEQUENCE"],
            "pesan_lulus": ("One formula, a whole schedule. Change D7 and it grows or shrinks."
                            if en else "Satu rumus, satu jadwal utuh. Ubah D7, jadwalnya ikut memanjang atau memendek."),
        },
        {
            "lembar": f"{lembar}4",
            "judul": j(4, "Ending in Q2 2026", "Berakhir di kuartal 2 2026"),
            "tugas": ("List the contracts (column A) whose end date falls between 1 April and 30 June 2026, inclusive."
                      if en else "Tampilkan kontrak (kolom A) yang tanggal akhirnya jatuh antara 1 April dan 30 Juni 2026, termasuk kedua tanggal itu."),
            "petunjuk": (f"End date as in Task 1; compare it with DATE(2026{s}4{s}1) and DATE(2026{s}6{s}30), and join the two conditions with *. LET avoids writing the end date twice."
                         if en else f"Tanggal akhir seperti Soal 1; bandingkan dengan DATE(2026{s}4{s}1) dan DATE(2026{s}6{s}30), lalu gabungkan kedua syarat dengan *. LET membuat tanggal akhir cukup ditulis sekali."),
            "header": ["Contract" if en else "Kontrak"],
            "kolom_angka": [],
            "hasil": [[k] for (k, _, _), a in zip(KONTRAK, akhir) if date(2026, 4, 1) <= a <= date(2026, 6, 30)],
            "urutan_penting": True,
            "wajib_fungsi": ["FILTER", "EDATE"],
            "pesan_lulus": ("Compare dates with DATE, not with text, and FILTER does the rest."
                            if en else "Bandingkan tanggal dengan DATE, bukan dengan teks, lalu FILTER menyelesaikan sisanya."),
        },
    ]


if __name__ == "__main__":
    jalankan(
        "modul-tanggal-waktu/02-eomonth",
        id_pelajaran="tanggal-waktu-02-eomonth",
        skrip="scripts/buat_soal_eomonth.py",
        id=dict(
            judul="EDATE, EOMONTH & deret tanggal",
            modul_label="Modul 5 · Tanggal & waktu · Pelajaran 2",
            header=HEADER["id"],
            data=data("id"),
            kolom_angka=[5],
            lebar_kolom=[10, 22, 13, 13, 14],
            format={"C": "tanggal"},
            soal=soal("id"),
            contoh="Akhir bulan tanggal mulai:   =EOMONTH(Data!C2:C9; 0)",
        ),
        en=dict(
            judul="EDATE, EOMONTH & date series",
            modul_label="Module 5 · Dates & times · Lesson 2",
            header=HEADER["en"],
            data=data("en"),
            kolom_angka=[5],
            lebar_kolom=[10, 20, 13, 10, 14],
            format={"C": "tanggal"},
            soal=soal("en"),
            contoh="End of the start month:   =EOMONTH(Data!C2:C9, 0)",
        ),
    )
