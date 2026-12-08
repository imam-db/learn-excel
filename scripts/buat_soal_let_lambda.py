"""Membuat file soal dan kunci penilaian untuk pelajaran LET & LAMBDA.

Jalankan dari akar repo:
    python scripts/buat_soal_let_lambda.py [--bahasa en|id|semua]

Hasil:
    content/modul-rumus-lanjutan/01-let-lambda/<bahasa>/soal.xlsx  (diunduh pengguna)
    content/modul-rumus-lanjutan/01-let-lambda/<bahasa>/kunci.yaml (aturan penilaian, TIDAK dibagikan)

Data: pesanan grosir (nomor pesanan, pelanggan, Qty, harga satuan). Aturan: diskon 10% bila nilai
kotor minimal 500 (rupiah: 500.000). Spesifikasi: docs/specs/pelajaran-let-lambda.md.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soal_umum import jalankan  # noqa: E402

# Satu sumber angka untuk kedua bahasa: harga versi Indonesia = harga versi Inggris x 1.000.
PESANAN = [  # (nomor, pelanggan en, pelanggan id, qty, harga USD)
    ("ORD-101", "Apex Foods", "Pangan Abadi", 12, 25),
    ("ORD-102", "Blue Harbor", "Warung Bahari", 30, 18),
    ("ORD-103", "Cedar Cafe", "Kafe Cemara", 8, 40),
    ("ORD-104", "Apex Foods", "Pangan Abadi", 25, 22),
    ("ORD-105", "Delta Market", "Toko Delta", 50, 9),
    ("ORD-106", "Elm Bakery", "Roti Elok", 15, 30),
    ("ORD-107", "Blue Harbor", "Warung Bahari", 20, 35),
    ("ORD-108", "Cedar Cafe", "Kafe Cemara", 5, 60),
    ("ORD-109", "Delta Market", "Toko Delta", 40, 12),
    ("ORD-110", "Elm Bakery", "Roti Elok", 18, 28),
]


def bersih(qty, harga, ambang):
    """Seperti LET(gross, qty*price, IF(gross>=ambang, gross*90%, gross))."""
    kotor = qty * harga
    return round(kotor * 0.9, 6) if kotor >= ambang else kotor


def ukuran(qty, kata):
    """Seperti IFS(qty>=40,"Bulk",qty>=20,"Large",TRUE,"Standard")."""
    return kata[0] if qty >= 40 else kata[1] if qty >= 20 else kata[2]


def soal(bahasa: str) -> list[dict]:
    en = bahasa == "en"
    skala = 1 if en else 1000
    data = [(n, q, h * skala) for n, _, _, q, h in PESANAN]
    ambang, batas_bersih, batas_harga = 500 * skala, 480 * skala, 20 * skala
    kata_ukuran = ("Bulk", "Large", "Standard") if en else ("Grosir", "Besar", "Standar")
    prio = ("Priority", "Normal") if en else ("Prioritas", "Biasa")
    nilai_bersih = [bersih(q, h, ambang) for _, q, h in data]
    lembar = "Task" if en else "Soal"
    s = ";" if not en else ","

    def j(nomor, en_teks, id_teks):
        return f"{'Task' if en else 'Soal'} {nomor} — {en_teks if en else id_teks}"

    return [
        {
            "lembar": f"{lembar}1",
            "judul": j(1, "Net amount", "Nilai bersih"),
            "tugas": ("Calculate the net amount of every order: gross = Qty × Price, with a 10% discount when the gross is 500 or more. Use LET so the gross is written only once."
                      if en else
                      "Hitung nilai bersih setiap pesanan: kotor = Qty × Harga, diskon 10% bila nilai kotor minimal 500.000. Pakai LET supaya nilai kotor cukup ditulis sekali."),
            "petunjuk": (f"LET(gross{s} Data!C2:C11*Data!D2:D11{s} IF(gross>={ambang}{s} gross*90%{s} gross))"
                         if en else
                         f"LET(kotor{s} Data!C2:C11*Data!D2:D11{s} IF(kotor>={ambang}{s} kotor*90%{s} kotor))"),
            "header": ["Net amount" if en else "Nilai bersih"],
            "kolom_angka": [1],
            "hasil": [[v] for v in nilai_bersih],
            "urutan_penting": True,
            "wajib_fungsi": ["LET"],
            "pesan_lulus": ("One name for the gross, and the discount rule reads like a sentence."
                            if en else "Satu nama untuk nilai kotor, dan aturan diskonnya terbaca seperti kalimat."),
        },
        {
            "lembar": f"{lembar}2",
            "judul": j(2, "Large orders", "Pesanan besar"),
            "tugas": (f"List the orders with a net amount of at least {batas_bersih}: the order number and its net amount."
                      if en else
                      f"Tampilkan pesanan dengan nilai bersih minimal {batas_bersih:,}".replace(",", ".") + ": nomor pesanan dan nilai bersihnya."),
            "petunjuk": (f"Name the gross, then the net (using the gross), then FILTER(HSTACK(Data!A2:A11{s} net){s} net>={batas_bersih})."
                         if en else
                         f"Beri nama nilai kotor, lalu nilai bersih (memakai kotor), lalu FILTER(HSTACK(Data!A2:A11{s} bersih){s} bersih>={batas_bersih})."),
            "header": ["Order", "Net amount"] if en else ["Pesanan", "Nilai bersih"],
            "kolom_angka": [2],
            "hasil": [[n, v] for (n, _, _), v in zip(data, nilai_bersih) if v >= batas_bersih],
            "urutan_penting": True,
            "wajib_fungsi": ["LET", "FILTER"],
            "pesan_lulus": ("The net amount is calculated once and used twice: in the result and in the condition."
                            if en else "Nilai bersih dihitung sekali dan dipakai dua kali: di hasil dan di syarat."),
        },
        {
            "lembar": f"{lembar}3",
            "judul": j(3, "Your own function", "Fungsi buatanmu"),
            "tugas": ("Label every order by its Qty with a LAMBDA: 40 or more Bulk, 20 or more Large, otherwise Standard. Call the LAMBDA directly, or save it in Name Manager and call it by name."
                      if en else
                      "Beri label setiap pesanan dari Qty-nya dengan LAMBDA: 40 ke atas Grosir, 20 ke atas Besar, selain itu Standar. Panggil LAMBDA langsung, atau simpan di Name Manager lalu panggil namanya."),
            "petunjuk": (f"LAMBDA(qty{s} IFS(qty>=40{s} \"Bulk\"{s} qty>=20{s} \"Large\"{s} TRUE{s} \"Standard\"))(Data!C2:C11)"
                         if en else
                         f"LAMBDA(qty{s} IFS(qty>=40{s} \"Grosir\"{s} qty>=20{s} \"Besar\"{s} TRUE{s} \"Standar\"))(Data!C2:C11)"),
            "header": ["Size" if en else "Ukuran"],
            "kolom_angka": [],
            "hasil": [[ukuran(q, kata_ukuran)] for _, q, _ in data],
            "urutan_penting": True,
            "wajib_fungsi": ["LAMBDA"],
            "pesan_lulus": ("Your first function of your own. Save it in Name Manager and the whole workbook can use it."
                            if en else "Fungsi buatanmu yang pertama. Simpan di Name Manager, dan seluruh workbook bisa memakainya."),
        },
        {
            "lembar": f"{lembar}4",
            "judul": j(4, "Priority orders", "Pesanan prioritas"),
            "tugas": (f"Mark an order Priority when its Qty is at least 20 AND its Price is at least {batas_harga}; otherwise Normal. Use MAP so AND works row by row."
                      if en else
                      f"Tandai pesanan Prioritas bila Qty minimal 20 DAN Harga minimal {batas_harga:,}".replace(",", ".") + "; selain itu Biasa. Pakai MAP supaya AND bekerja per baris."),
            "petunjuk": (f"MAP(Data!C2:C11{s} Data!D2:D11{s} LAMBDA(q{s} p{s} IF(AND(q>=20{s} p>={batas_harga}){s} \"Priority\"{s} \"Normal\")))"
                         if en else
                         f"MAP(Data!C2:C11{s} Data!D2:D11{s} LAMBDA(q{s} h{s} IF(AND(q>=20{s} h>={batas_harga}){s} \"Prioritas\"{s} \"Biasa\")))"),
            "header": ["Priority" if en else "Prioritas"],
            "kolom_angka": [],
            "hasil": [[prio[0] if q >= 20 and h >= batas_harga else prio[1]] for _, q, h in data],
            "urutan_penting": True,
            "wajib_fungsi": ["MAP", "LAMBDA"],
            "pesan_lulus": ("MAP hands the LAMBDA one Qty and one Price at a time, so AND works on each row."
                            if en else "MAP memberi LAMBDA satu Qty dan satu Harga setiap kali, jadi AND bekerja per baris."),
        },
    ]


def data_lembar(bahasa: str) -> list[list]:
    en = bahasa == "en"
    return [[n, p_en if en else p_id, q, h if en else h * 1000] for n, p_en, p_id, q, h in PESANAN]


assert [bersih(q, h, 500) for _, _, _, q, h in PESANAN][:2] == [300, 486]
assert [r[0] for r in soal("en")[1]["hasil"]] == ["ORD-102", "ORD-104", "ORD-107", "ORD-109"]
assert [r[0] for r in soal("id")[3]["hasil"]].count("Prioritas") == 2

if __name__ == "__main__":
    jalankan(
        "modul-rumus-lanjutan/01-let-lambda",
        id_pelajaran="rumus-lanjutan-01-let-lambda",
        skrip="scripts/buat_soal_let_lambda.py",
        id=dict(
            judul="LET & LAMBDA",
            modul_label="Modul 4 · Rumus lanjutan · Pelajaran 1",
            header=["Pesanan", "Pelanggan", "Qty", "Harga"],
            data=data_lembar("id"),
            kolom_angka=[4],
            lebar_kolom=[11, 16, 7, 11],
            soal=soal("id"),
            contoh="Nilai kotor satu pesanan dengan nama:   =LET(kotor; Data!C2*Data!D2; kotor)",
        ),
        en=dict(
            judul="LET & LAMBDA",
            modul_label="Module 4 · Advanced formulas · Lesson 1",
            header=["Order", "Customer", "Qty", "Price"],
            data=data_lembar("en"),
            kolom_angka=[4],
            lebar_kolom=[11, 14, 7, 9],
            soal=soal("en"),
            contoh="The gross amount of one order, with a name:   =LET(gross, Data!C2*Data!D2, gross)",
        ),
    )
