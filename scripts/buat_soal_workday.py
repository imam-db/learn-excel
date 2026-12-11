"""Membuat file soal dan kunci penilaian untuk pelajaran WORKDAY, NETWORKDAYS & WEEKDAY.

Jalankan dari akar repo:
    python scripts/buat_soal_workday.py [--bahasa en|id|semua]

Hasil:
    content/modul-tanggal-waktu/03-workday/<bahasa>/soal.xlsx  (diunduh pengguna)
    content/modul-tanggal-waktu/03-workday/<bahasa>/kunci.yaml (aturan penilaian, TIDAK dibagikan)

Data: 8 tiket layanan (tanggal masuk, SLA hari kerja, tanggal selesai) dan daftar hari libur di kolom E.
Versi id memakai libur nasional 2026 (contoh); versi en libur kantor fiktif.
Spesifikasi: docs/specs/pelajaran-workday.md. Tanggal sebagai nomor seri: ADR 0015.
"""
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soal_umum import jalankan  # noqa: E402

# tiket, tanggal masuk, SLA (hari kerja), tanggal selesai
TIKET = [
    ("T-01", date(2026, 2, 12), 3, date(2026, 2, 18)),
    ("T-02", date(2026, 2, 14), 2, date(2026, 2, 17)),
    ("T-03", date(2026, 2, 16), 5, date(2026, 2, 24)),
    ("T-04", date(2026, 3, 5), 3, date(2026, 3, 9)),
    ("T-05", date(2026, 3, 17), 4, date(2026, 3, 27)),
    ("T-06", date(2026, 3, 21), 2, date(2026, 3, 25)),
    ("T-07", date(2026, 3, 30), 5, date(2026, 4, 8)),
    ("T-08", date(2026, 4, 1), 3, date(2026, 4, 7)),
]
LIBUR = {
    # id: libur nasional 2026 (Imlek, Nyepi, Idulfitri 2 hari, Wafat Isa Almasih); 21 Maret jatuh pada Sabtu
    "id": [date(2026, 2, 17), date(2026, 3, 19), date(2026, 3, 20), date(2026, 3, 21), date(2026, 4, 3)],
    # en: libur kantor fiktif; 21 Maret jatuh pada Sabtu
    "en": [date(2026, 2, 16), date(2026, 3, 20), date(2026, 3, 21), date(2026, 4, 3), date(2026, 4, 6)],
}
HEADER = {
    "en": ["Ticket", "Opened", "SLA (work days)", "Closed", "Holidays"],
    "id": ["Tiket", "Masuk", "SLA (hari kerja)", "Selesai", "Libur nasional"],
}
RENTANG_LIBUR = "E2:E6"


def hari_kerja(d: date, libur: set, minggu_saja: bool = False) -> bool:
    akhir_pekan = {6} if minggu_saja else {5, 6}
    return d.weekday() not in akhir_pekan and d not in libur


def workday(mulai: date, n: int, libur: set) -> date:
    """Seperti WORKDAY (n > 0): maju n hari kerja; hari mulai tidak dihitung."""
    d = mulai
    while n:
        d += timedelta(days=1)
        if hari_kerja(d, libur):
            n -= 1
    return d


def networkdays(a: date, b: date, libur: set, minggu_saja: bool = False) -> int:
    """Seperti NETWORKDAYS (a <= b): hari kerja dari a sampai b, keduanya dihitung."""
    return sum(hari_kerja(a + timedelta(days=i), libur, minggu_saja) for i in range((b - a).days + 1))


def data(b: str) -> list[list]:
    libur = LIBUR[b] + [None] * (len(TIKET) - len(LIBUR[b]))
    return [[t, m, s, d, h] for (t, m, s, d), h in zip(TIKET, libur)]


