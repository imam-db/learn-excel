"""Membuat file soal dan kunci penilaian untuk pelajaran IFS & SWITCH.

Jalankan dari akar repo:
    python scripts/buat_soal_ifs_switch.py [--bahasa en|id|semua]

Hasil:
    content/modul-fondasi-365/03-ifs-switch/<bahasa>/soal.xlsx  (diunduh pengguna)
    content/modul-fondasi-365/03-ifs-switch/<bahasa>/kunci.yaml (aturan penilaian, TIDAK dibagikan)

Data: penilaian kinerja pegawai (kode cabang, skor KPI, masa kerja). Semua soal menghitung
seluruh pegawai dengan satu rumus yang tumpah.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soal_umum import jalankan  # noqa: E402

HEADER = ["Nama", "Cabang", "Skor", "Masa kerja"]
DATA = [
    ["Andi", "JKT", 92, 6],
    ["Bunga", "BDG", 78, 2],
    ["Citra", "SBY", 85, 4],
    ["Dedi", "JKT", 66, 1],
    ["Eka", "MDN", 88, 8],
    ["Fajar", "BDG", 95, 3],
    ["Gita", "SBY", 71, 10],
    ["Hadi", "JKT", 59, 5],
    ["Intan", "BDG", 81, 7],
    ["Joko", "SBY", 74, 2],
]


def predikat(skor):
    """Seperti IFS(skor>=90;"Sangat baik";skor>=80;"Baik";skor>=70;"Cukup";TRUE;"Perlu pembinaan")."""
    if skor >= 90:
        return "Sangat baik"
    if skor >= 80:
        return "Baik"
    if skor >= 70:
        return "Cukup"
    return "Perlu pembinaan"


CABANG = {"JKT": "Jakarta", "BDG": "Bandung", "SBY": "Surabaya"}


def rekomendasi(skor, masa):
    """IFS((skor>=80)*(masa>=3);"Promosi";skor>=80;"Pertahankan";TRUE;"Bina")."""
    if skor >= 80 and masa >= 3:
        return "Promosi"
    if skor >= 80:
        return "Pertahankan"
    return "Bina"


def tunjangan(masa):
    """IFS(masa>=8;1000000;masa>=5;750000;masa>=3;500000;TRUE;0)."""
    return 1000000 if masa >= 8 else 750000 if masa >= 5 else 500000 if masa >= 3 else 0


SOAL = [
    {
        "lembar": "Soal1",
        "judul": "Soal 1 — Predikat kinerja",
        "tugas": "Tampilkan predikat semua pegawai dari Skor: 90 ke atas Sangat baik, 80 ke atas Baik, 70 ke atas Cukup, selain itu Perlu pembinaan.",
        "petunjuk": "Urutkan syarat dari yang paling tinggi, dan tutup dengan TRUE: IFS(Data!C2:C11>=90;\"Sangat baik\";...;TRUE;\"Perlu pembinaan\").",
        "header": ["Predikat"],
        "kolom_angka": [],
        "hasil": [[predikat(r[2])] for r in DATA],
        "urutan_penting": True,
        "wajib_fungsi": ["IFS"],
        "pesan_lulus": "Empat tingkat tanpa IF bersarang.",
    },
    {
        "lembar": "Soal2",
        "judul": "Soal 2 — Nama cabang",
        "tugas": "Ubah kode cabang menjadi nama kota: JKT Jakarta, BDG Bandung, SBY Surabaya, kode lain Lainnya.",
        "petunjuk": "SWITCH(Data!B2:B11;\"JKT\";\"Jakarta\";\"BDG\";\"Bandung\";\"SBY\";\"Surabaya\";\"Lainnya\"). Argumen terakhir tanpa pasangan adalah hasil bawaan.",
        "header": ["Nama cabang"],
        "kolom_angka": [],
        "hasil": [[CABANG.get(r[1], "Lainnya")] for r in DATA],
        "urutan_penting": True,
        "wajib_fungsi": ["SWITCH"],
        "pesan_lulus": "Kode MDN tetap tertangani berkat hasil bawaan.",
    },
    {
        "lembar": "Soal3",
        "judul": "Soal 3 — Rekomendasi",
        "tugas": "Beri rekomendasi tiap pegawai: Promosi bila Skor minimal 80 DAN Masa kerja minimal 3 tahun; Pertahankan bila Skor minimal 80 tetapi masa kerja kurang; selain itu Bina.",
        "petunjuk": "Dua syarat sekaligus pada rentang: kalikan (Data!C2:C11>=80)*(Data!D2:D11>=3). Fungsi AND tidak bekerja per baris.",
        "header": ["Rekomendasi"],
        "kolom_angka": [],
        "hasil": [[rekomendasi(r[2], r[3])] for r in DATA],
        "urutan_penting": True,
        "wajib_fungsi": ["IFS"],
        "pesan_lulus": "Syarat gabungan per baris, satu rumus untuk semua pegawai.",
    },
    {
        "lembar": "Soal4",
        "judul": "Soal 4 — Tunjangan masa kerja",
        "tugas": "Hitung tunjangan masa kerja: 8 tahun ke atas 1.000.000, 5 tahun ke atas 750.000, 3 tahun ke atas 500.000, selain itu 0.",
        "petunjuk": "Hasil IFS boleh angka: IFS(Data!D2:D11>=8;1000000;...;TRUE;0).",
        "header": ["Tunjangan"],
        "kolom_angka": [1],
        "hasil": [[tunjangan(r[3])] for r in DATA],
        "urutan_penting": True,
        "wajib_fungsi": ["IFS"],
        "pesan_lulus": "Tabel tunjangan sudah siap untuk penggajian.",
    },
]

assert [predikat(r[2]) for r in DATA[:4]] == ["Sangat baik", "Cukup", "Baik", "Perlu pembinaan"]

# ---------- versi Inggris (docs/specs/i18n.md): kasus global, USD ----------
HEADER_EN = ["Name", "Branch", "Score", "Years"]
DATA_EN = [
    ["Alex", "NYC", 92, 6],
    ["Bella", "BOS", 78, 2],
    ["Chloe", "CHI", 85, 4],
    ["David", "NYC", 66, 1],
    ["Emma", "SEA", 88, 8],
    ["Felix", "BOS", 95, 3],
    ["Grace", "CHI", 71, 10],
    ["Henry", "NYC", 59, 5],
    ["Isla", "BOS", 81, 7],
    ["Jack", "CHI", 74, 2],
]
CABANG_EN = {"NYC": "New York", "BOS": "Boston", "CHI": "Chicago"}


def rating_en(skor):
    return "Excellent" if skor >= 90 else "Good" if skor >= 80 else "Fair" if skor >= 70 else "Needs coaching"


def rekomendasi_en(skor, masa):
    return "Promote" if skor >= 80 and masa >= 3 else "Retain" if skor >= 80 else "Coach"


SOAL_EN = [
    {
        "lembar": "Task1",
        "judul": "Task 1 — Performance rating",
        "tugas": "Show every employee's rating from their Score: 90 and up Excellent, 80 and up Good, 70 and up Fair, otherwise Needs coaching.",
        "petunjuk": "Order the conditions from highest to lowest, and finish with TRUE: IFS(Data!C2:C11>=90, \"Excellent\", ..., TRUE, \"Needs coaching\").",
        "header": ["Rating"],
        "kolom_angka": [],
        "hasil": [[rating_en(r[2])] for r in DATA_EN],
        "urutan_penting": True,
        "wajib_fungsi": ["IFS"],
        "pesan_lulus": "Four levels without nested IFs.",
    },
    {
        "lembar": "Task2",
        "judul": "Task 2 — Branch name",
        "tugas": "Turn each branch code into a city name: NYC New York, BOS Boston, CHI Chicago, any other code Other.",
        "petunjuk": "SWITCH(Data!B2:B11, \"NYC\", \"New York\", \"BOS\", \"Boston\", \"CHI\", \"Chicago\", \"Other\"). The last argument without a pair is the default.",
        "header": ["Branch name"],
        "kolom_angka": [],
        "hasil": [[CABANG_EN.get(r[1], "Other")] for r in DATA_EN],
        "urutan_penting": True,
        "wajib_fungsi": ["SWITCH"],
        "pesan_lulus": "The SEA code is still handled, thanks to the default.",
    },
    {
        "lembar": "Task3",
        "judul": "Task 3 — Recommendation",
        "tugas": "Give each employee a recommendation: Promote if Score is at least 80 AND Years is at least 3; Retain if Score is at least 80 but Years is lower; otherwise Coach.",
        "petunjuk": "Two conditions at once on a range: multiply (Data!C2:C11>=80)*(Data!D2:D11>=3). The AND function doesn't work row by row.",
        "header": ["Recommendation"],
        "kolom_angka": [],
        "hasil": [[rekomendasi_en(r[2], r[3])] for r in DATA_EN],
        "urutan_penting": True,
        "wajib_fungsi": ["IFS"],
        "pesan_lulus": "Combined conditions per row, one formula for every employee.",
    },
    {
        "lembar": "Task4",
        "judul": "Task 4 — Loyalty bonus",
        "tugas": "Calculate the loyalty bonus: 8 years and up 1000, 5 years and up 750, 3 years and up 500, otherwise 0.",
        "petunjuk": "IFS can return numbers: IFS(Data!D2:D11>=8, 1000, ..., TRUE, 0).",
        "header": ["Loyalty bonus"],
        "kolom_angka": [1],
        "hasil": [[1000 if r[3] >= 8 else 750 if r[3] >= 5 else 500 if r[3] >= 3 else 0] for r in DATA_EN],
        "urutan_penting": True,
        "wajib_fungsi": ["IFS"],
        "pesan_lulus": "The bonus table is ready for payroll.",
    },
]

assert [rating_en(r[2]) for r in DATA_EN[:4]] == ["Excellent", "Fair", "Good", "Needs coaching"]

if __name__ == "__main__":
    jalankan(
        "modul-fondasi-365/03-ifs-switch",
        id_pelajaran="fondasi-365-03-ifs-switch",
        skrip="scripts/buat_soal_ifs_switch.py",
        id=dict(
            judul="IFS & SWITCH",
            modul_label="Modul 1 · Fondasi 365 · Pelajaran 3",
            header=HEADER,
            data=DATA,
            kolom_angka=[],
            lebar_kolom=[10, 9, 8, 11],
            soal=SOAL,
            contoh="Lulus/tidak untuk satu pegawai:   =IF(Data!C2>=70; \"Lulus\"; \"Tidak\")",
        ),
        en=dict(
            judul="IFS & SWITCH",
            modul_label="Module 1 · Foundations 365 · Lesson 3",
            header=HEADER_EN,
            data=DATA_EN,
            kolom_angka=[],
            lebar_kolom=[10, 9, 8, 8],
            soal=SOAL_EN,
            contoh="Pass/fail for one employee:   =IF(Data!C2>=70, \"Pass\", \"Fail\")",
        ),
    )
