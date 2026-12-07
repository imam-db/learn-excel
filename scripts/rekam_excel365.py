"""Rekam file jawaban yang disimpan oleh Excel 365 asli, untuk tes penilai.

Butuh Windows + Excel desktop (Microsoft 365) + pywin32. Jalankan dari akar repo:
    python scripts/rekam_excel365.py

Untuk setiap pelajaran, rumus acuan proyek (RUMUS_PROYEK di tests/test_kartu.py) diisi ke salinan
soal.xlsx lewat Excel, dihitung, dan disimpan oleh Excel. Ditambah beberapa jawaban SALAH
(KASUS_SALAH) untuk memastikan penilai menolaknya dengan pesan yang tepat. Hasil disimpan di
tests/data/excel365/ dan dinilai oleh tests/test_penilai_excel365.py.

Data pribadi dibersihkan sebelum disimpan: nama pengguna Office (docProps/core.xml, lastModifiedBy) dan
folder tempat file disimpan (xl/workbook.xml, x15ac:absPath, berisi nama pengguna Windows).
Rekam ulang bila soal atau kunci sebuah pelajaran berubah.

File dari Excel for the web (lihat scripts/siapkan_uji_excel_web.py) dimasukkan dengan:
    python scripts/rekam_excel365.py --dari-web uji-excel-web/hasil
"""
import io
import json
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

AKAR = Path(__file__).resolve().parent.parent
TUJUAN = AKAR / "tests" / "data" / "excel365"
sys.path.insert(0, str(AKAR / "tests"))
from test_kartu import RUMUS_PROYEK  # noqa: E402

sys.path.insert(0, str(AKAR))
from grader import muat_kunci  # noqa: E402

REF = re.compile(r"(?<![A-Za-z0-9_!\[.$])(\$?[A-Z]{1,3}\$?\d+(?::\$?[A-Z]{1,3}\$?\d+)?)(?![A-Za-z0-9_(\[#])")

# (nama file, pelajaran, lembar, {sel: isi}, cara isi, kode hasil yang diharapkan)
KASUS_SALAH = [
    ("salah-table-tanpa-rujukan-tabel", "modul-fondasi-365/01-table", "Soal1", {"A5": "=SUM(Data!D2:D11)"}, "f2", "fungsi_wajib"),
    ("salah-spill-tanpa-operator-pagar", "modul-dynamic-arrays/01-spill", "Soal3",
     {"A5": "=UNIQUE(Data!B2:B11)", "C5": "=COUNTIF(Data!B2:B11,UNIQUE(Data!B2:B11))"}, "f2", "fungsi_wajib"),
    ("salah-filter-spill-terhalang", "modul-dynamic-arrays/02-filter", "Soal1",
     {"A6": "penghalang", "A5": '=FILTER(Data!A2:D11,Data!B2:B11="Jawa Barat")'}, "f2", "error"),
    ("salah-filter-calc", "modul-dynamic-arrays/02-filter", "Soal1", {"A5": '=FILTER(Data!A2:D11,Data!B2:B11="Papua")'}, "f2", "error"),
    ("salah-ifs-tanpa-true", "modul-fondasi-365/03-ifs-switch", "Soal1",
     {"A5": '=IFS(Data!C2:C11>=90,"Sangat baik",Data!C2:C11>=80,"Baik",Data!C2:C11>=70,"Cukup")'}, "f2", "error_sebagian"),
    ("salah-ifs-pakai-if-bersarang", "modul-fondasi-365/03-ifs-switch", "Soal1",
     {"A5": '=IF(Data!C2:C11>=90,"Sangat baik",IF(Data!C2:C11>=80,"Baik",IF(Data!C2:C11>=70,"Cukup","Perlu pembinaan")))'}, "f2", "fungsi_wajib"),
    ("salah-textjoin-tanpa-trim", "modul-fondasi-365/04-textjoin", "Soal1", {"A5": '=Data!A2:A11&" "&Data!B2:B11'}, "f2", "spasi_beda"),
    ("salah-migrasi-masih-vlookup", "modul-migrasi-365/01-vlookup-ke-xlookup", "Soal1",
     {"A5": '=VLOOKUP("B-102",Data!A2:D11,4,FALSE)'}, "f2", "fungsi_wajib"),
    ("benar-cse-ctrl-shift-enter", "modul-migrasi-365/02-cse-ke-dynamic-array", "Soal1",
     {"A5": "=SUM(Data!C2:C11*Data!D2:D11)"}, "cse", "lulus"),
]


def ke_excel(rumus: str) -> str:
    """Rumus acuan (data di A1, pemisah ;) → rumus di lembar soal (data di lembar Data, pemisah ,)."""
    bagian = re.split(r'("(?:[^"]|"")*")', rumus)
    return "".join(b if i % 2 else REF.sub(r"Data!\1", b.replace(";", ",")) for i, b in enumerate(bagian))


