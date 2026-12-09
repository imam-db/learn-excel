"""Membuat file soal dan kunci penilaian untuk pelajaran REGEXTEST, REGEXEXTRACT & REGEXREPLACE.

Jalankan dari akar repo:
    python scripts/buat_soal_regex.py [--bahasa en|id|semua]

Hasil:
    content/modul-rumus-lanjutan/04-regex/<bahasa>/soal.xlsx  (diunduh pengguna)
    content/modul-rumus-lanjutan/04-regex/<bahasa>/kunci.yaml (aturan penilaian, TIDAK dibagikan)

Data: catatan dan email 8 pelanggan. Spesifikasi: docs/specs/pelajaran-regex.md.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soal_umum import jalankan  # noqa: E402

DATA = {
    "en": [
        ["Alex", "Paid INV-1023 on 3 May, call 0812-3456-7890", "alex@mail.com"],
        ["Bella", "inv-1047 pending; phone 0813 2222 1111", "bella.mail.com"],
        ["Chloe", "Refund for INV-1102. Tel: 081299998888", "chloe@shop.co"],
        ["David", "No invoice yet", "david@mail"],
        ["Emma", "INV-1150 and INV-1151 paid", "emma@mail.com"],
        ["Felix", "Call 0857-1234-5678 about INV-1203", "felix_s@mail.co.id"],
        ["Grace", "INV-1210 paid by transfer", "grace@@mail.com"],
        ["Henry", "Phone: 0878 9999 0000", "henry@mail.com"],
    ],
    "id": [
        ["Andi", "Lunas INV-1023 tgl 3 Mei, hub 0812-3456-7890", "andi@mail.com"],
        ["Bunga", "inv-1047 belum bayar; telp 0813 2222 1111", "bunga.mail.com"],
        ["Citra", "Refund INV-1102. Telp: 081299998888", "citra@toko.co"],
        ["Dedi", "Belum ada faktur", "dedi@mail"],
        ["Eka", "INV-1150 dan INV-1151 lunas", "eka@mail.com"],
        ["Fajar", "Hubungi 0857-1234-5678 soal INV-1203", "fajar_s@mail.co.id"],
        ["Gita", "INV-1210 lunas via transfer", "gita@@mail.com"],
        ["Hadi", "Telp: 0878 9999 0000", "hadi@mail.com"],
    ],
}
HEADER = {"en": ["Customer", "Note", "Email"], "id": ["Pelanggan", "Catatan", "Email"]}

POLA_EMAIL = r"^[^@\s]+@[^@\s]+\.[a-z]+$"
POLA_FAKTUR = r"INV-\d+"
POLA_TELP = r"08\d{2}[- ]?\d{4}[- ]?\d{4}"


def soal(b: str) -> list[dict]:
    en = b == "en"
    s = "," if en else ";"
    lembar = "Task" if en else "Soal"
    catatan = [r[1] for r in DATA[b]]
    email = [r[2] for r in DATA[b]]

    def faktur(t):
        m = re.search(POLA_FAKTUR, t, re.I)
        return m.group(0) if m else ""

    def telp(t):
        m = re.search(POLA_TELP, t)
        return re.sub(r"[- ]", "", m.group(0)) if m else ""

    def j(n, a, c):
        return f"{lembar} {n} — {a if en else c}"

    return [
        {
            "lembar": f"{lembar}1",
            "judul": j(1, "Valid email?", "Email valid?"),
            "tugas": ("For each customer, show TRUE if the email has the right shape: some text, one @, a domain, a dot, and letters at the end. Otherwise FALSE."
                      if en else "Untuk setiap pelanggan, tampilkan TRUE bila bentuk emailnya benar: teks, satu @, domain, titik, dan huruf di akhir. Selain itu FALSE."),
            "petunjuk": f'REGEXTEST(Data!C2:C9{s} "{POLA_EMAIL}")',
            "header": ["Valid"],
            "kolom_angka": [],
            "hasil": [[bool(re.search(POLA_EMAIL, e))] for e in email],
            "urutan_penting": True,
            "wajib_fungsi": ["REGEXTEST"],
            "pesan_lulus": ("One pattern checks every email at once."
                            if en else "Satu pola memeriksa semua email sekaligus."),
        },
        {
            "lembar": f"{lembar}2",
            "judul": j(2, "Invoice code", "Kode faktur"),
            "tugas": ("Pull the first invoice code (INV- followed by digits) out of each note, ignoring upper/lower case. Leave the cell blank when there is none."
                      if en else "Ambil kode faktur pertama (INV- diikuti angka) dari setiap catatan, tanpa membedakan huruf besar/kecil. Biarkan kosong bila tidak ada."),
            "petunjuk": (f'The 4th argument 1 ignores case; IFNA turns "not found" into "": IFNA(REGEXEXTRACT(Data!B2:B9{s} "{POLA_FAKTUR}"{s} 0{s} 1){s} "")'
                         if en else f'Argumen ke-4 bernilai 1 mengabaikan huruf besar/kecil; IFNA mengubah "tidak ketemu" menjadi "": IFNA(REGEXEXTRACT(Data!B2:B9{s} "{POLA_FAKTUR}"{s} 0{s} 1){s} "")'),
            "header": ["Invoice" if en else "Faktur"],
            "kolom_angka": [],
            "hasil": [[faktur(t)] for t in catatan],
            "urutan_penting": True,
            "wajib_fungsi": ["REGEXEXTRACT"],
            "pesan_lulus": ("The code is found wherever it sits in the note."
                            if en else "Kodenya ketemu di mana pun letaknya dalam catatan."),
        },
        {
            "lembar": f"{lembar}3",
            "judul": j(3, "Phone number, digits only", "Nomor telepon, angka saja"),
            "tugas": ("Pull the phone number (starts with 08, 12 digits, maybe with dashes or spaces) out of each note and keep only the digits. Leave the cell blank when there is none."
                      if en else "Ambil nomor telepon (diawali 08, 12 digit, mungkin dengan tanda hubung atau spasi) dari setiap catatan dan sisakan angkanya saja. Biarkan kosong bila tidak ada."),
            "petunjuk": (f'Extract first, then remove dashes and spaces: IFNA(REGEXREPLACE(REGEXEXTRACT(Data!B2:B9{s} "{POLA_TELP}"){s} "[- ]"{s} ""){s} "")'
                         if en else f'Ambil dulu, lalu buang tanda hubung dan spasi: IFNA(REGEXREPLACE(REGEXEXTRACT(Data!B2:B9{s} "{POLA_TELP}"){s} "[- ]"{s} ""){s} "")'),
            "header": ["Phone" if en else "Telepon"],
            "kolom_angka": [],
            "hasil": [[telp(t)] for t in catatan],
            "urutan_penting": True,
            "wajib_fungsi": ["REGEXEXTRACT", "REGEXREPLACE"],
            "pesan_lulus": ("The result is text, so the leading 0 stays."
                            if en else "Hasilnya teks, jadi angka 0 di depan tetap ada."),
        },
        {
            "lembar": f"{lembar}4",
            "judul": j(4, "Masked email", "Email disamarkan"),
            "tugas": ("Mask each email: keep the first letter, replace the rest of the name before @ with ***, and keep everything from @ on (e.g. a***@mail.com)."
                      if en else "Samarkan setiap email: sisakan huruf pertama, ganti sisa nama sebelum @ dengan ***, dan pertahankan bagian mulai dari @ (mis. a***@mail.com)."),
            "petunjuk": (f'Capture the first letter with ( ) and put it back with $1: REGEXREPLACE(Data!C2:C9{s} "^([^@])[^@]*"{s} "$1***")'
                         if en else f'Tangkap huruf pertama dengan ( ) lalu kembalikan dengan $1: REGEXREPLACE(Data!C2:C9{s} "^([^@])[^@]*"{s} "$1***")'),
            "header": ["Email"],
            "kolom_angka": [],
            "hasil": [[re.sub(r"^([^@])[^@]*", r"\1***", e)] for e in email],
            "urutan_penting": True,
            "wajib_fungsi": ["REGEXREPLACE"],
            "pesan_lulus": ("Capture groups let you keep part of what matched."
                            if en else "Grup tangkap membuat sebagian yang cocok tetap dipakai."),
        },
    ]


if __name__ == "__main__":
    jalankan(
        "modul-rumus-lanjutan/04-regex",
        id_pelajaran="rumus-lanjutan-04-regex",
        skrip="scripts/buat_soal_regex.py",
        id=dict(
            judul="REGEXTEST, REGEXEXTRACT & REGEXREPLACE",
            modul_label="Modul 4 · Rumus lanjutan · Pelajaran 4",
            header=HEADER["id"],
            data=DATA["id"],
            kolom_angka=[],
            lebar_kolom=[12, 44, 22],
            soal=soal("id"),
            contoh='Catatan yang menyebut faktur:   =REGEXTEST(Data!B2:B9; "INV-\\d+"; 1)',
        ),
        en=dict(
            judul="REGEXTEST, REGEXEXTRACT & REGEXREPLACE",
            modul_label="Module 4 · Advanced formulas · Lesson 4",
            header=HEADER["en"],
            data=DATA["en"],
            kolom_angka=[],
            lebar_kolom=[12, 44, 22],
            soal=soal("en"),
            contoh='Notes that mention an invoice:   =REGEXTEST(Data!B2:B9, "INV-\\d+", 1)',
        ),
    )
