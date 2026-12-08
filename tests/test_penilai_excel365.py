"""Penilai diuji dengan file yang benar-benar disimpan oleh Excel 365 (bukan buatan openpyxl).

File di tests/data/excel365/ direkam oleh scripts/rekam_excel365.py (butuh Excel desktop di Windows).
Yang diuji: rumus dynamic array tersimpan sebagai rumus array dengan awalan _xlfn./_xlws., A5# sebagai
_xlfn.ANCHORARRAY(A5), Excel Table sebagai Penjualan[], serta #SPILL!/#CALC! yang tersimpan sebagai
#VALUE! ditambah rich value.
"""
import json
from pathlib import Path

import pytest

from grader import muat_kunci, nilai

AKAR = Path(__file__).resolve().parent.parent
DATA = AKAR / "tests" / "data" / "excel365"
HARAPAN = json.loads((DATA / "harapan.json").read_text(encoding="utf-8"))["file"]


def _nilai(nama: str) -> tuple[dict, dict]:
    h = HARAPAN[nama]
    kunci = muat_kunci(AKAR / "content" / h["pelajaran"] / "id" / "kunci.yaml")
    return h, nilai((DATA / f"{nama}.xlsx").read_bytes(), kunci)


@pytest.mark.parametrize("nama", sorted(n for n, h in HARAPAN.items() if h.get("semua_lulus")))
def test_jawaban_benar_dari_excel365_lulus(nama):
    _, hasil = _nilai(nama)
    gagal = [(s["lembar"], s["kode"], s["pesan"]) for s in hasil["soal"] if not s["lulus"]]
    assert hasil["lulus_semua"], gagal


@pytest.mark.parametrize("nama", sorted(n for n, h in HARAPAN.items() if not h.get("semua_lulus")))
def test_jawaban_salah_dari_excel365_ditolak_dengan_tepat(nama):
    h, hasil = _nilai(nama)
    soal = next(s for s in hasil["soal"] if s["lembar"] == h["lembar"])
    assert soal["kode"] == h["kode"], soal["pesan"]


def test_spill_terhalang_dan_calc_dikenali():
    _, hasil = _nilai("salah-filter-spill-terhalang")
    assert "#SPILL!" in hasil["soal"][0]["pesan"]
    _, hasil = _nilai("salah-filter-calc")
    assert "#CALC!" in hasil["soal"][0]["pesan"]


def test_tidak_ada_nama_pengguna_di_file_rekaman():
    import zipfile
    for f in DATA.glob("*.xlsx"):
        z = zipfile.ZipFile(f)
        core = z.read("docProps/core.xml").decode("utf-8")
        assert "<cp:lastModifiedBy>penguji</cp:lastModifiedBy>" in core, f.name
        assert "absPath" not in z.read("xl/workbook.xml").decode("utf-8"), f.name
        for n in z.namelist():
            assert b"\\Users\\" not in z.read(n), (f.name, n)


def test_aplikasi_pembuat_file():
    from grader.penilai import aplikasi_pembuat
    assert aplikasi_pembuat((DATA / "benar-01-table.xlsx").read_bytes()) == "Microsoft Excel 16.0300"
    _, hasil = _nilai("benar-01-table")
    assert hasil["aplikasi"] == "Microsoft Excel 16.0300"
    soal = (AKAR / "content" / "modul-fondasi-365" / "01-table" / "id" / "soal.xlsx").read_bytes()
    assert "Openpyxl" in aplikasi_pembuat(soal)
    assert aplikasi_pembuat(b"bukan zip") == "tidak diketahui"
