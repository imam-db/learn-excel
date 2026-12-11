"""Penilai otomatis jawaban latihan .xlsx.

Cara kerja (lihat docs/specs/mvp.md dan ADR 0002):
1. File unggahan diperiksa keamanannya (ukuran, zip bomb, makro).
2. Workbook dibaca dua kali: sekali untuk teks rumus, sekali untuk nilai tersimpan
   (cached values). Excel 365 menyimpan hasil terakhir di file, jadi penilai tidak
   perlu menghitung ulang dan selalu akurat terhadap Excel sungguhan.
3. Setiap soal di kunci.yaml dicocokkan: area spill dibaca dari atribut `ref` rumus
   array (dynamic array) atau, bila tidak ada, dipindai dari sel jangkar.
"""
from __future__ import annotations

import io
import re
import zipfile
from dataclasses import asdict, dataclass
from pathlib import Path

import yaml
from xml.sax.saxutils import escape

from openpyxl import load_workbook
from openpyxl.utils.cell import range_boundaries
from openpyxl.worksheet.formula import ArrayFormula

from .tanggal import dari_teks, ke_seri
from datetime import date, datetime, time



def terjemah(s: str) -> str:
    """Diganti aplikasi web dengan gettext bahasa permintaan (app/i18n.py). Bawaan: bahasa sumber (Inggris)."""
    return s


def _(s: str) -> str:
    return terjemah(s)


def N_(s: str) -> str:
    """Tandai string untuk diekstrak ke katalog terjemahan tanpa menerjemahkannya sekarang."""
    return s


MAKS_UKURAN = 5 * 1024 * 1024       # file unggahan
MAKS_UNZIP = 50 * 1024 * 1024       # total isi setelah diekstrak (cegah zip bomb)
MAKS_ENTRI_ZIP = 2000
MAKS_PINDAI = 200                   # batas pindai area bila tidak ada atribut ref

KODE_ERROR = {"#CALC!", "#SPILL!", "#NAME?", "#VALUE!", "#REF!", "#DIV/0!", "#N/A", "#NUM!", "#NULL!", "#FIELD!", "#BUSY!", "#BLOCKED!", "#CONNECT!", "#UNKNOWN!", "#GETTING_DATA"}
# Penyebab umum tiap kode error; diterjemahkan saat dipakai (_), karena bahasa baru diketahui per permintaan.
JELASKAN_ERROR = {
    "#CALC!": N_("For FILTER, this means no rows matched and the third argument (if_empty) is empty."),
    "#SPILL!": N_("The spill range is blocked by a cell that isn't empty. Clear the area to the right of and below the formula cell."),
    "#NAME?": N_("A function name is misspelled, text is missing its quotes, or your Excel doesn't support this function yet (it needs Excel 365 or Excel for the web)."),
    "#VALUE!": N_("Usually the ranges have different sizes, e.g. A2:D11 with B2:B10."),
    "#N/A": N_("The value you looked up wasn't found or no condition matched. For XLOOKUP, fill in the fourth argument (if_not_found); for IFS, add a final TRUE,\"...\" pair; for SWITCH, give a default result as the last argument."),
    "#REF!": N_("A reference points to a cell or sheet that doesn't exist."),
}


def _jelaskan(kode: str, awal: str) -> str:
    sebab = JELASKAN_ERROR.get(kode)
    return f"{awal} {_(sebab)}" if sebab else awal
# Error baru Excel 365 (#SPILL!, #CALC!) tersimpan di file sebagai #VALUE! ditambah "rich value"
# berisi errorType. Kode ini dipastikan dengan file yang disimpan Excel 365 (build 20729).
GALAT_KAYA = {8: "#SPILL!", 13: "#CALC!"}


class FileDitolak(Exception):
    """File unggahan tidak boleh atau tidak bisa dinilai."""


@dataclass
class HasilSoal:
    lembar: str
    lulus: bool
    kode: str
    pesan: str


def muat_kunci(path: str | Path) -> dict:
    with open(path, encoding="utf-8") as f:
        kunci = yaml.safe_load(f)
    # Kolom hasil bertanggal/berjam ditulis ISO di kunci.yaml; dibandingkan sebagai nomor seri (ADR 0015).
    for s in kunci.get("soal", []):
        fk = {int(c) - 1 for c in (s.get("format") or {})}
        if fk:
            s["hasil_diharapkan"] = [[_seri_iso(v) if j in fk else v for j, v in enumerate(r)] for r in s["hasil_diharapkan"]]
    return kunci


