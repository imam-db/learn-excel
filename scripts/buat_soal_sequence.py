"""Membuat file soal dan kunci penilaian untuk pelajaran SEQUENCE.

Jalankan dari akar repo:
    python scripts/buat_soal_sequence.py [--bahasa en|id|semua]

Hasil:
    content/modul-dynamic-arrays/05-sequence/<bahasa>/soal.xlsx  (diunduh pengguna)
    content/modul-dynamic-arrays/05-sequence/<bahasa>/kunci.yaml (aturan penilaian, TIDAK dibagikan)

Semua Nilai dibuat unik supaya urutan peringkat tidak ambigu.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soal_umum import jalankan  # noqa: E402

HEADER = ["Nama", "Divisi", "Nilai"]
DATA = [
    ["Rina", "Keuangan", 88],
    ["Bayu", "Produksi", 72],
    ["Sari", "Keuangan", 95],
    ["Dimas", "Pemasaran", 81],
    ["Wulan", "Produksi", 67],
    ["Yusuf", "Keuangan", 79],
    ["Nadia", "Pemasaran", 90],
    ["Teguh", "Produksi", 84],
    ["Lestari", "Pemasaran", 76],
    ["Agus", "Keuangan", 69],
]
assert len({r[2] for r in DATA}) == len(DATA)

SETORAN = 750000

SOAL = [
    {
        "lembar": "Soal1",
        "judul": "Soal 1 — Nomor urut peserta",
        "tugas": "Buat nomor urut 1, 2, 3, … sebanyak jumlah peserta di lembar Data, yang ikut bertambah bila peserta bertambah.",
        "petunjuk": "SEQUENCE(rows). Jumlah baris didapat dari ROWS(Data!A2:A11).",
        "header": ["No."],
        "kolom_angka": [],
        "hasil": [[i] for i in range(1, len(DATA) + 1)],
        "urutan_penting": True,
        "wajib_fungsi": ["SEQUENCE"],
        "pesan_lulus": "Nomor urut yang tidak pernah perlu diketik ulang.",
    },
    {
        "lembar": "Soal2",
        "judul": "Soal 2 — Nomor kursi ujian",
        "tugas": "Ruang ujian memakai kursi bernomor ganjil mulai 101. Buat 10 nomor kursi: 101, 103, 105, …",
        "petunjuk": "SEQUENCE(rows; [columns]; [start]; [step]): 10 baris, 1 kolom, mulai 101, lompat 2.",
        "header": ["Kursi"],
        "kolom_angka": [],
        "hasil": [[101 + 2 * i] for i in range(10)],
        "urutan_penting": True,
        "wajib_fungsi": ["SEQUENCE"],
        "pesan_lulus": "start dan step membuat deret apa pun dalam satu rumus.",
    },
    {
        "lembar": "Soal3",
        "judul": "Soal 3 — Papan peringkat bernomor",
        "tugas": "Tampilkan peringkat 1–10 di kolom pertama, diikuti data peserta (Nama, Divisi, Nilai) diurutkan dari Nilai tertinggi.",
        "petunjuk": "Jajarkan dengan HSTACK: SEQUENCE(10) dan SORT(Data!A2:C11; 3; -1).",
        "header": ["Peringkat", "Nama", "Divisi", "Nilai"],
        "kolom_angka": [],
        "hasil": [[i + 1, *r] for i, r in enumerate(sorted(DATA, key=lambda r: -r[2]))],
        "urutan_penting": True,
        "wajib_fungsi": ["SEQUENCE", "SORT"],
        "pesan_lulus": "Peringkat ikut bergeser sendiri bila nilai berubah.",
    },
    {
        "lembar": "Soal4",
        "judul": "Soal 4 — Rencana tabungan 12 bulan",
        "tugas": "Setoran tabungan Rp750.000 per bulan. Buat tabel dua kolom untuk 12 bulan: Bulan ke- (1–12) dan Saldo akhir bulan (750.000, 1.500.000, …).",
        "petunjuk": "Kolom saldo: SEQUENCE(12; 1; 750000; 750000). Jajarkan dengan SEQUENCE(12) memakai HSTACK.",
        "header": ["Bulan ke-", "Saldo"],
        "kolom_angka": [2],
        "hasil": [[i, SETORAN * i] for i in range(1, 13)],
        "urutan_penting": True,
        "wajib_fungsi": ["SEQUENCE"],
        "pesan_lulus": "Ganti angka setoran, seluruh rencana ikut berubah.",
    },
]

# ---------- versi Inggris (docs/specs/i18n.md): kasus global, USD ----------
HEADER_EN = ["Name", "Department", "Score"]
DATA_EN = [
    ["Ruby", "Finance", 88],
    ["Ben", "Operations", 72],
    ["Sophie", "Finance", 95],
    ["Daniel", "Marketing", 81],
    ["Willow", "Operations", 67],
    ["Yusuf", "Finance", 79],
    ["Nadia", "Marketing", 90],
    ["Tom", "Operations", 84],
    ["Laura", "Marketing", 76],
    ["Adam", "Finance", 69],
]
SETORAN_EN = 250

SOAL_EN = [
    {
        "lembar": "Task1",
        "judul": "Task 1 — Participant numbers",
        "tugas": "Create the numbers 1, 2, 3, … for as many participants as there are on the Data sheet, growing when participants are added.",
        "petunjuk": "SEQUENCE(rows). Get the number of rows from ROWS(Data!A2:A11).",
        "header": ["No."],
        "kolom_angka": [],
        "hasil": [[i] for i in range(1, len(DATA_EN) + 1)],
        "urutan_penting": True,
        "wajib_fungsi": ["SEQUENCE"],
        "pesan_lulus": "Row numbers you never have to retype.",
    },
    {
        "lembar": "Task2",
        "judul": "Task 2 — Exam seat numbers",
        "tugas": "The exam room uses odd-numbered seats starting at 101. Create 10 seat numbers: 101, 103, 105, …",
        "petunjuk": "SEQUENCE(rows, [columns], [start], [step]): 10 rows, 1 column, start at 101, step 2.",
        "header": ["Seat"],
        "kolom_angka": [],
        "hasil": [[101 + 2 * i] for i in range(10)],
        "urutan_penting": True,
        "wajib_fungsi": ["SEQUENCE"],
        "pesan_lulus": "start and step make any series in one formula.",
    },
    {
        "lembar": "Task3",
        "judul": "Task 3 — Numbered leaderboard",
        "tugas": "Show ranks 1–10 in the first column, followed by the participant data (Name, Department, Score) sorted from the highest Score.",
        "petunjuk": "Put them side by side with HSTACK: SEQUENCE(10) and SORT(Data!A2:C11, 3, -1).",
        "header": ["Rank", "Name", "Department", "Score"],
        "kolom_angka": [],
        "hasil": [[i + 1, *r] for i, r in enumerate(sorted(DATA_EN, key=lambda r: -r[2]))],
        "urutan_penting": True,
        "wajib_fungsi": ["SEQUENCE", "SORT"],
        "pesan_lulus": "The ranks shift by themselves when scores change.",
    },
    {
        "lembar": "Task4",
        "judul": "Task 4 — 12-month savings plan",
        "tugas": "You save $250 a month. Build a two-column table for 12 months: Month (1–12) and Balance at month end (250, 500, …).",
        "petunjuk": "Balance column: SEQUENCE(12, 1, 250, 250). Put it next to SEQUENCE(12) with HSTACK.",
        "header": ["Month", "Balance"],
        "kolom_angka": [2],
        "hasil": [[i, SETORAN_EN * i] for i in range(1, 13)],
        "urutan_penting": True,
        "wajib_fungsi": ["SEQUENCE"],
        "pesan_lulus": "Change the deposit and the whole plan changes with it.",
    },
]

if __name__ == "__main__":
    jalankan(
        "modul-dynamic-arrays/05-sequence",
        id_pelajaran="dynamic-arrays-05-sequence",
        skrip="scripts/buat_soal_sequence.py",
        id=dict(
            judul="SEQUENCE",
            modul_label="Modul 2 · Dynamic arrays · Pelajaran 5",
            header=HEADER,
            data=DATA,
            kolom_angka=[],
            lebar_kolom=[14, 14, 12],
            soal=SOAL,
            contoh="Angka 1 sampai 5 menurun ke bawah:   =SEQUENCE(5)",
        ),
        en=dict(
            judul="SEQUENCE",
            modul_label="Module 2 · Dynamic arrays · Lesson 5",
            header=HEADER_EN,
            data=DATA_EN,
            kolom_angka=[],
            lebar_kolom=[14, 14, 12],
            soal=SOAL_EN,
            contoh="The numbers 1 to 5 going down:   =SEQUENCE(5)",
        ),
    )
