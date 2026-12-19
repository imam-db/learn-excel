"""Tes penilai dengan file jawaban tiruan.

File jawaban dibuat dari soal.xlsx asli, lalu XML sel jangkar ditulis ulang supaya
meniru cara Excel 365 menyimpan dynamic array: <f t="array" ref="A5:D9" cm="1">
dengan nama fungsi berawalan _xlfn._xlws. dan nilai tersimpan di seluruh area spill.

Catatan: ini tiruan. Spesifikasi MVP tetap mewajibkan tes dengan file yang benar-benar
disimpan oleh Excel desktop 365 dan Excel for the web (tests/fixtures/, menyusul).
"""
import io
import re
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

import pytest
from openpyxl import load_workbook
from openpyxl.workbook.defined_name import DefinedName

from grader import FileDitolak, muat_kunci, nilai

AKAR = Path(__file__).resolve().parent.parent
FOLDER = AKAR / "content" / "modul-dynamic-arrays" / "02-filter" / "id"
KUNCI = muat_kunci(FOLDER / "kunci.yaml")
URUTAN_LEMBAR = ["Petunjuk", "Data", "Soal1", "Soal2", "Soal3", "Soal4"]

F = "_xlfn._xlws.FILTER"
S = "_xlfn._xlws.SORT"
BENAR = {
    "Soal1": f'{F}(Data!A2:D11,Data!B2:B11="Jawa Barat")',
    "Soal2": f'{F}(Data!A2:D11,(Data!B2:B11="Jawa Barat")*(Data!C2:C11>5000000))',
    "Soal3": f'{S}({F}(Data!A2:D11,Data!B2:B11="Jawa Timur"),3,-1)',
    "Soal4": f'{F}(Data!A2:D11,Data!B2:B11="Sumatera Utara","Tidak ada data")',
}


def harap(lembar):
    return next(s["hasil_diharapkan"] for s in KUNCI["soal"] if s["lembar"] == lembar)


def buat_jawaban(jawaban: dict, array=True, folder: Path = FOLDER, nama: dict | None = None) -> bytes:
    """jawaban: {lembar: (rumus|None, nilai_2d|None)}; nilai '#CALC!' dsb. = error.
    folder: folder konten satu bahasa (bawaan: FILTER versi Indonesia).
    nama: nama terdefinisi workbook (Name Manager), {nama: isi}."""
    wb = load_workbook(folder / "soal.xlsx")
    for n, isi in (nama or {}).items():
        wb.defined_names[n] = DefinedName(n, attr_text=isi)
    urutan = wb.sheetnames  # sheetN.xml mengikuti urutan lembar
    for lembar, (_, vals) in jawaban.items():
        if vals:
            for i, row in enumerate(vals):
                for j, v in enumerate(row):
                    wb[lembar].cell(5 + i, 1 + j, v)
    buf = io.BytesIO()
    wb.save(buf)

    src = zipfile.ZipFile(io.BytesIO(buf.getvalue()))
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as dst:
        for item in src.infolist():
            data = src.read(item.filename)
            m = re.fullmatch(r"xl/worksheets/sheet(\d+)\.xml", item.filename)
            if m:
                lembar = urutan[int(m.group(1)) - 1]
                if lembar in jawaban and jawaban[lembar][0]:
                    data = _tulis_rumus(data.decode(), *jawaban[lembar], array=array).encode()
            dst.writestr(item, data)
    return out.getvalue()