def bersihkan_metadata(path: Path) -> None:
    """Hapus nama pengguna Office dari docProps/core.xml."""
    buf = io.BytesIO()
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            isi = zin.read(item.filename)
            if item.filename == "docProps/core.xml":
                teks = isi.decode("utf-8")
                teks = re.sub(r"<cp:lastModifiedBy>.*?</cp:lastModifiedBy>", "<cp:lastModifiedBy>penguji</cp:lastModifiedBy>", teks)
                teks = re.sub(r"<dc:creator>.*?</dc:creator>", "<dc:creator>learn-excel</dc:creator>", teks)
                isi = teks.encode("utf-8")
            elif item.filename == "xl/workbook.xml":  # folder tempat file disimpan (berisi nama pengguna Windows)
                teks = isi.decode("utf-8")
                teks = re.sub(r"<mc:AlternateContent\b(?:(?!</mc:AlternateContent>).)*?x15ac:absPath.*?</mc:AlternateContent>",
                              "", teks, flags=re.S)
                isi = teks.encode("utf-8")
            zout.writestr(item, isi)
    path.write_bytes(buf.getvalue())


def rencana_benar() -> list[tuple[str, str, dict]]:
    """(nama file, pelajaran, {lembar: {sel: rumus}}) berisi rumus acuan semua soal proyek."""
    out = []
    for rel, rumus_soal in RUMUS_PROYEK.items():
        kunci = muat_kunci(AKAR / "content" / rel / "kunci.yaml")
        isi = {}
        for s in kunci["soal"]:
            lembar, r = s["lembar"], rumus_soal[s["lembar"]]
            sel = {}
            if isinstance(r, tuple):  # (rumus dasar, rumus): dasar di sel_bantu, F2# → sel_bantu#
                dasar, r = r
                sel[s["sel_bantu"]] = ke_excel(dasar)
                r = re.sub(r"[A-Z]+2#", s["sel_bantu"] + "#", r)
            sel[s.get("sel", "A5")] = re.sub(r"Data!(\$?[A-Z]+\$?\d+)#", r"\1#", ke_excel(r))
            isi[lembar] = sel
        out.append(("benar-" + rel.split("/")[-1], rel, isi))
    return out


def dari_web(folder: Path) -> None:
    """Salin file hasil Excel for the web ke tests/data/excel-web/ (metadata dibersihkan) + harapan.json."""
    tujuan = AKAR / "tests" / "data" / "excel-web"
    rencana = json.loads((AKAR / "uji-excel-web" / "rencana.json").read_text(encoding="utf-8"))
    tujuan.mkdir(parents=True, exist_ok=True)
    harapan = {}
    for nama, r in rencana.items():
        f = folder / f"{nama}.xlsx"
        if not f.exists():
            print("tidak ada:", f.name)
            continue
        shutil.copy(f, tujuan / f.name)
        bersihkan_metadata(tujuan / f.name)
        harapan[nama] = {k: v for k, v in r.items() if k != "isi"}
        print("disalin:", f.name)
    info = {"excel": "Excel for the web", "file": harapan}
    (tujuan / "harapan.json").write_text(json.dumps(info, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def main() -> None:
    if len(sys.argv) == 3 and sys.argv[1] == "--dari-web":
        dari_web(Path(sys.argv[2]))
        return
    import win32com.client

    if TUJUAN.exists():
        shutil.rmtree(TUJUAN)
    TUJUAN.mkdir(parents=True)
    harapan = {}
    kerja = Path(tempfile.mkdtemp())
    excel = win32com.client.DispatchEx("Excel.Application")
    excel.Visible = False
    excel.DisplayAlerts = False
    try:
        tugas = []
        for nama, rel, isi in rencana_benar():
            tugas.append((nama, rel, isi, "f2"))
            harapan[nama] = {"pelajaran": rel, "semua_lulus": True}
        for nama, rel, lembar, sel, cara, kode in KASUS_SALAH:
            tugas.append((nama, rel, {lembar: sel}, cara))
            harapan[nama] = {"pelajaran": rel, "lembar": lembar, "kode": kode}

        for nama, rel, isi, cara in tugas:
            f = kerja / f"{nama}.xlsx"
            shutil.copy(AKAR / "content" / rel / "soal.xlsx", f)
            wb = excel.Workbooks.Open(str(f))
            for lembar, sel in isi.items():
                ws = wb.Worksheets(lembar)
                for alamat, v in sel.items():
                    if not str(v).startswith("="):
                        ws.Range(alamat).Value = v
                    elif cara == "cse":
                        ws.Range(alamat).FormulaArray = v
                    else:
                        ws.Range(alamat).Formula2 = v
            excel.CalculateFull()
            wb.Save()
            wb.Close(False)
            bersihkan_metadata(f)
            shutil.copy(f, TUJUAN / f.name)
            print("direkam:", f.name)
        info = {"excel": f"{excel.Version} build {excel.Build}", "file": harapan}
    finally:
        excel.Quit()
        shutil.rmtree(kerja, ignore_errors=True)
    (TUJUAN / "harapan.json").write_text(json.dumps(info, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