def soal(b: str) -> list[dict]:
    en = b == "en"
    s = "," if en else ";"
    lembar = "Task" if en else "Soal"
    libur = set(LIBUR[b])
    L = f"Data!{RENTANG_LIBUR}"

    def j(n, a, c):
        return f"{lembar} {n} — {a if en else c}"

    return [
        {
            "lembar": f"{lembar}1",
            "judul": j(1, "SLA deadline", "Batas SLA"),
            "tugas": ("Each ticket must be closed within its SLA, counted in working days after the day it was opened. Weekends and the holidays in column E don't count. Show each deadline."
                      if en else "Setiap tiket harus selesai dalam SLA-nya, dihitung dalam hari kerja setelah hari tiket masuk. Akhir pekan dan libur nasional di kolom E tidak dihitung. Tampilkan batas waktu setiap tiket."),
            "petunjuk": f"WORKDAY(Data!B2:B9{s} Data!C2:C9{s} {L})",
            "header": ["Deadline" if en else "Batas"],
            "kolom_angka": [],
            "format": {1: "tanggal"},
            "hasil": [[workday(m, n, libur)] for _, m, n, _ in TIKET],
            "urutan_penting": True,
            "wajib_fungsi": ["WORKDAY"],
            "pesan_lulus": ("WORKDAY skips weekends and every date in the holiday list."
                            if en else "WORKDAY melewati akhir pekan dan setiap tanggal di daftar libur."),
        },
        {
            "lembar": f"{lembar}2",
            "judul": j(2, "Working days to close", "Hari kerja sampai selesai"),
            "tugas": ("How many working days does each ticket span, from the day it was opened to the day it was closed, both counted? Leave out weekends and holidays."
                      if en else "Berapa hari kerja yang dilalui setiap tiket, dari hari masuk sampai hari selesai, keduanya dihitung? Akhir pekan dan libur nasional tidak dihitung."),
            "petunjuk": f"NETWORKDAYS(Data!B2:B9{s} Data!D2:D9{s} {L})",
            "header": ["Work days" if en else "Hari kerja"],
            "kolom_angka": [1],
            "hasil": [[networkdays(m, d, libur)] for _, m, _, d in TIKET],
            "urutan_penting": True,
            "wajib_fungsi": ["NETWORKDAYS"],
            "pesan_lulus": ("NETWORKDAYS counts both the first and the last day."
                            if en else "NETWORKDAYS menghitung hari pertama dan hari terakhir."),
        },
        {
            "lembar": f"{lembar}3",
            "judul": j(3, "Six-day week", "Enam hari kerja"),
            "tugas": ("The support team also works on Saturdays; only Sunday is off. Count the working days again, from opened to closed, still leaving out the holidays."
                      if en else "Tim layanan juga bekerja hari Sabtu; hanya Minggu yang libur. Hitung lagi hari kerjanya, dari masuk sampai selesai, tetap tanpa libur nasional."),
            "petunjuk": (f"In NETWORKDAYS.INTL, weekend code 11 means only Sunday is off: NETWORKDAYS.INTL(Data!B2:B9{s} Data!D2:D9{s} 11{s} {L})"
                         if en else f"Di NETWORKDAYS.INTL, kode akhir pekan 11 berarti hanya Minggu yang libur: NETWORKDAYS.INTL(Data!B2:B9{s} Data!D2:D9{s} 11{s} {L})"),
            "header": ["Work days (6/wk)" if en else "Hari kerja (6 hari)"],
            "kolom_angka": [1],
            "hasil": [[networkdays(m, d, libur, minggu_saja=True)] for _, m, _, d in TIKET],
            "urutan_penting": True,
            "wajib_fungsi": ["NETWORKDAYS.INTL"],
            "pesan_lulus": ("The .INTL versions let you choose which days are the weekend."
                            if en else "Versi .INTL membuatmu bisa memilih hari apa saja yang termasuk akhir pekan."),
        },
        {
            "lembar": f"{lembar}4",
            "judul": j(4, "Opened at the weekend", "Masuk di akhir pekan"),
            "tugas": ("List the tickets (column A) that were opened on a Saturday or a Sunday."
                      if en else "Tampilkan tiket (kolom A) yang masuk pada hari Sabtu atau Minggu."),
            "petunjuk": (f"With return_type 2, WEEKDAY gives Monday = 1 … Sunday = 7, so the weekend is > 5: FILTER(Data!A2:A9{s} WEEKDAY(Data!B2:B9{s} 2)>5)"
                         if en else f"Dengan return_type 2, WEEKDAY memberi Senin = 1 … Minggu = 7, jadi akhir pekan adalah > 5: FILTER(Data!A2:A9{s} WEEKDAY(Data!B2:B9{s} 2)>5)"),
            "header": ["Ticket" if en else "Tiket"],
            "kolom_angka": [],
            "hasil": [[t] for t, m, _, _ in TIKET if m.weekday() >= 5],
            "urutan_penting": True,
            "wajib_fungsi": ["FILTER", "WEEKDAY"],
            "pesan_lulus": ("WEEKDAY turns a date into a day number you can filter on."
                            if en else "WEEKDAY mengubah tanggal menjadi nomor hari yang bisa dipakai menyaring."),
        },
    ]


if __name__ == "__main__":
    jalankan(
        "modul-tanggal-waktu/03-workday",
        id_pelajaran="tanggal-waktu-03-workday",
        skrip="scripts/buat_soal_workday.py",
        id=dict(
            judul="WORKDAY, NETWORKDAYS & WEEKDAY",
            modul_label="Modul 5 · Tanggal & waktu · Pelajaran 3",
            header=HEADER["id"],
            data=data("id"),
            kolom_angka=[],
            lebar_kolom=[9, 13, 17, 13, 16],
            format={"B": "tanggal", "D": "tanggal", "E": "tanggal"},
            soal=soal("id"),
            contoh="Hari kerja ke-3 setelah tiket masuk:   =WORKDAY(Data!B2:B9; 3; Data!E2:E6)",
        ),
        en=dict(
            judul="WORKDAY, NETWORKDAYS & WEEKDAY",
            modul_label="Module 5 · Dates & times · Lesson 3",
            header=HEADER["en"],
            data=data("en"),
            kolom_angka=[],
            lebar_kolom=[9, 13, 17, 13, 13],
            format={"B": "tanggal", "D": "tanggal", "E": "tanggal"},
            soal=soal("en"),
            contoh="The 3rd working day after the ticket was opened:   =WORKDAY(Data!B2:B9, 3, Data!E2:E6)",
        ),
    )