def _seri_iso(v):
    if isinstance(v, (date, datetime, time)):
        return ke_seri(v)
    s = dari_teks(v) if isinstance(v, str) else None
    return v if s is None else s


def periksa_file(data: bytes) -> None:
    if len(data) > MAKS_UKURAN:
        raise FileDitolak(_("The file is too large (max. %(mb)s MB).") % {"mb": MAKS_UKURAN // (1024 * 1024)})
    if not zipfile.is_zipfile(io.BytesIO(data)):
        raise FileDitolak(_("This isn't an .xlsx file. Save it from Excel as an Excel Workbook (.xlsx)."))
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        info = z.infolist()
        if len(info) > MAKS_ENTRI_ZIP or sum(i.file_size for i in info) > MAKS_UNZIP:
            raise FileDitolak(_("The file's contents are too large to grade."))
        names = {i.filename for i in info}
        if any(n.lower().endswith("vbaproject.bin") for n in names):
            raise FileDitolak(_("The file contains macros. Save it as a regular .xlsx (not .xlsm)."))
        if "[Content_Types].xml" not in names:
            raise FileDitolak(_("The .xlsx file is damaged or incomplete."))
        ct = z.read("[Content_Types].xml").decode("utf-8", "replace")
        if "spreadsheetml.sheet.main+xml" not in ct:
            raise FileDitolak(_("This file format isn't supported. Save it as an Excel Workbook (.xlsx)."))


def _teks_rumus(v) -> str | None:
    if isinstance(v, ArrayFormula):
        t = v.text or ""
    elif isinstance(v, str) and v.startswith("="):
        t = v
    else:
        return None
    return t[1:] if t.startswith("=") else t


def _bersihkan(rumus: str) -> str:
    """Buang awalan internal Excel (_xlfn., _xlws., _xlpm., _xleta.) supaya mudah dibaca.
    _xleta. menandai nama fungsi yang dipakai sebagai LAMBDA, mis. GROUPBY(..., _xleta.SUM)."""
    return re.sub(r"_xl(fn|ws|pm|eta)\.", "", rumus)


def _fungsi_dipakai(rumus: str) -> set[str]:
    tanpa_teks = re.sub(r'"[^"]*"', '""', _bersihkan(rumus))
    return {m.upper() for m in re.findall(r"([A-Za-z][A-Za-z0-9.]*)\s*\(", tanpa_teks)}


def _wajib_kurang(rumus: str, wajib: list[str]) -> list[str]:
    """Fungsi wajib yang belum dipakai. "#" berarti operator spill (A5#), yang di file Excel
    tersimpan sebagai _xlfn.ANCHORARRAY(A5)."""
    dipakai = _fungsi_dipakai(rumus)
    tanpa_teks = re.sub(r'"[^"]*"', '""', rumus)
    kurang = []
    for f in wajib:
        if f == "[]":  # rujukan berstruktur Excel Table, mis. Penjualan[Qty] atau [@Qty]
            if not re.search(r"(^|[^A-Za-z0-9_.])([A-Za-z_][A-Za-z0-9_.]*)?\[", tanpa_teks):
                kurang.append(f)
        elif f == "#":
            if "ANCHORARRAY" not in dipakai and not re.search(r"[A-Za-z]+\d+#", tanpa_teks):
                kurang.append(f)
        elif f.upper() not in dipakai:
            kurang.append(f)
    return kurang


def _nama_lambda(wb, ws) -> set[str]:
    """Nama terdefinisi (Name Manager) yang isinya LAMBDA, mis. OrderSize = LAMBDA(qty, ...).
    Memanggil nama seperti itu di sel dihitung sebagai memakai LAMBDA (docs/specs/pelajaran-let-lambda.md)."""
    nama = set()
    for daftar in (getattr(wb, "defined_names", {}), getattr(ws, "defined_names", {})):
        for n, dn in daftar.items():
            if "LAMBDA(" in _bersihkan(dn.attr_text or "").upper():
                nama.add(n.upper())
    return nama


def _area(ws_v, anchor, nilai_formula):
    """Kembalikan nilai area hasil sebagai list baris."""
    if isinstance(nilai_formula, ArrayFormula) and nilai_formula.ref:
        c1, r1, c2, r2 = range_boundaries(nilai_formula.ref)
    else:
        r1, c1 = anchor.row, anchor.column
        r2, c2 = r1, c1
        while r2 - r1 < MAKS_PINDAI and ws_v.cell(r2 + 1, c1).value is not None:
            r2 += 1
        while c2 - c1 < MAKS_PINDAI and ws_v.cell(r1, c2 + 1).value is not None:
            c2 += 1
    return [[ws_v.cell(r, c).value for c in range(c1, c2 + 1)] for r in range(r1, r2 + 1)]


def _galat_kaya(data: bytes, lembar: str, sel: str) -> str | None:
    """Kode error sebenarnya untuk sel yang tersimpan sebagai #VALUE! dengan atribut vm
    (rich value), mis. #SPILL! atau #CALC!. None bila tidak bisa ditentukan."""
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            baca = lambda n: z.read(n).decode("utf-8", "replace")  # noqa: E731
            wbx = baca("xl/workbook.xml")
            tag = re.search(r'<sheet\b[^>]*\bname="%s"[^>]*>' % re.escape(escape(lembar, {'"': "&quot;"})), wbx).group(0)
            rid = re.search(r'\br:id="([^"]+)"', tag).group(1)
            rel = next(r for r in re.findall(r"<Relationship\b[^>]*>", baca("xl/_rels/workbook.xml.rels")) if f'Id="{rid}"' in r)
            target = re.search(r'Target="([^"]+)"', rel).group(1)
            sx = baca(target.lstrip("/") if target.startswith("/") else "xl/" + target)
            c = re.search(r'<c\b[^>]*\br="%s"[^>]*>' % re.escape(sel), sx).group(0)
            vm = int(re.search(r'\bvm="(\d+)"', c).group(1))
            meta = baca("xl/metadata.xml")
            nilai_meta = re.search(r"<valueMetadata\b.*?</valueMetadata>", meta, re.S).group(0)
            rc = int(re.search(r'<rc\b[^>]*\bv="(\d+)"', re.findall(r"<bk>(.*?)</bk>", nilai_meta, re.S)[vm - 1]).group(1))
            masa_depan = re.search(r'<futureMetadata\b[^>]*name="XLRICHVALUE".*?</futureMetadata>', meta, re.S).group(0)
            i = int(re.search(r'<(?:\w+:)?rvb\b[^>]*\bi="(\d+)"', re.findall(r"<bk>(.*?)</bk>", masa_depan, re.S)[rc]).group(1))
            s_idx, isi = re.findall(r'<rv\b[^>]*\bs="(\d+)"[^>]*>(.*?)</rv>', baca("xl/richData/rdrichvalue.xml"), re.S)[i]
            struktur = re.findall(r"<s\b[^>]*>(.*?)</s>", baca("xl/richData/rdrichvaluestructure.xml"), re.S)[int(s_idx)]
            kunci = re.findall(r'<k\b[^>]*\bn="([^"]+)"', struktur)
            isi_v = re.findall(r"<v\b[^>]*>(.*?)</v>", isi, re.S)
            jenis = dict(zip(kunci, isi_v)).get("errorType")
            return GALAT_KAYA.get(int(jenis)) if jenis is not None else None
    except Exception:  # struktur tidak dikenal: pakai kode yang tersimpan apa adanya
        return None


def _norm(v, spasi_penting: bool = False):
    if v is None or (isinstance(v, str) and not v.strip() and not spasi_penting):
        return ("x", "")  # sel kosong = teks kosong (mis. sel kiri atas PIVOTBY)
    if isinstance(v, str):
        return ("s", (v if spasi_penting else v.strip()).casefold())
    if isinstance(v, bool):
        return ("b", v)
    if isinstance(v, (datetime, date, time)):
        return ("n", ke_seri(v))  # sel berformat tanggal/jam dibaca openpyxl sebagai datetime
    if isinstance(v, (int, float)):
        return ("n", float(v))
    return ("x", "" if v is None else str(v))


def _sama(a, b, tol: float, spasi_penting: bool = False) -> bool:
    na, nb = _norm(a, spasi_penting), _norm(b, spasi_penting)
    if na[0] == nb[0] == "n":
        return abs(na[1] - nb[1]) <= tol
    return na == nb


def _baris_sama(x, y, tol, spasi_penting=False):
    return all(_sama(a, b, tol, spasi_penting) for a, b in zip(x, y))


def _area_sama(aktual, diharap, tol, urutan_penting, spasi_penting=False):
    if urutan_penting:
        return all(_baris_sama(x, y, tol, spasi_penting) for x, y in zip(aktual, diharap))
    sisa = list(diharap)
    for baris in aktual:
        cocok = next((i for i, d in enumerate(sisa) if _baris_sama(baris, d, tol, spasi_penting)), None)
        if cocok is None:
            return False
        sisa.pop(cocok)
    return True


def periksa_soal(wb_f, wb_v, soal: dict, data: bytes | None = None) -> HasilSoal:
    lembar = soal["lembar"]
    pesan = soal.get("pesan", {})
    petunjuk = " " + _("Hint: %(petunjuk)s") % {"petunjuk": pesan["petunjuk"]} if pesan.get("petunjuk") else ""
    gagal = lambda kode, teks, hint=True: HasilSoal(lembar, False, kode, teks + (petunjuk if hint else ""))

    if lembar not in wb_f.sheetnames:
        return gagal("lembar_hilang", _('Sheet "%(lembar)s" was not found. Don\'t rename or delete the task sheets.') % {"lembar": lembar}, False)
    ws_f, ws_v = wb_f[lembar], wb_v[lembar]
    sel = soal["sel"]
    c_f, c_v = ws_f[sel], ws_v[sel]
    rumus = _teks_rumus(c_f.value)

    if rumus is None:
        if c_f.value is None:
            return gagal("kosong", _("Cell %(sel)s is still empty. Write your formula in the yellow cell %(sel)s.") % {"sel": sel}, False)
        return gagal("bukan_rumus", _("Cell %(sel)s contains a typed value, not a formula. Write a formula that starts with =.") % {"sel": sel})

    nilai = c_v.value
    if c_v.data_type == "e" or (isinstance(nilai, str) and nilai.strip() in KODE_ERROR):
        kode = str(nilai).strip()
        if kode == "#VALUE!" and data is not None:
            kode = _galat_kaya(data, lembar, sel) or kode
        return gagal("error", _jelaskan(kode, _("Your formula returns %(kode)s.") % {"kode": kode}))
    if nilai is None:
        return gagal("belum_dihitung", _("The formula is there but its result wasn't saved. Open the file in Excel 365 or Excel for the web, make sure the result shows, save, and upload again."), False)

    aktual = _area(ws_v, c_f, c_f.value)
    diharap = soal["hasil_diharapkan"]
    tol = float(soal.get("toleransi", 0))
    format_kolom = {int(c) - 1: f for c, f in (soal.get("format") or {}).items()}
    if any(f in ("jam", "tanggal_jam") for f in format_kolom.values()):
        tol = min(tol, 1 / 86400)  # jam: selisih paling banyak satu detik
    ra, ca = len(aktual), len(aktual[0]) if aktual else 0
    rd, cd = len(diharap), len(diharap[0])

    if (ra, ca) != (rd, cd):
        if ca != cd:
            teks = _("Your result has %(a)s columns; it should have %(d)s. Check the first argument (array).") % {"a": ca, "d": cd}
        else:
            teks = _("Your result has %(a)s rows; it should have %(d)s. Check the condition again.") % {"a": ra, "d": rd}
        return gagal("ukuran_beda", teks)

    galat_di_area = next((str(v).strip() for baris in aktual for v in baris
                          if isinstance(v, str) and v.strip() in KODE_ERROR), None)
    if galat_di_area:
        return gagal("error_sebagian", _jelaskan(galat_di_area, _("Some cells in your result contain %(kode)s.") % {"kode": galat_di_area}))

    urutan_penting = bool(soal.get("urutan_penting"))
    spasi = bool(soal.get("spasi_penting"))
    if not _area_sama(aktual, diharap, tol, urutan_penting, spasi):
        if spasi and _area_sama(aktual, diharap, tol, urutan_penting):
            return gagal("spasi_beda", _("Almost right, but some text has extra spaces at the start or end (invisible, but they count). Clean them up with TRIM."))
        if urutan_penting and _area_sama(aktual, diharap, tol, False, spasi):
            return gagal("urutan_salah", _("The values are right, but the order isn't what the task asks for."))
        if any(isinstance(baris[j], str) and baris[j].strip() for baris in aktual
               for j, f in format_kolom.items() if f in ("tanggal", "jam", "tanggal_jam") and j < len(baris)):
            return gagal("tanggal_teks", _("Some dates or times in your result are text, not real dates. Excel can't calculate with text dates: build them with DATE or TIME, or turn text into dates with DATEVALUE."))
        return gagal("isi_beda", _("The number of rows and columns is right, but the values don't match yet. Check the values you compare."))

    kurang = _wajib_kurang(rumus, soal.get("wajib_fungsi", []))
    if "LAMBDA" in kurang and _fungsi_dipakai(rumus) & _nama_lambda(wb_f, ws_f):
        kurang.remove("LAMBDA")
    if "[]" in kurang:
        return gagal("fungsi_wajib", _("The result is right, but this task must use a table reference (e.g. TableName[Column]), not cell addresses."), False)
    if "#" in kurang:
        return gagal("fungsi_wajib", _("The result is right, but this task must refer to the spilled result with the # operator (e.g. %(sel)s#).") % {"sel": soal.get("sel_bantu", "A5")}, False)
    if kurang:
        return gagal("fungsi_wajib", _("The result is right, but this task must use %(fungsi)s.") % {"fungsi": ", ".join(kurang)}, False)

    return HasilSoal(lembar, True, "lulus", (_("Correct!") + " " + pesan.get("lulus", "")).strip())


def bersihkan_metadata(data: bytes) -> bytes:
    """Hapus data pribadi dari properti file: nama penyusun/pengubah (docProps/core.xml) dan folder simpan
    (x15ac:absPath di xl/workbook.xml, berisi nama pengguna Windows). Isi sel tidak diubah."""
    buf = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(data)) as zin, zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            isi = zin.read(item.filename)
            if item.filename == "docProps/core.xml":
                teks = isi.decode("utf-8")
                teks = re.sub(r"<cp:lastModifiedBy>.*?</cp:lastModifiedBy>", "<cp:lastModifiedBy>penguji</cp:lastModifiedBy>", teks)
                teks = re.sub(r"<dc:creator>.*?</dc:creator>", "<dc:creator>learn-excel</dc:creator>", teks)
                isi = teks.encode("utf-8")
            elif item.filename == "xl/workbook.xml":
                teks = isi.decode("utf-8")
                teks = re.sub(r"<mc:AlternateContent\b(?:(?!</mc:AlternateContent>).)*?x15ac:absPath.*?</mc:AlternateContent>",
                              "", teks, flags=re.S)
                isi = teks.encode("utf-8")
            zout.writestr(item, isi)
    return buf.getvalue()


def aplikasi_pembuat(data: bytes) -> str:
    """Aplikasi yang terakhir menyimpan file, dari docProps/app.xml (mis. "Microsoft Excel 16.0300").

    Hanya Application dan AppVersion yang dibaca; isian lain (Company, Manager) bisa berisi data pribadi.
    Dipakai analitik untuk melihat dari aplikasi apa unggahan datang (desktop, web, LibreOffice, ...).
    """
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            teks = z.read("docProps/app.xml").decode("utf-8", "replace")
    except Exception:
        return "tidak diketahui"
    bagian = [m.group(1).strip() for tag in ("Application", "AppVersion")
              if (m := re.search(rf"<(?:\w+:)?{tag}>([^<]*)</(?:\w+:)?{tag}>", teks))]
    hasil = " ".join(b for b in bagian if b)
    return hasil[:80] if hasil else "tidak diketahui"


def nilai(data: bytes, kunci: dict) -> dict:
    """Nilai satu file jawaban. Mengangkat FileDitolak bila file tidak bisa dinilai."""
    periksa_file(data)
    try:
        wb_f = load_workbook(io.BytesIO(data))
        wb_v = load_workbook(io.BytesIO(data), data_only=True)
    except Exception as e:  # file rusak / bukan workbook
        raise FileDitolak(_("The file can't be opened as an Excel workbook.")) from e
    hasil = [periksa_soal(wb_f, wb_v, s, data) for s in kunci["soal"]]
    lulus = sum(h.lulus for h in hasil)
    return {
        "id": kunci["id"],
        "skor": f"{lulus}/{len(hasil)}",
        "lulus_semua": lulus == len(hasil),
        "aplikasi": aplikasi_pembuat(data),
        "soal": [asdict(h) for h in hasil],
    }
