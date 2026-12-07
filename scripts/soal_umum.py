"""Pembuat file soal (.xlsx) dan kunci penilaian (kunci.yaml) yang dipakai semua pelajaran.

Setiap skrip pelajaran (mis. buat_soal_filter.py) cukup mendefinisikan data dan daftar
soal, lalu memanggil `buat_pelajaran(...)`. Nilai yang diharapkan dihitung di Python dan
hanya disimpan di kunci.yaml, tidak di file soal, supaya pengguna tidak bisa melihat kunci.
"""
from __future__ import annotations

import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.utils import get_column_letter

KONTEN = Path(__file__).resolve().parent.parent / "content"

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


def _lebar(ws, header, lebar_kolom):
    lebar_kolom = list(lebar_kolom[: len(header)]) + [14] * max(0, len(header) - len(lebar_kolom))
    for j, w in enumerate(lebar_kolom, start=1):
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.column_dimensions[get_column_letter(len(header) + 1)].width = 4
    ws.column_dimensions[get_column_letter(len(header) + 2)].width = 60


def _baris_judul(ws, header, row):
    for j, h in enumerate(header, start=1):
        if h is None:  # kolom jeda di antara dua area rumus
            continue
        c = ws.cell(row=row, column=j, value=h)
        c.font, c.fill, c.border = f_head, fill_head, box
        c.alignment = Alignment(horizontal="center")


