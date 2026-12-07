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

MAKS_UKURAN = 5 * 1024 * 1024       # file unggahan
MAKS_UNZIP = 50 * 1024 * 1024       # total isi setelah diekstrak (cegah zip bomb)
MAKS_ENTRI_ZIP = 2000
MAKS_PINDAI = 200                   # batas pindai area bila tidak ada atribut ref

KODE_ERROR = {"#CALC!", "#SPILL!", "#NAME?", "#VALUE!", "#REF!", "#DIV/0!", "#N/A", "#NUM!", "#NULL!", "#FIELD!", "#BUSY!", "#BLOCKED!", "#CONNECT!", "#UNKNOWN!", "#GETTING_DATA"}
JELASKAN_ERROR = {
    "#CALC!": "Rumusmu menghasilkan #CALC!. Untuk FILTER, artinya tidak ada data yang cocok dan argumen ketiga (if_empty) kosong.",
    "#SPILL!": "Rumusmu menghasilkan #SPILL!: area tumpahan terhalang sel yang berisi sesuatu. Kosongkan area di kanan-bawah sel rumus.",
    "#NAME?": "Rumusmu menghasilkan #NAME?: ada nama fungsi yang salah eja, teks tanpa tanda kutip, atau Excel-mu belum mendukung fungsi ini (butuh Excel 365 / Excel for the web).",
    "#VALUE!": "Rumusmu menghasilkan #VALUE!: biasanya ukuran rentang tidak sama, mis. A2:D11 dengan B2:B10.",
    "#N/A": "Rumusmu menghasilkan #N/A: nilai yang dicari tidak ditemukan atau tidak ada syarat yang cocok. Untuk XLOOKUP, isi argumen keempat (if_not_found); untuk IFS, tambahkan pasangan terakhir TRUE;\"...\"; untuk SWITCH, beri hasil bawaan di argumen terakhir.",
    "#REF!": "Rumusmu menghasilkan #REF!: ada rujukan ke sel atau lembar yang tidak ada.",
}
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
        return yaml.safe_load(f)


def periksa_file(data: bytes) -> None:
    if len(data) > MAKS_UKURAN:
        raise FileDitolak(f"File terlalu besar (maks. {MAKS_UKURAN // (1024 * 1024)} MB).")
    if not zipfile.is_zipfile(io.BytesIO(data)):
        raise FileDitolak("Ini bukan file .xlsx. Simpan dari Excel sebagai Excel Workbook (.xlsx).")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        info = z.infolist()
        if len(info) > MAKS_ENTRI_ZIP or sum(i.file_size for i in info) > MAKS_UNZIP:
            raise FileDitolak("Isi file terlalu besar untuk dinilai.")
        names = {i.filename for i in info}
        if any(n.lower().endswith("vbaproject.bin") for n in names):
            raise FileDitolak("File berisi makro. Simpan sebagai .xlsx biasa (bukan .xlsm).")
        if "[Content_Types].xml" not in names:
            raise FileDitolak("File .xlsx rusak atau tidak lengkap.")
        ct = z.read("[Content_Types].xml").decode("utf-8", "replace")
        if "spreadsheetml.sheet.main+xml" not in ct:
            raise FileDitolak("Format file tidak didukung. Simpan sebagai Excel Workbook (.xlsx).")


def _teks_rumus(v) -> str | None:
    if isinstance(v, ArrayFormula):
        t = v.text or ""
    elif isinstance(v, str) and v.startswith("="):
        t = v
    else:
        return None
    return t[1:] if t.startswith("=") else t


