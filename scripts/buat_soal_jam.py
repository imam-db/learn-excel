"""Membuat file soal dan kunci penilaian untuk pelajaran Jam dan durasi.

Jalankan dari akar repo:
    python scripts/buat_soal_jam.py [--bahasa en|id|semua]

Hasil:
    content/modul-tanggal-waktu/04-jam/<bahasa>/soal.xlsx  (diunduh pengguna)
    content/modul-tanggal-waktu/04-jam/<bahasa>/kunci.yaml (aturan penilaian, TIDAK dibagikan)

Data: absensi 10 shift (nama, tanggal, jam masuk, jam keluar), termasuk shift malam yang melewati tengah malam.
Spesifikasi: docs/specs/pelajaran-jam.md. Jam sebagai pecahan hari: ADR 0015.
"""
import sys
from datetime import date, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soal_umum import jalankan  # noqa: E402

# orang (indeks nama), tanggal, masuk, keluar
SHIFT = [
    (0, date(2026, 3, 2), time(8, 0), time(17, 15)),
    (1, date(2026, 3, 2), time(22, 0), time(6, 30)),
    (2, date(2026, 3, 2), time(9, 15), time(18, 45)),
    (0, date(2026, 3, 3), time(7, 45), time(16, 0)),
    (1, date(2026, 3, 3), time(21, 30), time(7, 0)),
    (2, date(2026, 3, 3), time(8, 30), time(17, 30)),
    (0, date(2026, 3, 4), time(8, 10), time(19, 20)),
    (1, date(2026, 3, 4), time(14, 0), time(22, 30)),
    (2, date(2026, 3, 4), time(10, 0), time(16, 40)),
    (0, date(2026, 3, 5), time(8, 5), time(17, 5)),
]
NAMA = {"en": ["Ava", "Ben", "Chen"], "id": ["Ayu", "Bima", "Citra"]}
HEADER = {
    "en": ["Name", "Date", "In", "Out"],
    "id": ["Nama", "Tanggal", "Masuk", "Keluar"],
}
JAM_NORMAL = 8


def menit(t: time) -> int:
    return t.hour * 60 + t.minute


def durasi_jam(masuk: time, keluar: time) -> float:
    """Jam kerja; shift yang melewati tengah malam ditambah 24 jam (seperti MOD(keluar-masuk;1)*24)."""
    return ((menit(keluar) - menit(masuk)) % (24 * 60)) / 60