def _tulis_rumus(xml, rumus, vals, array):
    v0 = vals[0][0] if vals else None
    ref = f"A5:{chr(64 + len(vals[0]))}{4 + len(vals)}" if vals else "A5"
    f_tag = f'<f t="array" ref="{ref}" cm="1">{escape(rumus)}</f>' if array else f"<f>{escape(rumus)}</f>"
    if v0 is None:
        isi, t = "", ""
    elif isinstance(v0, str) and v0.startswith("#"):
        isi, t = f"<v>{v0}</v>", ' t="e"'
    elif isinstance(v0, str):
        isi, t = f"<v>{escape(v0)}</v>", ' t="str"'
    else:
        isi, t = f"<v>{v0}</v>", ""

    def ganti(m):
        s = re.search(r' s="\d+"', m.group(1))
        return f'<c r="A5"{s.group(0) if s else ""}{t}>{f_tag}{isi}</c>'

    baru, n = re.subn(r'<c r="A5"([^>]*?)(?:/>|>.*?</c>)', ganti, xml, count=1, flags=re.S)
    assert n == 1, "sel A5 tidak ditemukan di XML"
    return baru


def semua_benar():
    return {k: (v, harap(k)) for k, v in BENAR.items()}


def hasil_soal(res, lembar):
    return next(s for s in res["soal"] if s["lembar"] == lembar)


# ---------- jawaban benar ----------

def test_semua_benar():
    res = nilai(buat_jawaban(semua_benar()), KUNCI)
    assert res["skor"] == "4/4" and res["lulus_semua"], res


def test_cara_lain_juga_benar():
    alt = semua_benar()
    # FILTER bertingkat dan SORTBY menghasilkan nilai yang sama
    alt["Soal2"] = (f'{F}({F}(Data!A2:D11,Data!B2:B11="Jawa Barat"),{F}(Data!C2:C11,Data!B2:B11="Jawa Barat")>5000000)', harap("Soal2"))
    alt["Soal3"] = (f'_xlfn.SORTBY({F}(Data!A2:D11,Data!B2:B11="Jawa Timur"),{F}(Data!C2:C11,Data!B2:B11="Jawa Timur"),-1)', harap("Soal3"))
    res = nilai(buat_jawaban(alt), KUNCI)
    assert res["skor"] == "4/4", res


def test_rumus_biasa_tanpa_atribut_ref_dipindai():
    res = nilai(buat_jawaban(semua_benar(), array=False), KUNCI)
    assert res["skor"] == "4/4", res


def test_urutan_bebas_bila_tidak_diwajibkan():
    j = semua_benar()
    j["Soal1"] = (BENAR["Soal1"], list(reversed(harap("Soal1"))))
    assert hasil_soal(nilai(buat_jawaban(j), KUNCI), "Soal1")["lulus"]


def test_teks_tidak_peka_huruf_besar():
    j = semua_benar()
    j["Soal4"] = (BENAR["Soal4"].replace("Tidak ada data", "tidak ada data"), [["tidak ada data "]])
    assert hasil_soal(nilai(buat_jawaban(j), KUNCI), "Soal4")["lulus"]


# ---------- jawaban salah ----------

def test_jumlah_baris_salah():
    j = semua_benar()
    j["Soal1"] = (f'{F}(Data!A2:D11,Data!B2:B11="Bali")', [["Kopi Robusta", "Bali", 6400000, "Feb"], ["Madu Hutan", "Bali", 2750000, "Mar"]])
    h = hasil_soal(nilai(buat_jawaban(j), KUNCI), "Soal1")
    assert h["kode"] == "ukuran_beda" and "has 2 rows; it should have 5" in h["pesan"]


def test_jumlah_kolom_salah():
    j = semua_benar()
    j["Soal1"] = (f'{F}(Data!A2:A11,Data!B2:B11="Jawa Barat")', [[r[0]] for r in harap("Soal1")])
    assert hasil_soal(nilai(buat_jawaban(j), KUNCI), "Soal1")["kode"] == "ukuran_beda"


def test_urutan_salah():
    j = semua_benar()
    j["Soal3"] = (f'{F}(Data!A2:D11,Data!B2:B11="Jawa Timur")', sorted(harap("Soal3"), key=lambda r: r[2]))
    assert hasil_soal(nilai(buat_jawaban(j), KUNCI), "Soal3")["kode"] == "urutan_salah"