def _bersihkan(rumus: str) -> str:
    """Buang awalan internal Excel (_xlfn., _xlws., _xlpm.) supaya mudah dibaca."""
    return re.sub(r"_xl(fn|ws|pm)\.", "", rumus)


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
    if isinstance(v, str):
        return ("s", (v if spasi_penting else v.strip()).casefold())
    if isinstance(v, bool):
        return ("b", v)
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
    petunjuk = f" Petunjuk: {pesan['petunjuk']}" if pesan.get("petunjuk") else ""
    gagal = lambda kode, teks, hint=True: HasilSoal(lembar, False, kode, teks + (petunjuk if hint else ""))

    if lembar not in wb_f.sheetnames:
        return gagal("lembar_hilang", f'Lembar "{lembar}" tidak ditemukan. Jangan ganti nama atau hapus lembar soal.', False)
    ws_f, ws_v = wb_f[lembar], wb_v[lembar]
    sel = soal["sel"]
    c_f, c_v = ws_f[sel], ws_v[sel]
    rumus = _teks_rumus(c_f.value)

    if rumus is None:
        if c_f.value is None:
            return gagal("kosong", f"Sel {sel} masih kosong. Tulis rumusmu di sel kuning {sel}.", False)
        return gagal("bukan_rumus", f"Sel {sel} berisi nilai yang diketik, bukan rumus. Tulis rumus yang diawali tanda =.")

    nilai = c_v.value
    if c_v.data_type == "e" or (isinstance(nilai, str) and nilai.strip() in KODE_ERROR):
        kode = str(nilai).strip()
        if kode == "#VALUE!" and data is not None:
            kode = _galat_kaya(data, lembar, sel) or kode
        return gagal("error", JELASKAN_ERROR.get(kode, f"Rumusmu menghasilkan {kode}."))
    if nilai is None:
        return gagal("belum_dihitung", "Rumus ditemukan tetapi hasilnya tidak tersimpan. Buka file di Excel 365 atau Excel for the web, pastikan hasilnya tampil, simpan, lalu unggah lagi.", False)

    aktual = _area(ws_v, c_f, c_f.value)
    diharap = soal["hasil_diharapkan"]
    tol = float(soal.get("toleransi", 0))
    ra, ca = len(aktual), len(aktual[0]) if aktual else 0
    rd, cd = len(diharap), len(diharap[0])

    if (ra, ca) != (rd, cd):
        if ca != cd:
            teks = f"Hasilmu {ca} kolom, seharusnya {cd} kolom. Cek argumen pertama (array)."
        else:
            teks = f"Hasilmu {ra} baris, seharusnya {rd} baris. Cek syaratnya lagi."
        return gagal("ukuran_beda", teks)

    galat_di_area = next((str(v).strip() for baris in aktual for v in baris
                          if isinstance(v, str) and v.strip() in KODE_ERROR), None)
    if galat_di_area:
        return gagal("error_sebagian", f"Sebagian sel hasilmu berisi {galat_di_area}. " + JELASKAN_ERROR.get(galat_di_area, "").replace(f"Rumusmu menghasilkan {galat_di_area}", "Penyebabnya").strip())

    urutan_penting = bool(soal.get("urutan_penting"))
    spasi = bool(soal.get("spasi_penting"))
    if not _area_sama(aktual, diharap, tol, urutan_penting, spasi):
        if spasi and _area_sama(aktual, diharap, tol, urutan_penting):
            return gagal("spasi_beda", "Isinya hampir benar, tetapi ada spasi berlebih di awal atau akhir teks (tidak terlihat, tetapi ikut dihitung). Rapikan dengan TRIM.")
        if urutan_penting and _area_sama(aktual, diharap, tol, False, spasi):
            return gagal("urutan_salah", "Isinya sudah benar, tetapi urutannya belum sesuai permintaan soal.")
        return gagal("isi_beda", "Jumlah baris dan kolomnya pas, tetapi isinya belum cocok. Cek nilai yang dibandingkan.")

    kurang = _wajib_kurang(rumus, soal.get("wajib_fungsi", []))
    if "[]" in kurang:
        return gagal("fungsi_wajib", "Hasilnya benar, tetapi soal ini harus memakai rujukan tabel (mis. NamaTabel[Kolom]), bukan alamat sel.", False)
    if "#" in kurang:
        return gagal("fungsi_wajib", f"Hasilnya benar, tetapi soal ini harus merujuk hasil spill dengan operator # (mis. {soal.get('sel_bantu', 'A5')}#).", False)
    if kurang:
        return gagal("fungsi_wajib", f"Hasilnya benar, tetapi soal ini harus memakai fungsi {', '.join(kurang)}.", False)

    return HasilSoal(lembar, True, "lulus", "Benar! " + pesan.get("lulus", ""))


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
        raise FileDitolak("File tidak bisa dibuka sebagai workbook Excel.") from e
    hasil = [periksa_soal(wb_f, wb_v, s, data) for s in kunci["soal"]]
    lulus = sum(h.lulus for h in hasil)
    return {
        "id": kunci["id"],
        "skor": f"{lulus}/{len(hasil)}",
        "lulus_semua": lulus == len(hasil),
        "aplikasi": aplikasi_pembuat(data),
        "soal": [asdict(h) for h in hasil],
    }
