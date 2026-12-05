"""Membuat file soal dan kunci penilaian untuk pelajaran FILTER.

Jalankan dari akar repo:
    python scripts/buat_soal_filter.py

Hasil:
    content/modul-dynamic-arrays/02-filter/soal.xlsx  (diunduh pengguna)
    content/modul-dynamic-arrays/02-filter/kunci.yaml (aturan penilaian, TIDAK dibagikan)

Nilai yang diharapkan dihitung di Python dari DATA, bukan disimpan di file soal,
supaya pengguna tidak bisa melihat kunci jawaban.
"""
import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

OUT = Path(__file__).resolve().parent.parent / "content" / "modul-dynamic-arrays" / "02-filter"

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
        "pesan_lulus": "Rapi sekali.",
    },
    {
        "lembar": "Soal2",
        "judul": "Soal 2 — Dua syarat (DAN)",
        "tugas": "Tampilkan penjualan Jawa Barat yang nilainya lebih dari 5.000.000.",
        "petunjuk": "Gabungkan dua syarat dengan tanda * dan bungkus tiap syarat dengan kurung. Tulis angka tanpa titik: 5000000.",
        "hasil": [r for r in DATA if r[1] == "Jawa Barat" and r[2] > 5000000],
        "pesan_lulus": "Mantap, dua syarat beres.",
    },
    {
        "lembar": "Soal3",
        "judul": "Soal 3 — Filter lalu urutkan",
        "tugas": "Tampilkan semua penjualan Jawa Timur, diurutkan dari penjualan terbesar.",
        "petunjuk": "Bungkus FILTER dengan SORT. Penjualan ada di kolom ke-3 hasil; -1 berarti urut menurun.",
        "hasil": sorted([r for r in DATA if r[1] == "Jawa Timur"], key=lambda r: -r[2]),
        "urutan_penting": True,
        "pesan_lulus": "Hasilnya terurut sempurna.",
    },
    {
        "lembar": "Soal4",
        "judul": "Soal 4 — Saat tidak ada hasil",
        "tugas": "Cari penjualan wilayah Sumatera Utara. Datanya tidak ada, jadi tampilkan teks: Tidak ada data",
        "petunjuk": "Tanpa argumen ketiga hasilnya #CALC!. Isi argumen ketiga (if_empty) dengan teks dalam tanda kutip.",
        "hasil": [["Tidak ada data"]],
        "pesan_lulus": "Sekarang tidak ada error yang menakutkan.",
    },
]

FONT = "Arial"
INK = "1C2230"
f_title = Font(name=FONT, size=16, bold=True, color=INK)
f_sub = Font(name=FONT, size=11, color="5D6577")
f_body = Font(name=FONT, size=11, color=INK)
f_bold = Font(name=FONT, size=11, bold=True, color=INK)
f_head = Font(name=FONT, size=11, bold=True, color="FFFFFF")
fill_head = PatternFill("solid", fgColor="3F4BD1")
fill_input = PatternFill("solid", fgColor="FFFF00")
fill_note = PatternFill("solid", fgColor="FFF4E0")
thin = Side(style="thin", color="DFE3EA")
box = Border(left=thin, right=thin, top=thin, bottom=thin)
NUM = "#,##0"
WIDTHS = {"A": 18, "B": 16, "C": 14, "D": 10, "E": 4, "F": 60}


def widths(ws):
    for col, w in WIDTHS.items():
        ws.column_dimensions[col].width = w


def header_row(ws, row):
    for j, h in enumerate(HEADER, start=1):
        c = ws.cell(row=row, column=j, value=h)
        c.font, c.fill, c.border = f_head, fill_head, box
        c.alignment = Alignment(horizontal="center")


