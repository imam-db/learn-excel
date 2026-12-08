"""Membuat file soal dan kunci penilaian untuk pelajaran VSTACK, HSTACK & CHOOSECOLS.

Jalankan dari akar repo:
    python scripts/buat_soal_vstack.py [--bahasa en|id|semua]

Hasil:
    content/modul-dynamic-arrays/06-vstack/<bahasa>/soal.xlsx  (diunduh pengguna)
    content/modul-dynamic-arrays/06-vstack/<bahasa>/kunci.yaml (aturan penilaian, TIDAK dibagikan)

Data: dua ekspor penjualan cabang berdampingan (A1:C6 dan E1:G6, dipisah satu kolom kosong).
Cabang kedua punya urutan kolom berbeda (Product, Rep, Units), jadi perlu CHOOSECOLS sebelum
ditumpuk. Spesifikasi: docs/specs/pelajaran-vstack.md.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soal_umum import jalankan  # noqa: E402

# (rep en, rep id, produk indeks, unit); produk: 0 Coffee/Kopi, 1 Tea/Teh, 2 Sugar/Gula
CABANG1 = [("Alex", "Andi", 0, 40), ("Bella", "Bunga", 1, 25), ("Chloe", "Citra", 0, 30),
           ("David", "Dedi", 2, 15), ("Emma", "Eka", 1, 35)]
CABANG2 = [("Felix", "Fajar", 1, 20), ("Grace", "Gita", 0, 45), ("Henry", "Hadi", 2, 10),
           ("Isla", "Intan", 0, 25), ("Jack", "Joko", 1, 30)]
PRODUK = {"en": ["Coffee", "Tea", "Sugar"], "id": ["Kopi", "Teh", "Gula"]}
JUDUL = {"en": ("Rep", "Product", "Units"), "id": ("Sales", "Produk", "Unit")}


def baris(cabang, b):
    return [[r[0] if b == "en" else r[1], PRODUK[b][r[2]], r[3]] for r in cabang]


def data_lembar(b):
    rep, produk, unit = JUDUL[b]
    hasil = [[rep, produk, unit, None, produk, rep, unit]]
    for (r1, p1, u1), (r2, p2, u2) in zip(baris(CABANG1, b), baris(CABANG2, b)):
        hasil.append([r1, p1, u1, None, p2, r2, u2])
    return hasil


def soal(b: str) -> list[dict]:
    en = b == "en"
    s = "," if en else ";"
    rep, produk, unit = JUDUL[b]
    semua = baris(CABANG1, b) + baris(CABANG2, b)
    gabung = f"VSTACK(Data!A2:C6{s} CHOOSECOLS(Data!E2:G6{s} 2{s} 1{s} 3))"
    kopi = PRODUK[b][0]
    lembar = "Task" if en else "Soal"

    def j(n, a, c):
        return f"{lembar} {n} — {a if en else c}"

    return [
        {
            "lembar": f"{lembar}1",
            "judul": j(1, "One list", "Satu daftar"),
            "tugas": ("Combine both branches into one list with the columns Rep, Product, Units. The second branch has its columns in a different order."
                      if en else "Gabungkan kedua cabang menjadi satu daftar dengan kolom Sales, Produk, Unit. Cabang kedua punya urutan kolom yang berbeda."),
            "petunjuk": (f"Reorder the second branch with CHOOSECOLS first: {gabung}"
                         if en else f"Susun ulang kolom cabang kedua dengan CHOOSECOLS dulu: {gabung}"),
            "header": [rep, produk, unit],
            "kolom_angka": [3],
            "hasil": semua,
            "urutan_penting": True,
            "wajib_fungsi": ["VSTACK", "CHOOSECOLS"],
            "pesan_lulus": ("One live list: change a number in either branch and it updates."
                            if en else "Satu daftar yang hidup: ubah angka di cabang mana pun, daftarnya ikut berubah."),
        },
        {
            "lembar": f"{lembar}2",
            "judul": j(2, f"{kopi} only", f"{kopi} saja"),
            "tugas": (f"Show only the {kopi} rows from both branches (Rep, Product, Units)."
                      if en else f"Tampilkan hanya baris {kopi} dari kedua cabang (Sales, Produk, Unit)."),
            "petunjuk": (f'Stack the Product columns as well for the condition: FILTER({gabung}{s} VSTACK(Data!B2:B6{s} Data!E2:E6)="{kopi}")'
                         if en else f'Tumpuk juga kolom Produk untuk syaratnya: FILTER({gabung}{s} VSTACK(Data!B2:B6{s} Data!E2:E6)="{kopi}")'),
            "header": [rep, produk, unit],
            "kolom_angka": [3],
            "hasil": [r for r in semua if r[1] == kopi],
            "urutan_penting": True,
            "wajib_fungsi": ["VSTACK", "FILTER"],
            "pesan_lulus": ("FILTER doesn't care that the data came from two places."
                            if en else "FILTER tidak peduli datanya berasal dari dua tempat."),
        },
        {
            "lembar": f"{lembar}3",
            "judul": j(3, "Top three", "Tiga teratas"),
            "tugas": ("Show the three largest sales (by Units) across both branches, largest first."
                      if en else "Tampilkan tiga penjualan terbesar (menurut Unit) dari kedua cabang, terbesar di atas."),
            "petunjuk": f"TAKE(SORT({gabung}{s} 3{s} -1){s} 3)",
            "header": [rep, produk, unit],
            "kolom_angka": [3],
            "hasil": sorted(semua, key=lambda r: -r[2])[:3],
            "urutan_penting": True,
            "wajib_fungsi": ["VSTACK", "TAKE"],
            "pesan_lulus": ("Stack, sort, take: a leaderboard across branches in one formula."
                            if en else "Tumpuk, urutkan, ambil: papan peringkat lintas cabang dalam satu rumus."),
        },
        {
            "lembar": f"{lembar}4",
            "judul": j(4, "Reps and units", "Sales dan unit"),
            "tugas": ("Show just two columns for both branches: Rep and Units."
                      if en else "Tampilkan dua kolom saja untuk kedua cabang: Sales dan Unit."),
            "petunjuk": (f"Stack each column on its own, then put them side by side: HSTACK(VSTACK(Data!A2:A6{s} Data!F2:F6){s} VSTACK(Data!C2:C6{s} Data!G2:G6))"
                         if en else f"Tumpuk tiap kolom sendiri-sendiri, lalu susun berdampingan: HSTACK(VSTACK(Data!A2:A6{s} Data!F2:F6){s} VSTACK(Data!C2:C6{s} Data!G2:G6))"),
            "header": [rep, unit],
            "kolom_angka": [2],
            "hasil": [[r[0], r[2]] for r in semua],
            "urutan_penting": True,
            "wajib_fungsi": ["HSTACK", "VSTACK"],
            "pesan_lulus": ("VSTACK goes down, HSTACK goes across."
                            if en else "VSTACK menumpuk ke bawah, HSTACK menyusun ke samping."),
        },
    ]


if __name__ == "__main__":
    jalankan(
        "modul-dynamic-arrays/06-vstack",
        id_pelajaran="dynamic-arrays-06-vstack",
        skrip="scripts/buat_soal_vstack.py",
        id=dict(
            judul="VSTACK, HSTACK & CHOOSECOLS",
            modul_label="Modul 2 · Dynamic arrays · Pelajaran 6",
            header=list(data_lembar("id")[0]),
            data=data_lembar("id")[1:],
            kolom_angka=[3, 7],
            lebar_kolom=[10, 10, 8, 4, 10, 10, 8],
            soal=soal("id"),
            contoh="Dua kolom ditumpuk:   =VSTACK(Data!A2:A6; Data!F2:F6)",
        ),
        en=dict(
            judul="VSTACK, HSTACK & CHOOSECOLS",
            modul_label="Module 2 · Dynamic arrays · Lesson 6",
            header=list(data_lembar("en")[0]),
            data=data_lembar("en")[1:],
            kolom_angka=[3, 7],
            lebar_kolom=[10, 10, 8, 4, 10, 10, 8],
            soal=soal("en"),
            contoh="Two columns stacked:   =VSTACK(Data!A2:A6, Data!F2:F6)",
        ),
    )