def buat_xlsx(path: Path, *, judul: str, modul_label: str, header: list[str], data: list[list],
              kolom_angka: list[int], lebar_kolom: list[int], soal: list[dict], contoh: str,
              tabel: str | None = None) -> None:
    """kolom_angka: nomor kolom (1-based) yang diberi format ribuan.
    tabel: bila diisi, data di lembar Data dijadikan Excel Table dengan nama ini."""
    akhir = f"{get_column_letter(len(header))}{len(data) + 1}"
    wb = Workbook()

    ws = wb.active
    ws.title = "Petunjuk"
    ws.sheet_view.showGridLines = False
    ws.column_dimensions["A"].width = 4
    ws.column_dimensions["B"].width = 100
    rows = [
        (f"Latihan {judul} — Belajar Excel 365", f_title),
        (modul_label, f_sub),
        ("", None),
        ("Cara mengerjakan", f_bold),
        ("1. Buka file ini di Excel 365 atau Excel for the web (gratis dengan akun Microsoft).", f_body),
        ((f"2. Data ada di lembar \"Data\" sebagai Excel Table bernama {tabel} (A1:{akhir}). Rujuk kolomnya dengan {tabel}[NamaKolom]. Jangan ubah lembar itu."
          if tabel else f"2. Data ada di lembar \"Data\" (A1:{akhir}). Jangan ubah lembar itu."), f_body),
        (("3. Di setiap lembar soal, tulis rumus di sel kuning (A5, dan di beberapa soal satu sel kuning lagi). Hasilnya akan tumpah (spill) ke bawah dan ke kanan."
          if any(s.get("sel_bantu") for s in soal) else
          "3. Di setiap lembar soal, tulis SATU rumus di sel kuning A5. Hasilnya akan tumpah (spill) ke bawah dan ke kanan."), f_body),
        ("4. Pastikan area di bawah dan di kanan sel rumus kosong, supaya tidak muncul #SPILL!."
         if any(s.get("sel_bantu") for s in soal) else
         "4. Pastikan area di bawah dan di kanan A5 kosong, supaya tidak muncul #SPILL!.", f_body),
        ("5. Simpan file (.xlsx), lalu unggah di halaman pelajaran untuk dinilai otomatis.", f_body),
        ("", None),
        ("Keterangan sel", f_bold),
        ("Sel berwarna kuning = tempat kamu menulis rumus. Sel lain tidak perlu diubah.", f_body),
        ("", None),
        ("Contoh format jawaban (bukan salah satu soal)", f_bold),
        (contoh, f_body),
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

    ws = wb.create_sheet("Data")
    _lebar(ws, header, lebar_kolom)
    _baris_judul(ws, header, 1)
    for i, row in enumerate(data, start=2):
        for j, v in enumerate(row, start=1):
            c = ws.cell(row=i, column=j, value=v)
            c.font, c.border = f_body, box
            if j in kolom_angka:
                c.number_format = NUM
    ws.freeze_panes = "A2"
    if tabel:
        t = Table(displayName=tabel, ref=f"A1:{akhir}")
        t.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
        ws.add_table(t)
    cat = ws.cell(row=1, column=len(header) + 2, value="Sumber: data contoh fiktif untuk latihan.")
    cat.font = f_sub

    for s in soal:
        ws = wb.create_sheet(s["lembar"])
        _lebar(ws, s.get("header", header), lebar_kolom)
        ws["A1"], ws["A1"].font = s["judul"], f_title
        ws["A2"], ws["A2"].font = s["tugas"], f_body
        sel, bantu = s.get("sel", "A5"), s.get("sel_bantu")
        ws["A3"] = (f"Tulis rumus di sel kuning {bantu}, lalu di sel kuning {sel}. Yang dinilai: {sel}. Petunjuk ada di komentar sel {sel}."
                    if bantu else "Tulis rumusmu di sel kuning A5. Petunjuk ada di komentar sel A5.")
        ws["A3"].font = f_sub
        _baris_judul(ws, s.get("header", header), 4)
        for alamat in filter(None, (bantu, sel)):
            ws[alamat].fill, ws[alamat].border = fill_input, box
        ws[sel].comment = Comment("Petunjuk: " + s["petunjuk"], "Belajar Excel 365", width=320, height=110)
        for r in range(5, 5 + max(len(data), len(s["hasil"])) + 1):
            for j in s.get("kolom_angka", kolom_angka):
                ws.cell(row=r, column=j).number_format = NUM

    wb.active = 0
    wb.save(path)


def buat_kunci(path: Path, *, id_pelajaran: str, skrip: str, soal: list[dict]) -> None:
    lines = [
        f"# Aturan penilaian. Dibuat oleh {skrip} — jangan diedit manual.",
        "# File ini TIDAK dibagikan ke pengguna.",
        f"id: {id_pelajaran}",
        "file_soal: soal.xlsx",
        "soal:",
    ]
    for s in soal:
        lines += [
            f"  - lembar: {s['lembar']}",
            f"    sel: {s.get('sel', 'A5')}                 # sel rumus = sudut kiri atas area spill",
            *([f"    sel_bantu: {s['sel_bantu']}           # sel kuning lain yang dirujuk dengan #"] if s.get("sel_bantu") else []),
            "    hasil_diharapkan:",
            *[f"      - {json.dumps(r, ensure_ascii=False)}" for r in s["hasil"]],
            f"    urutan_penting: {'true' if s.get('urutan_penting') else 'false'}",
            *(["    spasi_penting: true          # spasi di awal/akhir teks ikut dinilai"] if s.get("spasi_penting") else []),
            "    toleransi: 0.01",
            f"    wajib_fungsi: {json.dumps(s['wajib_fungsi'])}   # dicek di teks rumus",
            "    pesan:",
            f"      lulus: {json.dumps(s['pesan_lulus'], ensure_ascii=False)}",
            f"      petunjuk: {json.dumps(s['petunjuk'], ensure_ascii=False)}",
        ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def buat_pelajaran(folder: str, *, id_pelajaran: str, skrip: str, **kw) -> Path:
    out = KONTEN / folder
    out.mkdir(parents=True, exist_ok=True)
    buat_xlsx(out / "soal.xlsx", soal=kw["soal"], **{k: v for k, v in kw.items() if k != "soal"})
    buat_kunci(out / "kunci.yaml", id_pelajaran=id_pelajaran, skrip=skrip, soal=kw["soal"])
    return out