def test_isi_salah():
    j = semua_benar()
    salah = [r[:] for r in harap("Soal2")]
    salah[0][2] = 1
    j["Soal2"] = (BENAR["Soal2"], salah)
    assert hasil_soal(nilai(buat_jawaban(j), KUNCI), "Soal2")["kode"] == "isi_beda"


def test_error_calc_dijelaskan():
    j = semua_benar()
    j["Soal4"] = (f'{F}(Data!A2:D11,Data!B2:B11="Sumatera Utara")', [["#CALC!"]])
    h = hasil_soal(nilai(buat_jawaban(j), KUNCI), "Soal4")
    assert h["kode"] == "error" and "if_empty" in h["pesan"]


def test_nilai_diketik_bukan_rumus():
    wb = load_workbook(FOLDER / "soal.xlsx")
    for i, row in enumerate(harap("Soal1")):
        for k, v in enumerate(row):
            wb["Soal1"].cell(5 + i, 1 + k, v)
    buf = io.BytesIO(); wb.save(buf)
    assert hasil_soal(nilai(buf.getvalue(), KUNCI), "Soal1")["kode"] == "bukan_rumus"


def test_hasil_benar_tanpa_fungsi_wajib():
    j = semua_benar()
    j["Soal4"] = ('"Tidak ada data"', [["Tidak ada data"]])
    assert hasil_soal(nilai(buat_jawaban(j), KUNCI), "Soal4")["kode"] == "fungsi_wajib"


def test_sel_kosong():
    res = nilai((FOLDER / "soal.xlsx").read_bytes(), KUNCI)
    assert res["skor"] == "0/4" and all(s["kode"] == "kosong" for s in res["soal"])


def test_belum_dihitung_excel():
    wb = load_workbook(FOLDER / "soal.xlsx")
    wb["Soal1"]["A5"] = '=FILTER(Data!A2:D11,Data!B2:B11="Jawa Barat")'
    buf = io.BytesIO(); wb.save(buf)
    assert hasil_soal(nilai(buf.getvalue(), KUNCI), "Soal1")["kode"] == "belum_dihitung"


def test_lembar_diganti_nama():
    wb = load_workbook(FOLDER / "soal.xlsx")
    wb["Soal2"].title = "Jawaban2"
    buf = io.BytesIO(); wb.save(buf)
    assert hasil_soal(nilai(buf.getvalue(), KUNCI), "Soal2")["kode"] == "lembar_hilang"


# ---------- keamanan file ----------

def test_tolak_bukan_zip():
    with pytest.raises(FileDitolak):
        nilai(b"bukan file excel", KUNCI)


def test_tolak_terlalu_besar():
    with pytest.raises(FileDitolak):
        nilai(b"0" * (6 * 1024 * 1024), KUNCI)


def test_tolak_makro():
    buf = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO((FOLDER / "soal.xlsx").read_bytes())) as src, zipfile.ZipFile(buf, "w") as dst:
        for it in src.infolist():
            dst.writestr(it, src.read(it.filename))
        dst.writestr("xl/vbaProject.bin", b"\0" * 10)
    with pytest.raises(FileDitolak, match="macros"):
        nilai(buf.getvalue(), KUNCI)


def test_tolak_zip_bomb():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", "x")
        z.writestr("besar.bin", b"\0" * (60 * 1024 * 1024))
    with pytest.raises(FileDitolak, match="too large"):
        nilai(buf.getvalue(), KUNCI)


# ---------- operator spill # (pelajaran Spill) ----------

@pytest.mark.parametrize("rumus, kurang", [
    ("COUNTIF(Data!B2:B11,_xlfn.ANCHORARRAY(A5))", []),   # cara Excel menyimpan A5#
    ("ROWS(A5#)", []),
    ("COUNTIF(Data!B2:B11,_xlfn.UNIQUE(Data!B2:B11))", ["#"]),
    ('COUNTIF(Data!B2:B11,"A5#")', ["#"]),                  # # di dalam teks tidak dihitung
])
def test_wajib_operator_spill(rumus, kurang):
    from grader.penilai import _wajib_kurang
    assert _wajib_kurang(rumus, ["#"]) == kurang