def durasi_waktu(masuk: time, keluar: time) -> time:
    m = (menit(keluar) - menit(masuk)) % (24 * 60)
    return time(m // 60, m % 60)


def data(b: str) -> list[list]:
    return [[NAMA[b][o], d, i, k] for o, d, i, k in SHIFT]


def soal(b: str) -> list[dict]:
    en = b == "en"
    s = "," if en else ";"
    lembar = "Task" if en else "Soal"
    jam = [durasi_jam(i, k) for _, _, i, k in SHIFT]
    total = {n: sum(h for (o, *_), h in zip(SHIFT, jam) if NAMA[b][o] == n) for n in NAMA[b]}

    def j(n, a, c):
        return f"{lembar} {n} — {a if en else c}"

    return [
        {
            "lembar": f"{lembar}1",
            "judul": j(1, "Shift length", "Lama shift"),
            "tugas": ("Show how long each shift lasted, as a time (e.g. 09:15). Some shifts run past midnight: their Out time is smaller than their In time."
                      if en else "Tampilkan lama setiap shift sebagai jam (mis. 09:15). Sebagian shift melewati tengah malam: jam keluarnya lebih kecil dari jam masuknya."),
            "petunjuk": (f"Out minus In gives a negative number for night shifts. MOD(…{s} 1) wraps it into one day: MOD(Data!D2:D11-Data!C2:C11{s} 1)"
                         if en else f"Keluar dikurangi masuk bernilai negatif untuk shift malam. MOD(…{s} 1) membungkusnya ke dalam satu hari: MOD(Data!D2:D11-Data!C2:C11{s} 1)"),
            "header": ["Length" if en else "Lama"],
            "kolom_angka": [],
            "format": {1: "jam"},
            "hasil": [[durasi_waktu(i, k)] for _, _, i, k in SHIFT],
            "urutan_penting": True,
            "wajib_fungsi": ["MOD"],
            "pesan_lulus": ("MOD(…, 1) keeps only the part of a day, so midnight is no problem."
                            if en else "MOD(…; 1) hanya menyisakan bagian hari, jadi tengah malam bukan masalah."),
        },
        {
            "lembar": f"{lembar}2",
            "judul": j(2, "Hours as a number", "Jam sebagai angka"),
            "tugas": ("Payroll needs hours as a decimal number: 9:15 is 9.25 hours. Show the hours worked in each shift, night shifts included."
                      if en else "Penggajian butuh jam dalam angka desimal: 9:15 adalah 9,25 jam. Tampilkan jam kerja setiap shift, termasuk shift malam."),
            "petunjuk": (f"A day has 24 hours, so multiply the time by 24: MOD(Data!D2:D11-Data!C2:C11{s} 1)*24"
                         if en else f"Sehari ada 24 jam, jadi kalikan jamnya dengan 24: MOD(Data!D2:D11-Data!C2:C11{s} 1)*24"),
            "header": ["Hours" if en else "Jam"],
            "kolom_angka": [],
            "format": {1: "desimal"},
            "hasil": [[h] for h in jam],
            "urutan_penting": True,
            "wajib_fungsi": ["MOD"],
            "pesan_lulus": ("Times are fractions of a day; ×24 turns them into hours."
                            if en else "Jam adalah pecahan hari; ×24 mengubahnya menjadi jam."),
        },
        {
            "lembar": f"{lembar}3",
            "judul": j(3, "Overtime", "Lembur"),
            "tugas": (f"Hours above {JAM_NORMAL} in a shift are overtime. Show the overtime hours of each shift as a decimal number, or 0 when there is none."
                      if en else f"Jam di atas {JAM_NORMAL} dalam satu shift dihitung lembur. Tampilkan jam lembur setiap shift dalam angka desimal, atau 0 bila tidak ada."),
            "petunjuk": (f"Name the hours with LET, then IF: LET(h{s} MOD(Data!D2:D11-Data!C2:C11{s} 1)*24{s} IF(h>{JAM_NORMAL}{s} h-{JAM_NORMAL}{s} 0))"
                         if en else f"Namai jamnya dengan LET, lalu IF: LET(h{s} MOD(Data!D2:D11-Data!C2:C11{s} 1)*24{s} IF(h>{JAM_NORMAL}{s} h-{JAM_NORMAL}{s} 0))"),
            "header": ["Overtime" if en else "Lembur"],
            "kolom_angka": [],
            "format": {1: "desimal"},
            "hasil": [[max(0, h - JAM_NORMAL)] for h in jam],
            "urutan_penting": True,
            "wajib_fungsi": ["MOD", "IF"],
            "pesan_lulus": ("IF works row by row, so every shift gets its own overtime."
                            if en else "IF bekerja per baris, jadi setiap shift mendapat lemburnya sendiri."),
        },
        {
            "lembar": f"{lembar}4",
            "judul": j(4, "Hours per person", "Jam per orang"),
            "tugas": ("Show the total hours worked by each person, one row per name, with a grand total at the bottom."
                      if en else "Tampilkan total jam kerja setiap orang, satu baris per nama, dengan total keseluruhan di bawahnya."),
            "petunjuk": f"GROUPBY(Data!A2:A11{s} MOD(Data!D2:D11-Data!C2:C11{s} 1)*24{s} SUM)",
            "header": ["Name" if en else "Nama", "Hours" if en else "Jam"],
            "kolom_angka": [],
            "format": {2: "desimal"},
            "hasil": [[n, total[n]] for n in sorted(total)] + [["Total", sum(jam)]],
            "urutan_penting": True,
            "wajib_fungsi": ["GROUPBY", "MOD"],
            "pesan_lulus": ("GROUPBY sums the hours per person in one formula."
                            if en else "GROUPBY menjumlah jam per orang dalam satu rumus."),
        },
    ]


if __name__ == "__main__":
    jalankan(
        "modul-tanggal-waktu/04-jam",
        id_pelajaran="tanggal-waktu-04-jam",
        skrip="scripts/buat_soal_jam.py",
        id=dict(
            judul="Jam dan durasi",
            modul_label="Modul 5 · Tanggal & waktu · Pelajaran 4",
            header=HEADER["id"],
            data=data("id"),
            kolom_angka=[],
            lebar_kolom=[10, 13, 9, 9],
            format={"B": "tanggal", "C": "jam", "D": "jam"},
            soal=soal("id"),
            contoh="Lama shift (siang saja):   =Data!D2:D11-Data!C2:C11",
        ),
        en=dict(
            judul="Times and durations",
            modul_label="Module 5 · Dates & times · Lesson 4",
            header=HEADER["en"],
            data=data("en"),
            kolom_angka=[],
            lebar_kolom=[10, 13, 9, 9],
            format={"B": "tanggal", "C": "jam", "D": "jam"},
            soal=soal("en"),
            contoh="Shift length (day shifts only):   =Data!D2:D11-Data!C2:C11",
        ),
    )