def build_xlsx(path):
    wb = Workbook()

    # --- Petunjuk ---
    ws = wb.active
    ws.title = "Petunjuk"
    ws.sheet_view.showGridLines = False
    ws.column_dimensions["A"].width = 4
    ws.column_dimensions["B"].width = 100
    rows = [
        ("Latihan FILTER — Belajar Excel 365", f_title),
        ("Modul 2 · Dynamic arrays · Pelajaran 2", f_sub),
        ("", None),
        ("Cara mengerjakan", f_bold),
        ("1. Buka file ini di Excel 365 atau Excel for the web (gratis dengan akun Microsoft).", f_body),
        ("2. Data penjualan ada di lembar \"Data\" (A1:D11). Jangan ubah lembar itu.", f_body),
        ("3. Di setiap lembar Soal1 sampai Soal4, tulis SATU rumus di sel kuning A5. Hasilnya akan tumpah (spill) ke bawah dan ke kanan.", f_body),
        ("4. Pastikan area di bawah dan di kanan A5 kosong, supaya tidak muncul #SPILL!.", f_body),
        ("5. Simpan file (.xlsx), lalu unggah di halaman pelajaran untuk dinilai otomatis.", f_body),
        ("", None),
        ("Keterangan sel", f_bold),
        ("Sel berwarna kuning = tempat kamu menulis rumus. Sel lain tidak perlu diubah.", f_body),
        ("", None),
        ("Contoh format jawaban (bukan salah satu soal)", f_bold),
        ("Menampilkan penjualan wilayah Bali:   =FILTER(Data!A2:D11; Data!B2:B11=\"Bali\")", f_body),
        ("", None),
        ("Catatan pemisah argumen", f_bold),
        ("Excel dengan pengaturan wilayah Indonesia memakai titik koma (;). Pengaturan Inggris memakai koma (,). Pakai yang sesuai Excel-mu; keduanya dinilai sama.", f_body),
    ]
    for i, (text, font) in enumerate(rows, start=1):
        c = ws.cell(row=i, column=2, value=text)
        if font:
            c.font = font
        c.alignment = Alignment(wrap_text=True, vertical="top")
    ws["B12"].fill = fill_input
    ws["B15"].fill = fill_note

    # --- Data ---
    ws = wb.create_sheet("Data")
    widths(ws)
    header_row(ws, 1)
    for i, row in enumerate(DATA, start=2):
        for j, v in enumerate(row, start=1):
            c = ws.cell(row=i, column=j, value=v)
            c.font, c.border = f_body, box
            if j == 3:
                c.number_format = NUM
    ws.freeze_panes = "A2"
    ws["F1"] = "Sumber: data contoh fiktif untuk latihan."
    ws["F1"].font = f_sub

    # --- Soal ---
    for s in SOAL:
        ws = wb.create_sheet(s["lembar"])
        widths(ws)
        ws["A1"], ws["A1"].font = s["judul"], f_title
        ws["A2"], ws["A2"].font = s["tugas"], f_body
        ws["A3"] = "Tulis rumusmu di sel kuning A5. Petunjuk ada di komentar sel A5."
        ws["A3"].font = f_sub
        header_row(ws, 4)
        a5 = ws["A5"]
        a5.fill, a5.border = fill_input, box
        a5.comment = Comment("Petunjuk: " + s["petunjuk"], "Belajar Excel 365", width=320, height=110)
        # Format angka untuk kolom Penjualan di area jawaban supaya hasil tumpah rapi.
        for r in range(5, 16):
            ws.cell(row=r, column=3).number_format = NUM

    wb.active = 0
    wb.save(path)


def build_kunci(path):
    lines = [
        "# Aturan penilaian pelajaran FILTER. Dibuat oleh scripts/buat_soal_filter.py — jangan diedit manual.",
        "# File ini TIDAK dibagikan ke pengguna.",
        "id: dynamic-arrays-02-filter",
        "file_soal: soal.xlsx",
        "soal:",
    ]
    for s in SOAL:
        lines += [
            f"  - lembar: {s['lembar']}",
            "    sel: A5                 # sel rumus = sudut kiri atas area spill",
            "    hasil_diharapkan:",
            *[f"      - {json.dumps(r, ensure_ascii=False)}" for r in s["hasil"]],
            f"    urutan_penting: {'true' if s.get('urutan_penting') else 'false'}",
            "    toleransi: 0.01",
            "    wajib_fungsi: [FILTER]   # dicek di teks rumus",
            "    pesan:",
            f"      lulus: {json.dumps(s['pesan_lulus'], ensure_ascii=False)}",
            f"      petunjuk: {json.dumps(s['petunjuk'], ensure_ascii=False)}",
        ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    build_xlsx(OUT / "soal.xlsx")
    build_kunci(OUT / "kunci.yaml")
    print("OK:", OUT)
