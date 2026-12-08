"""Membuat file soal dan kunci penilaian untuk pelajaran TEXTJOIN & CONCAT.

Jalankan dari akar repo:
    python scripts/buat_soal_textjoin.py [--bahasa en|id|semua]

Hasil:
    content/modul-fondasi-365/04-textjoin/<bahasa>/soal.xlsx  (diunduh pengguna)
    content/modul-fondasi-365/04-textjoin/<bahasa>/kunci.yaml (aturan penilaian, TIDAK dibagikan)

Data: daftar karyawan. Sebagian karyawan hanya punya satu nama (Nama belakang kosong),
seperti yang lazim di Indonesia, sehingga ada sel kosong untuk melatih ignore_empty dan TRIM.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soal_umum import jalankan  # noqa: E402

HEADER = ["Nama depan", "Nama belakang", "Kota", "Divisi"]
DATA = [
    ["Andi", "Pratama", "Bandung", "Keuangan"],
    ["Bunga", "Lestari", "Jakarta", "Pemasaran"],
    ["Citra", None, "Surabaya", "Produksi"],
    ["Dedi", "Kurniawan", "Bandung", "Produksi"],
    ["Eka", "Saputra", "Jakarta", "Keuangan"],
    ["Fajar", None, "Medan", "Pemasaran"],
    ["Gita", "Permata", "Bandung", "Pemasaran"],
    ["Hadi", "Santoso", "Surabaya", "Keuangan"],
    ["Intan", None, "Jakarta", "Produksi"],
    ["Joko", "Purnomo", "Medan", "Keuangan"],
]


def gabung(*bagian):
    return ", ".join(b for b in bagian if b)


SOAL = [
    {
        "lembar": "Soal1",
        "judul": "Soal 1 — Nama lengkap",
        "tugas": "Tampilkan nama lengkap semua karyawan (nama depan, spasi, nama belakang) tanpa spasi berlebih untuk karyawan yang hanya punya satu nama.",
        "petunjuk": "Gabungkan per baris dengan &, lalu rapikan dengan TRIM: TRIM(Data!A2:A11&\" \"&Data!B2:B11).",
        "header": ["Nama lengkap"],
        "kolom_angka": [],
        "hasil": [[f"{r[0]} {r[1]}" if r[1] else r[0]] for r in DATA],
        "urutan_penting": True,
        "spasi_penting": True,
        "wajib_fungsi": [],
        "pesan_lulus": "Citra, Fajar, dan Intan tidak punya spasi tersembunyi di belakang namanya.",
    },
    {
        "lembar": "Soal2",
        "judul": "Soal 2 — Karyawan Bandung",
        "tugas": "Tampilkan nama depan semua karyawan kota Bandung dalam SATU sel, dipisah koma dan spasi.",
        "petunjuk": "TEXTJOIN(\", \";TRUE;FILTER(Data!A2:A11;Data!C2:C11=\"Bandung\")).",
        "header": ["Karyawan Bandung"],
        "kolom_angka": [],
        "hasil": [[gabung(*(r[0] for r in DATA if r[2] == "Bandung"))]],
        "urutan_penting": True,
        "wajib_fungsi": ["TEXTJOIN"],
        "pesan_lulus": "Siap ditempel ke undangan rapat.",
    },
    {
        "lembar": "Soal3",
        "judul": "Soal 3 — Kota cabang",
        "tugas": "Tampilkan semua kota (tanpa dobel, urut A ke Z) dalam SATU sel, dipisah koma dan spasi.",
        "petunjuk": "Ambil kota unik yang sudah diurutkan, lalu gabungkan: TEXTJOIN(\", \";TRUE;SORT(UNIQUE(Data!C2:C11))).",
        "header": ["Kota"],
        "kolom_angka": [],
        "hasil": [[gabung(*sorted({r[2] for r in DATA}))]],
        "urutan_penting": True,
        "wajib_fungsi": ["TEXTJOIN", "UNIQUE"],
        "pesan_lulus": "Kota baru di data langsung ikut masuk kalimat ini.",
    },
    {
        "lembar": "Soal4",
        "judul": "Soal 4 — Kalimat ringkasan",
        "tugas": "Tulis kalimat dalam satu sel: Tim Keuangan: diikuti nama depan semua karyawan divisi Keuangan, dipisah koma dan spasi. Contoh bentuknya: Tim Keuangan: Andi, Eka, ...",
        "petunjuk": "Gabungkan teks tetap dengan hasil TEXTJOIN memakai &: \"Tim Keuangan: \"&TEXTJOIN(\", \";TRUE;FILTER(...)).",
        "header": ["Ringkasan"],
        "kolom_angka": [],
        "hasil": [["Tim Keuangan: " + gabung(*(r[0] for r in DATA if r[3] == "Keuangan"))]],
        "urutan_penting": True,
        "wajib_fungsi": ["TEXTJOIN", "FILTER"],
        "pesan_lulus": "Laporan yang ikut berubah saat data karyawan berubah.",
    },
]

assert SOAL[1]["hasil"] == [["Andi, Dedi, Gita"]]

# ---------- versi Inggris (docs/specs/i18n.md): kasus global ----------
HEADER_EN = ["First name", "Last name", "City", "Department"]
DATA_EN = [
    ["Alex", "Parker", "Boston", "Finance"],
    ["Bella", "Lewis", "Chicago", "Marketing"],
    ["Chloe", None, "Denver", "Operations"],
    ["David", "Kim", "Boston", "Operations"],
    ["Emma", "Scott", "Chicago", "Finance"],
    ["Felix", None, "Austin", "Marketing"],
    ["Grace", "Perez", "Boston", "Marketing"],
    ["Henry", "Santos", "Denver", "Finance"],
    ["Isla", None, "Chicago", "Operations"],
    ["Jack", "Patel", "Austin", "Finance"],
]

SOAL_EN = [
    {
        "lembar": "Task1",
        "judul": "Task 1 — Full name",
        "tugas": "Show the full name of every employee (first name, space, last name) without an extra space for employees who only have one name.",
        "petunjuk": "Join row by row with &, then tidy up with TRIM: TRIM(Data!A2:A11&\" \"&Data!B2:B11).",
        "header": ["Full name"],
        "kolom_angka": [],
        "hasil": [[f"{r[0]} {r[1]}" if r[1] else r[0]] for r in DATA_EN],
        "urutan_penting": True,
        "spasi_penting": True,
        "wajib_fungsi": [],
        "pesan_lulus": "Chloe, Felix, and Isla have no hidden space after their names.",
    },
    {
        "lembar": "Task2",
        "judul": "Task 2 — Boston employees",
        "tugas": "Show the first names of all Boston employees in ONE cell, separated by a comma and a space.",
        "petunjuk": "TEXTJOIN(\", \", TRUE, FILTER(Data!A2:A11, Data!C2:C11=\"Boston\")).",
        "header": ["Boston employees"],
        "kolom_angka": [],
        "hasil": [[gabung(*(r[0] for r in DATA_EN if r[2] == "Boston"))]],
        "urutan_penting": True,
        "wajib_fungsi": ["TEXTJOIN"],
        "pesan_lulus": "Ready to paste into a meeting invite.",
    },
    {
        "lembar": "Task3",
        "judul": "Task 3 — Branch cities",
        "tugas": "Show every city (no duplicates, sorted A to Z) in ONE cell, separated by a comma and a space.",
        "petunjuk": "Get the sorted unique cities, then join them: TEXTJOIN(\", \", TRUE, SORT(UNIQUE(Data!C2:C11))).",
        "header": ["Cities"],
        "kolom_angka": [],
        "hasil": [[gabung(*sorted({r[2] for r in DATA_EN}))]],
        "urutan_penting": True,
        "wajib_fungsi": ["TEXTJOIN", "UNIQUE"],
        "pesan_lulus": "A new city in the data joins this sentence straight away.",
    },
    {
        "lembar": "Task4",
        "judul": "Task 4 — Summary sentence",
        "tugas": "Write a sentence in one cell: Finance team: followed by the first names of all Finance employees, separated by a comma and a space. It looks like this: Finance team: Alex, Emma, ...",
        "petunjuk": "Join fixed text to the TEXTJOIN result with &: \"Finance team: \"&TEXTJOIN(\", \", TRUE, FILTER(...)).",
        "header": ["Summary"],
        "kolom_angka": [],
        "hasil": [["Finance team: " + gabung(*(r[0] for r in DATA_EN if r[3] == "Finance"))]],
        "urutan_penting": True,
        "wajib_fungsi": ["TEXTJOIN", "FILTER"],
        "pesan_lulus": "A report sentence that changes when the employee data changes.",
    },
]

assert SOAL_EN[1]["hasil"] == [["Alex, David, Grace"]]

if __name__ == "__main__":
    jalankan(
        "modul-fondasi-365/04-textjoin",
        id_pelajaran="fondasi-365-04-textjoin",
        skrip="scripts/buat_soal_textjoin.py",
        id=dict(
            judul="TEXTJOIN & CONCAT",
            modul_label="Modul 1 · Fondasi 365 · Pelajaran 4",
            header=HEADER,
            data=DATA,
            kolom_angka=[],
            lebar_kolom=[12, 14, 11, 11],
            soal=SOAL,
            contoh="Nama depan dan kota karyawan pertama:   =Data!A2&\" - \"&Data!C2",
        ),
        en=dict(
            judul="TEXTJOIN & CONCAT",
            modul_label="Module 1 · Foundations 365 · Lesson 4",
            header=HEADER_EN,
            data=DATA_EN,
            kolom_angka=[],
            lebar_kolom=[12, 12, 11, 13],
            soal=SOAL_EN,
            contoh="First name and city of the first employee:   =Data!A2&\" - \"&Data!C2",
        ),
    )
