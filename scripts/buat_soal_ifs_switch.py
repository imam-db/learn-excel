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
    )