def test_kunci_spill_menilai_sel_lain_dan_sel_bantu_kuning():
    folder = AKAR / "content" / "modul-dynamic-arrays" / "01-spill" / "id"
    kunci = muat_kunci(folder / "kunci.yaml")
    sel = {s["lembar"]: (s["sel"], s.get("sel_bantu")) for s in kunci["soal"]}
    assert sel["Soal3"] == ("C5", "A5") and sel["Soal4"] == ("F5", "A5")
    wb = load_workbook(folder / "soal.xlsx")
    for lembar, (s, bantu) in sel.items():
        for alamat in filter(None, (s, bantu)):
            assert wb[lembar][alamat].fill.fgColor.rgb.endswith("FFFF00"), (lembar, alamat)
        assert wb[lembar][s].comment is not None


# ---------- rujukan berstruktur Excel Table (pelajaran Table) ----------

@pytest.mark.parametrize("rumus, kurang", [
    ("SUM(Penjualan[Qty])", []),
    ("Penjualan[[#This Row],[Qty]]*2", []),
    ("[@Qty]*[@Harga]", []),
    ("SUM(Data!D2:D11)", ["[]"]),
    ('COUNTIF(Data!B2:B11,"Penjualan[Kota]")', ["[]"]),
])
def test_wajib_rujukan_tabel(rumus, kurang):
    from grader.penilai import _wajib_kurang
    assert _wajib_kurang(rumus, ["[]"]) == kurang


def test_soal_table_berisi_excel_table_asli():
    wb = load_workbook(AKAR / "content" / "modul-fondasi-365" / "01-table" / "id" / "soal.xlsx")
    assert dict(wb["Data"].tables.items()) == {"Penjualan": "A1:E11"}


@pytest.mark.parametrize("rumus,wajib,kurang", [
    ('=_xlfn.IFS(C2:C11>=90,"A",TRUE,"B")', ["IFS"], []),
    ('=_xlfn.SWITCH(B2:B11,"JKT","Jakarta","Lainnya")', ["SWITCH"], []),
    ('=IF(C2:C11>=90,"A","B")', ["IFS"], ["IFS"]),  # IF bukan IFS
])
def test_wajib_ifs_switch(rumus, wajib, kurang):
    from grader.penilai import _wajib_kurang
    assert _wajib_kurang(rumus, wajib) == kurang


# ---------- LET & LAMBDA (docs/specs/pelajaran-let-lambda.md) ----------
FOLDER_LAMBDA = AKAR / "content" / "modul-rumus-lanjutan" / "01-let-lambda" / "en"
KUNCI_LAMBDA = muat_kunci(FOLDER_LAMBDA / "kunci.yaml")
UKURAN = "_xlfn.LAMBDA(_xlpm.qty,_xlfn.IFS(_xlpm.qty>=40,\"Bulk\",_xlpm.qty>=20,\"Large\",TRUE,\"Standard\"))"


def _soal_lambda(rumus, nama=None):
    harap_ = next(s["hasil_diharapkan"] for s in KUNCI_LAMBDA["soal"] if s["lembar"] == "Task3")
    res = nilai(buat_jawaban({"Task3": (rumus, harap_)}, folder=FOLDER_LAMBDA, nama=nama), KUNCI_LAMBDA)
    return hasil_soal(res, "Task3")


def test_lambda_langsung_lulus():
    assert _soal_lambda(f"{UKURAN}(Data!C2:C11)")["lulus"]


def test_lambda_lewat_name_manager_lulus():
    assert _soal_lambda("OrderSize(Data!C2:C11)", {"OrderSize": UKURAN})["lulus"]


def test_nama_bukan_lambda_tidak_dihitung_lambda():
    h = _soal_lambda("OrderSize(Data!C2:C11)", {"OrderSize": "Data!$C$2:$C$11"})
    assert not h["lulus"] and h["kode"] == "fungsi_wajib"


