"""Membuat file soal dan kunci penilaian untuk pelajaran TEXTSPLIT, TEXTBEFORE & TEXTAFTER.

Jalankan dari akar repo:
    python scripts/buat_soal_textsplit.py [--bahasa en|id|semua]

Hasil:
    content/modul-fondasi-365/05-textsplit/<bahasa>/soal.xlsx  (diunduh pengguna)
    content/modul-fondasi-365/05-textsplit/<bahasa>/kunci.yaml (aturan penilaian, TIDAK dibagikan)

Data: direktori karyawan (nama lengkap, email, keahlian dipisah koma, kode kartu KOTA-TAHUN-NOMOR).
Spesifikasi: docs/specs/pelajaran-textsplit.md.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soal_umum import jalankan  # noqa: E402

DATA_EN = [
    ["Alex Morgan", "alex.morgan@brightlane.example", "Excel, SQL", "NYC-2019-0042"],
    ["Bella Chen", "bella.chen@brightlane.example", "Python, Excel, Power BI", "BOS-2021-0153"],
    ["Chloe Park", "chloe.park@harborview.example", "Excel, Power BI, SQL", "CHI-2020-0087"],
    ["David Ruiz", "d.ruiz@brightlane.example", "SQL", "NYC-2022-0210"],
    ["Emma Walsh", "emma.walsh@harborview.example", "Excel, Python", "SEA-2018-0019"],
    ["Felix Grant", "felix.grant@brightlane.example", "Power BI", "BOS-2023-0301"],
    ["Grace Lee", "grace.lee@harborview.example", "Excel, SQL, Python", "CHI-2021-0166"],
    ["Henry Adams", "h.adams@brightlane.example", "Excel", "NYC-2020-0095"],
    ["Isla Mae Novak", "isla.novak@harborview.example", "SQL, Power BI", "BOS-2019-0058"],
    ["Jack Turner", "jack.turner@brightlane.example", "Python, SQL", "CHI-2022-0244"],
]
DATA_ID = [
    ["Andi Pratama", "andi.pratama@cahayaniaga.example", "Excel, SQL", "JKT-2019-0042"],
    ["Bunga Lestari", "bunga.lestari@cahayaniaga.example", "Python, Excel, Power BI", "BDG-2021-0153"],
    ["Citra Wulandari", "citra.w@sinarmaju.example", "Excel, Power BI, SQL", "SBY-2020-0087"],
    ["Dedi Saputra", "dedi.saputra@cahayaniaga.example", "SQL", "JKT-2022-0210"],
    ["Eka Putri", "eka.putri@sinarmaju.example", "Excel, Python", "MDN-2018-0019"],
    ["Fajar Nugroho", "fajar.n@cahayaniaga.example", "Power BI", "BDG-2023-0301"],
    ["Gita Maharani", "gita.maharani@sinarmaju.example", "Excel, SQL, Python", "SBY-2021-0166"],
    ["Hadi Santoso", "hadi.santoso@cahayaniaga.example", "Excel", "JKT-2020-0095"],
    ["Intan Permata", "intan.permata@sinarmaju.example", "SQL, Power BI", "BDG-2019-0058"],
    ["Joko Ari Susanto", "joko.susanto@cahayaniaga.example", "Python, SQL", "SBY-2022-0244"],
]
# Joko punya tiga kata nama: TEXTBEFORE(" ") tetap mengambil kata pertama, TEXTAFTER(" ";-1) kata terakhir.


def keahlian_unik(data):
    return sorted({k for r in data for k in r[2].split(", ")}, key=str.lower)


def soal(bahasa: str) -> list[dict]:
    en = bahasa == "en"
    data = DATA_EN if en else DATA_ID
    s = "," if en else ";"
    target = "Chloe Park" if en else "Citra Wulandari"
    keahlian_target = next(r[2] for r in data if r[0] == target).split(", ")
    lembar = "Task" if en else "Soal"

    def j(n, a, b):
        return f"{lembar} {n} — {a if en else b}"

    return [
        {
            "lembar": f"{lembar}1",
            "judul": j(1, "First names", "Nama depan"),
            "tugas": ("Show the first name of every employee: the text before the first space."
                      if en else "Tampilkan nama depan semua karyawan: teks sebelum spasi pertama."),
            "petunjuk": f'TEXTBEFORE(Data!A2:A11{s} " ")',
            "header": ["First name" if en else "Nama depan"],
            "kolom_angka": [],
            "hasil": [[r[0].split(" ")[0]] for r in data],
            "urutan_penting": True,
            "wajib_fungsi": ["TEXTBEFORE"],
            "pesan_lulus": ("One formula for the whole column, and it updates when a name changes."
                            if en else "Satu rumus untuk seluruh kolom, dan ikut berubah bila nama berubah."),
        },
        {
            "lembar": f"{lembar}2",
            "judul": j(2, "Badge number", "Nomor kartu"),
            "tugas": ("Show the number at the end of every badge code (the part after the last hyphen), keeping the leading zeros."
                      if en else "Tampilkan nomor di akhir setiap kode kartu (bagian setelah tanda hubung terakhir), lengkap dengan nol di depannya."),
            "petunjuk": (f'TEXTAFTER(Data!D2:D11{s} "-"{s} -1). The -1 counts from the end.'
                         if en else f'TEXTAFTER(Data!D2:D11{s} "-"{s} -1). Angka -1 berarti dihitung dari belakang.'),
            "header": ["Number" if en else "Nomor"],
            "kolom_angka": [],
            "hasil": [[r[3].rsplit("-", 1)[1]] for r in data],
            "urutan_penting": True,
            "wajib_fungsi": ["TEXTAFTER"],
            "pesan_lulus": ("The result is text, so 0042 keeps its zeros."
                            if en else "Hasilnya teks, jadi 0042 tetap dengan nolnya."),
        },
        {
            "lembar": f"{lembar}3",
            "judul": j(3, f"{target}'s skills", f"Keahlian {target}"),
            "tugas": (f"Look up {target}'s skills and split them into separate columns, one skill per cell."
                      if en else f"Cari keahlian {target} lalu pecah ke kolom terpisah, satu keahlian per sel."),
            "petunjuk": f'TEXTSPLIT(XLOOKUP("{target}"{s} Data!A2:A11{s} Data!C2:C11){s} ", ")',
            "header": [f"Skill {i}" if en else f"Keahlian {i}" for i in (1, 2, 3)],
            "kolom_angka": [],
            "hasil": [keahlian_target],
            "urutan_penting": True,
            "wajib_fungsi": ["TEXTSPLIT"],
            "pesan_lulus": ("The delimiter is comma + space, so no cell starts with a stray space."
                            if en else "Pemisahnya koma + spasi, jadi tidak ada sel yang diawali spasi."),
        },
        {
            "lembar": f"{lembar}4",
            "judul": j(4, "All skills", "Semua keahlian"),
            "tugas": ("List every skill that appears in the directory once, sorted A to Z."
                      if en else "Tampilkan setiap keahlian yang ada di direktori, masing-masing sekali, urut A sampai Z."),
            "petunjuk": (f'Join all the cells first, then split them into rows: SORT(UNIQUE(TEXTSPLIT(TEXTJOIN(", "{s} TRUE{s} Data!C2:C11){s} {s} ", ")))'),
            "header": ["Skill" if en else "Keahlian"],
            "kolom_angka": [],
            "hasil": [[k] for k in keahlian_unik(data)],
            "urutan_penting": True,
            "wajib_fungsi": ["TEXTSPLIT", "TEXTJOIN"],
            "pesan_lulus": ("Join, split, dedupe, sort: four 365 functions in one formula."
                            if en else "Gabung, pecah, buang duplikat, urutkan: empat fungsi 365 dalam satu rumus."),
        },
    ]


assert keahlian_unik(DATA_EN) == keahlian_unik(DATA_ID) == ["Excel", "Power BI", "Python", "SQL"]

if __name__ == "__main__":
    jalankan(
        "modul-fondasi-365/05-textsplit",
        id_pelajaran="fondasi-365-05-textsplit",
        skrip="scripts/buat_soal_textsplit.py",
        id=dict(
            judul="TEXTSPLIT, TEXTBEFORE & TEXTAFTER",
            modul_label="Modul 1 · Fondasi 365 · Pelajaran 5",
            header=["Karyawan", "Email", "Keahlian", "Kartu"],
            data=DATA_ID,
            kolom_angka=[],
            lebar_kolom=[20, 34, 24, 15],
            soal=soal("id"),
            contoh='Domain email satu karyawan:   =TEXTAFTER(Data!B2; "@")',
        ),
        en=dict(
            judul="TEXTSPLIT, TEXTBEFORE & TEXTAFTER",
            modul_label="Module 1 · Foundations 365 · Lesson 5",
            header=["Employee", "Email", "Skills", "Badge"],
            data=DATA_EN,
            kolom_angka=[],
            lebar_kolom=[14, 32, 24, 15],
            soal=soal("en"),
            contoh='The email domain of one employee:   =TEXTAFTER(Data!B2, "@")',
        ),
    )
