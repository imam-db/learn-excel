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
    )
