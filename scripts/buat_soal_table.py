"""Membuat file soal dan kunci penilaian untuk pelajaran Table & structured references.

Jalankan dari akar repo:
    python scripts/buat_soal_table.py [--bahasa en|id|semua]

Hasil:
    content/modul-fondasi-365/01-table/<bahasa>/soal.xlsx  (diunduh pengguna)
    content/modul-fondasi-365/01-table/<bahasa>/kunci.yaml (aturan penilaian, TIDAK dibagikan)

Data di lembar Data adalah Excel Table sungguhan bernama "Penjualan", jadi rumus seperti
=SUM(Penjualan[Qty]) langsung berjalan. Semua soal mewajibkan rujukan berstruktur ("[]").
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soal_umum import jalankan  # noqa: E402

TABEL = "Penjualan"
HEADER = ["Faktur", "Kota", "Produk", "Qty", "Harga"]
DATA = [
    ["F-001", "Bandung", "Kopi Arabika", 12, 85000],
    ["F-002", "Jakarta", "Teh Hijau", 30, 25000],
    ["F-003", "Surabaya", "Kopi Robusta", 18, 70000],
    ["F-004", "Bandung", "Gula Aren", 25, 30000],
    ["F-005", "Jakarta", "Kopi Arabika", 8, 85000],
    ["F-006", "Medan", "Kopi Robusta", 15, 70000],
    ["F-007", "Surabaya", "Teh Hijau", 40, 25000],
    ["F-008", "Bandung", "Kopi Robusta", 10, 70000],
    ["F-009", "Medan", "Gula Aren", 20, 30000],
    ["F-010", "Jakarta", "Gula Aren", 22, 30000],
]

SOAL = [
    {
        "lembar": "Soal1",
        "judul": "Soal 1 — Total qty",
        "tugas": "Hitung total Qty seluruh penjualan dengan rujukan tabel (bukan alamat sel seperti D2:D11).",
        "petunjuk": "Nama tabel, lalu nama kolom dalam kurung siku: SUM(Penjualan[Qty]).",
        "header": ["Total qty"],
        "kolom_angka": [],
        "hasil": [[sum(r[3] for r in DATA)]],
        "urutan_penting": True,
        "wajib_fungsi": ["[]", "SUM"],
        "pesan_lulus": "Rumus ini tetap benar walau Table bertambah ratusan baris.",
    },
    {
        "lembar": "Soal2",
        "judul": "Soal 2 — Nilai tiap transaksi",
        "tugas": "Tampilkan nilai tiap transaksi (Qty × Harga) untuk semua baris dengan satu rumus.",
        "petunjuk": "Kalikan dua kolom tabel: Penjualan[Qty]*Penjualan[Harga]. Hasilnya tumpah sebanyak baris Table.",
        "header": ["Nilai"],
        "kolom_angka": [1],
        "hasil": [[r[3] * r[4]] for r in DATA],
        "urutan_penting": True,
        "wajib_fungsi": ["[]"],
        "pesan_lulus": "Tambah baris di Table, hasil ini ikut memanjang.",
    },
    {
        "lembar": "Soal3",
        "judul": "Soal 3 — Transaksi Jakarta",
        "tugas": "Tampilkan semua transaksi kota Jakarta (semua kolom).",
        "petunjuk": "FILTER seluruh Table: FILTER(Penjualan; Penjualan[Kota]=\"Jakarta\"). Nama tabel saja berarti seluruh isinya.",
        "header": HEADER,
        "kolom_angka": [5],
        "hasil": [r for r in DATA if r[1] == "Jakarta"],
        "urutan_penting": False,
        "wajib_fungsi": ["[]", "FILTER"],
        "pesan_lulus": "Rumus yang mudah dibaca: siapa pun langsung paham maksudnya.",
    },
    {
        "lembar": "Soal4",
        "judul": "Soal 4 — Daftar kota A ke Z",
        "tugas": "Tampilkan daftar kota tanpa dobel, urut A ke Z, dari kolom Kota di Table.",
        "petunjuk": "SORT(UNIQUE(Penjualan[Kota])).",
        "header": ["Kota"],
        "kolom_angka": [],
        "hasil": [[k] for k in sorted({r[1] for r in DATA})],
        "urutan_penting": True,
        "wajib_fungsi": ["[]", "UNIQUE"],
        "pesan_lulus": "Kota baru di Table langsung masuk daftar ini.",
    },
]

if __name__ == "__main__":
    jalankan(
        "modul-fondasi-365/01-table",
        id_pelajaran="fondasi-365-01-table",
        skrip="scripts/buat_soal_table.py",
        id=dict(
            judul="Table & structured references",
            modul_label="Modul 1 · Fondasi 365 · Pelajaran 1",
            header=HEADER,
            data=DATA,
            kolom_angka=[5],
            lebar_kolom=[10, 12, 15, 8, 11],
            soal=SOAL,
            contoh="Jumlah baris data di Table:   =ROWS(Penjualan)",
            tabel=TABEL,
        ),
    )
