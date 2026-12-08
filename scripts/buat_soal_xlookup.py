"""Membuat file soal dan kunci penilaian untuk pelajaran XLOOKUP.

Jalankan dari akar repo:
    python scripts/buat_soal_xlookup.py [--bahasa en|id|semua]

Hasil:
    content/modul-fondasi-365/02-xlookup/<bahasa>/soal.xlsx  (diunduh pengguna)
    content/modul-fondasi-365/02-xlookup/<bahasa>/kunci.yaml (aturan penilaian, TIDAK dibagikan)

Lembar Data berisi dua tabel: karyawan (A:D) dan tabel bonus KPI (F:G), dipisah kolom E
yang kosong. Tabel bonus dipakai untuk pencocokan perkiraan (match_mode -1).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soal_umum import jalankan  # noqa: E402

HEADER = ["NIK", "Nama", "Divisi", "KPI", None, "Batas KPI", "Bonus"]
KARYAWAN = [
    ["K-101", "Andi", "Keuangan", 82],
    ["K-102", "Bunga", "Pemasaran", 91],
    ["K-103", "Citra", "Produksi", 68],
    ["K-104", "Dedi", "Keuangan", 75],
    ["K-105", "Eka", "Pemasaran", 88],
    ["K-106", "Fajar", "Produksi", 95],
    ["K-107", "Gita", "Keuangan", 59],
    ["K-108", "Hadi", "Produksi", 80],
    ["K-109", "Intan", "Pemasaran", 73],
    ["K-110", "Joko", "Produksi", 86],
]
BONUS = [[0, 0], [70, 500000], [80, 1000000], [90, 2000000]]
DATA = [k + [None] + (BONUS[i] if i < len(BONUS) else [None, None]) for i, k in enumerate(KARYAWAN)]


def bonus(kpi):
    """Seperti XLOOKUP(kpi; batas; bonus; ; -1): batas terbesar yang <= kpi."""
    return max((b for b in BONUS if b[0] <= kpi), key=lambda b: b[0])[1]


cari = {k[0]: k for k in KARYAWAN}

SOAL = [
    {
        "lembar": "Soal1",
        "judul": "Soal 1 — Data satu karyawan",
        "tugas": "Tampilkan Nama, Divisi, dan KPI karyawan dengan NIK K-108, dengan satu rumus.",
        "petunjuk": "return_array boleh beberapa kolom sekaligus: XLOOKUP(\"K-108\"; Data!A2:A11; Data!B2:D11).",
        "header": ["Nama", "Divisi", "KPI"],
        "kolom_angka": [],
        "hasil": [cari["K-108"][1:]],
        "urutan_penting": True,
        "wajib_fungsi": ["XLOOKUP"],
        "pesan_lulus": "Tiga kolom sekaligus, tanpa menghitung nomor kolom.",
    },
    {
        "lembar": "Soal2",
        "judul": "Soal 2 — Cari ke kiri",
        "tugas": "Tampilkan NIK karyawan bernama Intan.",
        "petunjuk": "Cari di kolom Nama (B), ambil dari kolom NIK (A): XLOOKUP(\"Intan\"; Data!B2:B11; Data!A2:A11).",
        "header": ["NIK"],
        "kolom_angka": [],
        "hasil": [[next(k[0] for k in KARYAWAN if k[1] == "Intan")]],
        "urutan_penting": True,
        "wajib_fungsi": ["XLOOKUP"],
        "pesan_lulus": "Hal yang tidak bisa dilakukan VLOOKUP tanpa trik.",
    },
    {
        "lembar": "Soal3",
        "judul": "Soal 3 — Bonus semua karyawan",
        "tugas": "Tampilkan bonus untuk SEMUA karyawan (urut sesuai data) dengan satu rumus, berdasarkan tabel bonus di Data!F2:G5: KPI mencapai batas tertentu mendapat bonus baris itu.",
        "petunjuk": "Cari seluruh KPI sekaligus dengan pencocokan \"persis atau lebih kecil\": XLOOKUP(Data!D2:D11; Data!F2:F5; Data!G2:G5; ; -1).",
        "header": ["Bonus"],
        "kolom_angka": [1],
        "hasil": [[bonus(k[3])] for k in KARYAWAN],
        "urutan_penting": True,
        "wajib_fungsi": ["XLOOKUP"],
        "pesan_lulus": "Sepuluh pencarian dalam satu rumus yang tumpah.",
    },
    {
        "lembar": "Soal4",
        "judul": "Soal 4 — NIK yang belum terdaftar",
        "tugas": "Cari divisi untuk NIK K-120 (karyawan baru yang belum masuk data). Tampilkan teks Belum terdaftar, bukan #N/A.",
        "petunjuk": "Isi argumen keempat XLOOKUP (if_not_found) dengan \"Belum terdaftar\".",
        "header": ["Divisi"],
        "kolom_angka": [],
        "hasil": [["Belum terdaftar"]],
        "urutan_penting": True,
        "wajib_fungsi": ["XLOOKUP"],
        "pesan_lulus": "Laporan tetap rapi meski ada data yang belum lengkap.",
    },
]

assert [bonus(k[3]) for k in KARYAWAN[:4]] == [1000000, 2000000, 0, 500000]

# ---------- versi Inggris (docs/specs/i18n.md): kasus global, USD ----------
HEADER_EN = ["ID", "Name", "Department", "KPI", None, "KPI from", "Bonus"]
KARYAWAN_EN = [
    ["E-101", "Alex", "Finance", 82],
    ["E-102", "Bella", "Marketing", 91],
    ["E-103", "Chloe", "Operations", 68],
    ["E-104", "David", "Finance", 75],
    ["E-105", "Emma", "Marketing", 88],
    ["E-106", "Felix", "Operations", 95],
    ["E-107", "Grace", "Finance", 59],
    ["E-108", "Henry", "Operations", 80],
    ["E-109", "Isla", "Marketing", 73],
    ["E-110", "Jack", "Operations", 86],
]
BONUS_EN = [[0, 0], [70, 500], [80, 1000], [90, 2000]]
DATA_EN = [k + [None] + (BONUS_EN[i] if i < len(BONUS_EN) else [None, None]) for i, k in enumerate(KARYAWAN_EN)]


def bonus_en(kpi):
    return max((b for b in BONUS_EN if b[0] <= kpi), key=lambda b: b[0])[1]


cari_en = {k[0]: k for k in KARYAWAN_EN}

SOAL_EN = [
    {
        "lembar": "Task1",
        "judul": "Task 1 — One employee's details",
        "tugas": "Show the Name, Department, and KPI of the employee with ID E-108, with one formula.",
        "petunjuk": "return_array can be several columns at once: XLOOKUP(\"E-108\", Data!A2:A11, Data!B2:D11).",
        "header": ["Name", "Department", "KPI"],
        "kolom_angka": [],
        "hasil": [cari_en["E-108"][1:]],
        "urutan_penting": True,
        "wajib_fungsi": ["XLOOKUP"],
        "pesan_lulus": "Three columns at once, without counting column numbers.",
    },
    {
        "lembar": "Task2",
        "judul": "Task 2 — Look to the left",
        "tugas": "Show the ID of the employee named Isla.",
        "petunjuk": "Search the Name column (B) and return from the ID column (A): XLOOKUP(\"Isla\", Data!B2:B11, Data!A2:A11).",
        "header": ["ID"],
        "kolom_angka": [],
        "hasil": [[next(k[0] for k in KARYAWAN_EN if k[1] == "Isla")]],
        "urutan_penting": True,
        "wajib_fungsi": ["XLOOKUP"],
        "pesan_lulus": "Something VLOOKUP can't do without tricks.",
    },
    {
        "lembar": "Task3",
        "judul": "Task 3 — Bonus for every employee",
        "tugas": "Show the bonus for ALL employees (in data order) with one formula, based on the bonus table in Data!F2:G5: reaching a KPI threshold earns that row's bonus.",
        "petunjuk": "Look up every KPI at once with \"exact match or next smaller\": XLOOKUP(Data!D2:D11, Data!F2:F5, Data!G2:G5, , -1).",
        "header": ["Bonus"],
        "kolom_angka": [1],
        "hasil": [[bonus_en(k[3])] for k in KARYAWAN_EN],
        "urutan_penting": True,
        "wajib_fungsi": ["XLOOKUP"],
        "pesan_lulus": "Ten lookups in one spilling formula.",
    },
    {
        "lembar": "Task4",
        "judul": "Task 4 — An ID that isn't registered yet",
        "tugas": "Look up the department for ID E-120 (a new hire who isn't in the data yet). Show the text Not registered instead of #N/A.",
        "petunjuk": "Fill in XLOOKUP's fourth argument (if_not_found) with \"Not registered\".",
        "header": ["Department"],
        "kolom_angka": [],
        "hasil": [["Not registered"]],
        "urutan_penting": True,
        "wajib_fungsi": ["XLOOKUP"],
        "pesan_lulus": "The report stays tidy even when some data is missing.",
    },
]

assert [bonus_en(k[3]) for k in KARYAWAN_EN[:4]] == [1000, 2000, 0, 500]

if __name__ == "__main__":
    jalankan(
        "modul-fondasi-365/02-xlookup",
        id_pelajaran="fondasi-365-02-xlookup",
        skrip="scripts/buat_soal_xlookup.py",
        id=dict(
            judul="XLOOKUP",
            modul_label="Modul 1 · Fondasi 365 · Pelajaran 2",
            header=HEADER,
            data=DATA,
            kolom_angka=[7],
            lebar_kolom=[10, 12, 13, 8, 4, 11, 13],
            soal=SOAL,
            contoh="Divisi karyawan K-101:   =XLOOKUP(\"K-101\"; Data!A2:A11; Data!C2:C11)",
        ),
        en=dict(
            judul="XLOOKUP",
            modul_label="Module 1 · Foundations 365 · Lesson 2",
            header=HEADER_EN,
            data=DATA_EN,
            kolom_angka=[7],
            lebar_kolom=[10, 12, 13, 8, 4, 11, 13],
            soal=SOAL_EN,
            contoh="Department of employee E-101:   =XLOOKUP(\"E-101\", Data!A2:A11, Data!C2:C11)",
        ),
    )
