"""Membuat file soal dan kunci penilaian untuk pelajaran FILTER.

Jalankan dari akar repo:
    python scripts/buat_soal_filter.py [--bahasa en|id|semua]

Hasil:
    content/modul-dynamic-arrays/02-filter/<bahasa>/soal.xlsx  (diunduh pengguna)
    content/modul-dynamic-arrays/02-filter/<bahasa>/kunci.yaml (aturan penilaian, TIDAK dibagikan)

Nilai yang diharapkan dihitung di Python dari DATA, bukan disimpan di file soal,
supaya pengguna tidak bisa melihat kunci jawaban.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soal_umum import jalankan  # noqa: E402

HEADER = ["Produk", "Wilayah", "Penjualan", "Bulan"]
DATA = [
    ["Kopi Arabika", "Jawa Barat", 7250000, "Jan"],
    ["Teh Melati", "Jawa Timur", 3100000, "Jan"],
    ["Gula Aren", "Jawa Barat", 4800000, "Jan"],
    ["Kopi Robusta", "Bali", 6400000, "Feb"],
    ["Kopi Arabika", "Jawa Timur", 5900000, "Feb"],
    ["Teh Melati", "Jawa Barat", 8150000, "Feb"],
    ["Madu Hutan", "Bali", 2750000, "Mar"],
    ["Gula Aren", "Jawa Timur", 4200000, "Mar"],
    ["Kopi Robusta", "Jawa Barat", 3600000, "Mar"],
    ["Madu Hutan", "Jawa Barat", 5300000, "Mar"],
]

SOAL = [
    {
        "lembar": "Soal1",
        "judul": "Soal 1 — Satu syarat",
        "tugas": "Tampilkan semua baris penjualan wilayah Jawa Barat (kolom Produk sampai Bulan).",
        "petunjuk": "Array: Data!A2:D11. Syarat: kolom Wilayah sama dengan \"Jawa Barat\".",
        "hasil": [r for r in DATA if r[1] == "Jawa Barat"],
        "wajib_fungsi": ["FILTER"],
        "pesan_lulus": "Rapi sekali.",
    },
    {
        "lembar": "Soal2",
        "judul": "Soal 2 — Dua syarat (DAN)",
        "tugas": "Tampilkan penjualan Jawa Barat yang nilainya lebih dari 5.000.000.",
        "petunjuk": "Gabungkan dua syarat dengan tanda * dan bungkus tiap syarat dengan kurung. Tulis angka tanpa titik: 5000000.",
        "hasil": [r for r in DATA if r[1] == "Jawa Barat" and r[2] > 5000000],
        "wajib_fungsi": ["FILTER"],
        "pesan_lulus": "Mantap, dua syarat beres.",
    },
    {
        "lembar": "Soal3",
        "judul": "Soal 3 — Filter lalu urutkan",
        "tugas": "Tampilkan semua penjualan Jawa Timur, diurutkan dari penjualan terbesar.",
        "petunjuk": "Bungkus FILTER dengan SORT. Penjualan ada di kolom ke-3 hasil; -1 berarti urut menurun.",
        "hasil": sorted([r for r in DATA if r[1] == "Jawa Timur"], key=lambda r: -r[2]),
        "urutan_penting": True,
        "wajib_fungsi": ["FILTER"],
        "pesan_lulus": "Hasilnya terurut sempurna.",
    },
    {
        "lembar": "Soal4",
        "judul": "Soal 4 — Saat tidak ada hasil",
        "tugas": "Cari penjualan wilayah Sumatera Utara. Datanya tidak ada, jadi tampilkan teks: Tidak ada data",
        "petunjuk": "Tanpa argumen ketiga hasilnya #CALC!. Isi argumen ketiga (if_empty) dengan teks dalam tanda kutip.",
        "hasil": [["Tidak ada data"]],
        "wajib_fungsi": ["FILTER"],
        "pesan_lulus": "Sekarang tidak ada error yang menakutkan.",
    },
]

if __name__ == "__main__":
    jalankan(
        "modul-dynamic-arrays/02-filter",
        id_pelajaran="dynamic-arrays-02-filter",
        skrip="scripts/buat_soal_filter.py",
        id=dict(
            judul="FILTER",
            modul_label="Modul 2 · Dynamic arrays · Pelajaran 2",
            header=HEADER,
            data=DATA,
            kolom_angka=[3],
            lebar_kolom=[18, 16, 14, 10],
            soal=SOAL,
            contoh='Menampilkan penjualan wilayah Bali:   =FILTER(Data!A2:D11; Data!B2:B11="Bali")',
        ),
    )