def test_let_lambda_map_dengan_awalan_excel():
    """Excel menyimpan LET/MAP/LAMBDA dengan awalan _xlfn. dan parameter _xlpm.; wajib_fungsi tetap terbaca."""
    soal = {s["lembar"]: s["hasil_diharapkan"] for s in KUNCI_LAMBDA["soal"]}
    jawab = {
        "Task1": ("_xlfn.LET(_xlpm.gross,Data!C2:C11*Data!D2:D11,IF(_xlpm.gross>=500,_xlpm.gross*90%,_xlpm.gross))", soal["Task1"]),
        "Task4": ("_xlfn.MAP(Data!C2:C11,Data!D2:D11,_xlfn.LAMBDA(_xlpm.q,_xlpm.p,IF(AND(_xlpm.q>=20,_xlpm.p>=20),\"Priority\",\"Normal\")))", soal["Task4"]),
    }
    res = nilai(buat_jawaban(jawab, folder=FOLDER_LAMBDA), KUNCI_LAMBDA)
    assert hasil_soal(res, "Task1")["lulus"] and hasil_soal(res, "Task4")["lulus"]


def test_sel_kosong_sama_dengan_teks_kosong_dan_awalan_eta():
    from grader.penilai import _area_sama, _fungsi_dipakai
    # sel kiri atas PIVOTBY bisa tersimpan sebagai sel kosong atau teks kosong
    assert _area_sama([[None, "Q1"]], [["", "Q1"]], 0.01, True)
    assert _area_sama([["", "Q1"]], [[None, "Q1"]], 0.01, True)
    assert not _area_sama([["x", "Q1"]], [[None, "Q1"]], 0.01, True)
    assert _fungsi_dipakai("_xlfn.GROUPBY(Data!A2:A13,Data!D2:D13,_xleta.SUM)") == {"GROUPBY"}


# ---------- Tanggal & jam (ADR 0015) ----------
from datetime import date, datetime, time  # noqa: E402

from openpyxl import Workbook  # noqa: E402

from grader.penilai import periksa_soal  # noqa: E402


def _buku_tanggal(nilai_sel: list):
    """Dua workbook seperti hasil load_workbook: satu berisi rumus, satu berisi nilai tersimpan (A5 ke bawah)."""
    wb_f, wb_v = Workbook(), Workbook()
    ws_f, ws_v = wb_f.active, wb_v.active
    ws_f.title = ws_v.title = "Soal1"
    ws_f["A5"] = "=EOMONTH(Data!B2:B3,0)"
    for i, v in enumerate(nilai_sel):
        ws_v.cell(row=5 + i, column=1, value=v)
        if i:
            ws_f.cell(row=5 + i, column=1, value=None)
    return wb_f, wb_v


SOAL_TANGGAL = {"lembar": "Soal1", "sel": "A5", "hasil_diharapkan": [[46053], [46081]], "urutan_penting": True,
                "toleransi": 0.01, "wajib_fungsi": ["EOMONTH"], "format": {"1": "tanggal"}, "pesan": {}}


@pytest.mark.parametrize("nilai_sel", [
    [datetime(2026, 1, 31), datetime(2026, 2, 28)],   # sel berformat tanggal
    [date(2026, 1, 31), date(2026, 2, 28)],
    [46053, 46081],                                   # sel berformat angka (General)
])
def test_tanggal_dinilai_sebagai_nomor_seri(nilai_sel):
    wb_f, wb_v = _buku_tanggal(nilai_sel)
    assert periksa_soal(wb_f, wb_v, SOAL_TANGGAL).lulus


