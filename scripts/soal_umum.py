"""Pembuat file soal (.xlsx) dan kunci penilaian (kunci.yaml) yang dipakai semua pelajaran.

Setiap skrip pelajaran (mis. buat_soal_filter.py) cukup mendefinisikan data dan daftar
soal per bahasa, lalu memanggil `jalankan(...)`. Hasilnya ditulis ke content/<modul>/<pelajaran>/<bahasa>/
(docs/specs/i18n.md). Opsi baris perintah:

    --bahasa en|id|semua   bahasa yang dibuat (bawaan: semua bahasa yang ada di skrip)
    --keluar FOLDER        akar keluaran pengganti content/ (mis. untuk membandingkan hasil)
 Nilai yang diharapkan dihitung di Python dan
hanya disimpan di kunci.yaml, tidak di file soal, supaya pengguna tidak bisa melihat kunci.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.utils import get_column_letter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from grader.tanggal import NUMBER_FORMAT, ke_iso, _kolom  # noqa: E402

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

# Teks tetap di file soal, per bahasa. Teks khusus pelajaran (judul, data, soal, pesan) ada di skrip pelajaran.
TEKS_UMUM = {
    "id": {
        "produk": "Belajar Excel 365",
        "lembar_petunjuk": "Petunjuk",
        "judul": "Latihan {judul} — Belajar Excel 365",
        "cara": "Cara mengerjakan",
        "l1": "1. Buka file ini di Excel 365 atau Excel for the web (gratis dengan akun Microsoft).",
        "l2_tabel": "2. Data ada di lembar \"Data\" sebagai Excel Table bernama {tabel} (A1:{akhir}). Rujuk kolomnya dengan {tabel}[NamaKolom]. Jangan ubah lembar itu.",
        "l2": "2. Data ada di lembar \"Data\" (A1:{akhir}). Jangan ubah lembar itu.",
        "l3_bantu": "3. Di setiap lembar soal, tulis rumus di sel kuning (A5, dan di beberapa soal satu sel kuning lagi). Hasilnya akan tumpah (spill) ke bawah dan ke kanan.",
        "l3": "3. Di setiap lembar soal, tulis SATU rumus di sel kuning A5. Hasilnya akan tumpah (spill) ke bawah dan ke kanan.",
        "l4_bantu": "4. Pastikan area di bawah dan di kanan sel rumus kosong, supaya tidak muncul #SPILL!.",
        "l4": "4. Pastikan area di bawah dan di kanan A5 kosong, supaya tidak muncul #SPILL!.",
        "l5": "5. Simpan file (.xlsx), lalu unggah di halaman pelajaran untuk dinilai otomatis.",
        "ket": "Keterangan sel",
        "ket_isi": "Sel berwarna kuning = tempat kamu menulis rumus. Sel lain tidak perlu diubah.",
        "contoh": "Contoh format jawaban (bukan salah satu soal)",
        "pemisah": "Catatan pemisah argumen",
        "pemisah_isi": "Excel dengan pengaturan wilayah Indonesia memakai titik koma (;). Pengaturan Inggris memakai koma (,). Pakai yang sesuai Excel-mu; keduanya dinilai sama.",
        "sumber": "Sumber: data contoh fiktif untuk latihan.",
        "a3_bantu": "Tulis rumus di sel kuning {bantu}, lalu di sel kuning {sel}. Yang dinilai: {sel}. Petunjuk ada di komentar sel {sel}.",
        "a3": "Tulis rumusmu di sel kuning A5. Petunjuk ada di komentar sel A5.",
        "petunjuk": "Petunjuk: ",
    },
    "en": {
        "produk": "Learn Excel 365",
        "lembar_petunjuk": "Instructions",
        "judul": "{judul} practice — Learn Excel 365",
        "cara": "How to work through it",
        "l1": "1. Open this file in Excel 365 or Excel for the web (free with a Microsoft account).",
        "l2_tabel": "2. The data is on the \"Data\" sheet as an Excel Table named {tabel} (A1:{akhir}). Refer to its columns with {tabel}[ColumnName]. Do not change that sheet.",
        "l2": "2. The data is on the \"Data\" sheet (A1:{akhir}). Do not change that sheet.",
        "l3_bantu": "3. On each task sheet, write formulas in the yellow cells (A5, and one more yellow cell in some tasks). The results spill down and to the right.",
        "l3": "3. On each task sheet, write ONE formula in the yellow cell A5. The result spills down and to the right.",
        "l4_bantu": "4. Keep the area below and to the right of each formula cell empty, so you do not get #SPILL!.",
        "l4": "4. Keep the area below and to the right of A5 empty, so you do not get #SPILL!.",
        "l5": "5. Save the file (.xlsx), then upload it on the lesson page to have it graded automatically.",
        "ket": "Cell key",
        "ket_isi": "Yellow cells = where you write formulas. No other cell needs changing.",
        "contoh": "Example answer format (not one of the tasks)",
        "pemisah": "A note on argument separators",
        "pemisah_isi": "Excel set to a region like the United States uses commas (,). Regions like Indonesia use semicolons (;). Use whichever your Excel uses; both are graded the same.",
        "sumber": "Source: fictional sample data for practice.",
        "a3_bantu": "Write a formula in the yellow cell {bantu}, then in the yellow cell {sel}. Graded: {sel}. The hint is in the comment on cell {sel}.",
        "a3": "Write your formula in the yellow cell A5. The hint is in the comment on cell A5.",
        "petunjuk": "Hint: ",
    },
}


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
              tabel: str | None = None, bahasa: str = "id", format: dict | None = None) -> None:
    """kolom_angka: nomor kolom (1-based) yang diberi format ribuan.
    tabel: bila diisi, data di lembar Data dijadikan Excel Table dengan nama ini.
    format: kolom data bertanggal/berjam, mis. {"B": "tanggal", "C": "jam"} (ADR 0015); nilainya date/time Python.
    Per soal, `format` ({1: "tanggal"}, kolom hasil 1-based) memformat sel jawaban dan ikut ke kunci.yaml."""
    T = TEKS_UMUM[bahasa]
    format_data = {_kolom(k) + 1: f for k, f in (format or {}).items()}
    akhir = f"{get_column_letter(len(header))}{len(data) + 1}"
    bantu = any(s.get("sel_bantu") for s in soal)
    wb = Workbook()

    ws = wb.active
    ws.title = T["lembar_petunjuk"]
    ws.sheet_view.showGridLines = False
    ws.column_dimensions["A"].width = 4
    ws.column_dimensions["B"].width = 100
    rows = [
        (T["judul"].format(judul=judul), f_title),
        (modul_label, f_sub),
        ("", None),
        (T["cara"], f_bold),
        (T["l1"], f_body),
        ((T["l2_tabel"] if tabel else T["l2"]).format(tabel=tabel, akhir=akhir), f_body),
        (T["l3_bantu"] if bantu else T["l3"], f_body),
        (T["l4_bantu"] if bantu else T["l4"], f_body),
        (T["l5"], f_body),
        ("", None),
        (T["ket"], f_bold),
        (T["ket_isi"], f_body),
        ("", None),
        (T["contoh"], f_bold),
        (contoh, f_body),
        ("", None),
        (T["pemisah"], f_bold),
        (T["pemisah_isi"], f_body),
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
            if f := format_data.get(j):
                c.number_format = NUMBER_FORMAT[bahasa][f]
    ws.freeze_panes = "A2"
    if tabel:
        t = Table(displayName=tabel, ref=f"A1:{akhir}")
        t.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
        ws.add_table(t)
    cat = ws.cell(row=1, column=len(header) + 2, value=T["sumber"])
    cat.font = f_sub

    for s in soal:
        ws = wb.create_sheet(s["lembar"])
        _lebar(ws, s.get("header", header), lebar_kolom)
        ws["A1"], ws["A1"].font = s["judul"], f_title
        ws["A2"], ws["A2"].font = s["tugas"], f_body
        sel, bantu = s.get("sel", "A5"), s.get("sel_bantu")
        ws["A3"] = T["a3_bantu"].format(bantu=bantu, sel=sel) if bantu else T["a3"]
        ws["A3"].font = f_sub
        _baris_judul(ws, s.get("header", header), 4)
        for alamat in filter(None, (bantu, sel)):
            ws[alamat].fill, ws[alamat].border = fill_input, box
        ws[sel].comment = Comment(T["petunjuk"] + s["petunjuk"], T["produk"], width=320, height=110)
        for r in range(5, 5 + max(len(data), len(s["hasil"])) + 1):
            for j in s.get("kolom_angka", kolom_angka):
                ws.cell(row=r, column=j).number_format = NUM
            for j, f in s.get("format", {}).items():
                ws.cell(row=r, column=int(j)).number_format = NUMBER_FORMAT[bahasa][f]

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
            *[f"      - {json.dumps(r, ensure_ascii=False, default=ke_iso)}" for r in s["hasil"]],
            *([f"    format: {json.dumps({str(k): v for k, v in s['format'].items()})}   # kolom hasil (1-based) bertanggal/berjam; nilai ISO dibandingkan sebagai nomor seri"] if s.get("format") else []),
            f"    urutan_penting: {'true' if s.get('urutan_penting') else 'false'}",
            *(["    spasi_penting: true          # spasi di awal/akhir teks ikut dinilai"] if s.get("spasi_penting") else []),
            f"    toleransi: {s.get('toleransi', 0.01)}",
            f"    wajib_fungsi: {json.dumps(s['wajib_fungsi'])}   # dicek di teks rumus",
            "    pesan:",
            f"      lulus: {json.dumps(s['pesan_lulus'], ensure_ascii=False)}",
            f"      petunjuk: {json.dumps(s['petunjuk'], ensure_ascii=False)}",
        ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def buat_pelajaran(folder: str, *, id_pelajaran: str, skrip: str, bahasa: str, akar: Path = KONTEN, **kw) -> Path:
    """Tulis soal.xlsx dan kunci.yaml satu bahasa ke <akar>/<folder>/<bahasa>/."""
    out = akar / folder / bahasa
    out.mkdir(parents=True, exist_ok=True)
    buat_xlsx(out / "soal.xlsx", bahasa=bahasa, soal=kw["soal"], **{k: v for k, v in kw.items() if k != "soal"})
    buat_kunci(out / "kunci.yaml", id_pelajaran=id_pelajaran, skrip=skrip, soal=kw["soal"])
    return out


def jalankan(folder: str, *, id_pelajaran: str, skrip: str, **versi: dict) -> list[Path]:
    """Titik masuk skrip pelajaran. `versi` berisi isi per bahasa: jalankan(..., id={...}, en={...}).

    Struktur soal (urutan, sel, wajib_fungsi) harus sama di semua versi; tests/test_kartu.py memeriksanya.
    Nama lembar soal boleh berbeda (Soal1/Task1): progres memakai urutan soal (ADR 0012)."""
    tak_dikenal = set(versi) - set(TEKS_UMUM)
    if tak_dikenal:
        raise ValueError(f"bahasa tidak dikenal: {sorted(tak_dikenal)}")
    ap = argparse.ArgumentParser(description=f"Buat soal.xlsx dan kunci.yaml untuk {folder}")
    ap.add_argument("--bahasa", choices=[*TEKS_UMUM, "semua"], default="semua")
    ap.add_argument("--keluar", type=Path, default=KONTEN, help="akar keluaran (bawaan: content/)")
    arg = ap.parse_args()
    pilihan = list(versi) if arg.bahasa == "semua" else [arg.bahasa]
    belum = [b for b in pilihan if b not in versi]
    if belum:
        sys.exit(f"{skrip} belum punya versi bahasa {', '.join(belum)}")
    hasil = []
    for b in pilihan:
        out = buat_pelajaran(folder, id_pelajaran=id_pelajaran, skrip=skrip, bahasa=b, akar=arg.keluar, **versi[b])
        print("OK:", out)
        hasil.append(out)
    return hasil