def test_tanggal_salah_dan_tanggal_teks():
    wb_f, wb_v = _buku_tanggal([datetime(2026, 1, 30), datetime(2026, 2, 28)])
    assert periksa_soal(wb_f, wb_v, SOAL_TANGGAL).kode == "isi_beda"
    wb_f, wb_v = _buku_tanggal(["31/01/2026", "28/02/2026"])
    hasil = periksa_soal(wb_f, wb_v, SOAL_TANGGAL)
    assert hasil.kode == "tanggal_teks" and "DATE" in hasil.pesan


def test_jam_toleransi_satu_detik():
    soal = {**SOAL_TANGGAL, "hasil_diharapkan": [[8.5 / 24]], "format": {"1": "jam"}, "wajib_fungsi": []}
    wb_f, wb_v = _buku_tanggal([time(8, 30)])
    assert periksa_soal(wb_f, wb_v, soal).lulus
    wb_f, wb_v = _buku_tanggal([time(8, 40)])          # 10 menit < toleransi 0,01 hari, tetapi tetap salah
    assert periksa_soal(wb_f, wb_v, soal).kode == "isi_beda"


def test_kunci_iso_jadi_nomor_seri(tmp_path):
    k = tmp_path / "kunci.yaml"
    k.write_text('soal:\n  - lembar: Soal1\n    hasil_diharapkan:\n      - ["A1", "2026-01-31", "17:30"]\n'
                 '    format: {"2": "tanggal", "3": "jam"}\n', encoding="utf-8")
    baris = muat_kunci(k)["soal"][0]["hasil_diharapkan"][0]
    assert baris[0] == "A1" and baris[1] == 46053 and abs(baris[2] - 17.5 / 24) < 1e-12


# ---------- Pembulatan: selisih satu sen/rupiah harus terdeteksi ----------
@pytest.mark.parametrize("bahasa, benar, salah", [("en", 2526.99, 2526.98), ("id", 10882099, 10882100)])
def test_pembulatan_beda_satu_sen_terdeteksi(bahasa, benar, salah):
    kunci = muat_kunci(Path(__file__).resolve().parent.parent / "content" / "modul-angka-keuangan" / "01-pembulatan" / bahasa / "kunci.yaml")
    soal = kunci["soal"][3]
    assert soal["hasil_diharapkan"] == [[benar]]
    wb_f, wb_v = _buku_tanggal([benar])
    wb_f.active.title = wb_v.active.title = soal["lembar"]
    wb_f.active["A5"] = "=SUM(ROUND(Data!B2:B9*Data!C2:C9*(1-Data!D2:D9),2))"
    assert periksa_soal(wb_f, wb_v, soal).lulus
    wb_f, wb_v = _buku_tanggal([salah])                # ROUND(SUM(...)): membulatkan setelah menjumlah
    wb_f.active.title = wb_v.active.title = soal["lembar"]
    wb_f.active["A5"] = "=ROUND(SUM(Data!B2:B9*Data!C2:C9*(1-Data!D2:D9)),2)"
    assert periksa_soal(wb_f, wb_v, soal).kode == "isi_beda"


@pytest.mark.parametrize("bahasa, tarif", [("en", 10), ("id", 11)])
def test_persen_pajak_termasuk_harga(bahasa, tarif):
    """Soal 4 Persen & pertumbuhan: pajak di dalam harga, bukan harga × tarif."""
    akar = Path(__file__).resolve().parent.parent / "content" / "modul-angka-keuangan" / "02-persen" / bahasa
    soal = muat_kunci(akar / "kunci.yaml")["soal"][3]
    benar = [r[0] for r in soal["hasil_diharapkan"]]
    harga = [round(x * (100 + tarif) / tarif) for x in benar]    # bulan ini, dibalik dari kunci
    for nilai, lulus in ((benar, True), ([h * tarif / 100 for h in harga], False)):
        wb_f, wb_v = _buku_tanggal(nilai)
        wb_f.active.title = wb_v.active.title = soal["lembar"]
        wb_f.active["A5"] = "=ROUND(Data!C2:C9-Data!C2:C9/(1+10%),2)"
        assert periksa_soal(wb_f, wb_v, soal).lulus is lulus
