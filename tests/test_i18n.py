"""Tes bahasa tampilan (docs/specs/i18n.md, ADR 0011)."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml
from babel.messages.pofile import read_po
from fastapi.testclient import TestClient

from test_penilai import buat_jawaban, semua_benar
from test_web import _siapkan

AKAR = Path(__file__).resolve().parent.parent
PO_ID = AKAR / "locales" / "id" / "LC_MESSAGES" / "messages.po"


@pytest.fixture
def web(tmp_path, monkeypatch):
    _siapkan(tmp_path, monkeypatch, "sqlite", akun_email=False)
    from app.main import app
    with TestClient(app) as c:
        yield c


def lokasi(c, path, **kw):
    r = c.get(path, follow_redirects=False, **kw)
    return r.status_code, r.headers.get("location")


# ---------- pemilihan bahasa ----------

def test_akar_dialihkan_sesuai_bahasa(web):
    assert lokasi(web, "/") == (302, "/en/")  # bawaan sejak fase 4
    assert lokasi(web, "/", headers={"Accept-Language": "en-US,en;q=0.9"}) == (302, "/en/")
    assert lokasi(web, "/", headers={"Accept-Language": "fr-FR, id;q=0.5, en;q=0.8"}) == (302, "/en/")
    assert lokasi(web, "/", headers={"Accept-Language": "fr-FR"}) == (302, "/en/")
    assert lokasi(web, "/", headers={"Accept-Language": "id-ID,id;q=0.9,en;q=0.8"}) == (302, "/id/")
    web.cookies.set("bahasa", "en")
    assert lokasi(web, "/", headers={"Accept-Language": "id"}) == (302, "/en/")


def test_halaman_tanpa_awalan_dialihkan_ke_bahasa_pilihan(web):
    assert lokasi(web, "/learn", headers={"Accept-Language": "en"}) == (302, "/en/learn")
    assert lokasi(web, "/pro") == (302, "/en/pro")
    assert lokasi(web, "/pro", headers={"Accept-Language": "id"}) == (302, "/id/pro")


def test_kunjungan_berawalan_mengingat_bahasa(web):
    r = web.get("/en/learn")
    assert r.status_code == 200 and "bahasa=en" in r.headers.get("set-cookie", "")
    assert lokasi(web, "/") == (302, "/en/")
    r = web.get("/en/learn")
    assert "bahasa=" not in r.headers.get("set-cookie", "")  # cookie sudah sama: tidak dikirim ulang


def test_antarmuka_mengikuti_bahasa(web):
    en = web.get("/en/learn").text
    idn = web.get("/id/learn").text
    assert '<html lang="en">' in en and ">Learn</a>" in en and "All lines" in en
    assert '<html lang="id">' in idn and ">Belajar</a>" in idn and "Semua jalur" in idn
    assert 'href="/en/learn/dynamic-arrays/filter"' in en and 'href="/id/learn/dynamic-arrays/filter"' in idn
    # tautan ganti bahasa dan hreflang
    assert 'hreflang="id" lang="id" aria-label="Bahasa Indonesia"><span class="panjang">Bahasa Indonesia</span>' in en
    assert 'rel="alternate" hreflang="en" href="http://localhost:8000/en/learn"' in idn
    assert 'hreflang="x-default" href="http://localhost:8000/en/learn"' in idn


def test_konten_indonesia_di_halaman_inggris_diberi_tahu(konten_sementara, web):
    shutil.rmtree(konten_sementara / "modul-dynamic-arrays" / "02-filter" / "en")  # hanya ada versi Indonesia
    r = web.get("/en/learn/dynamic-arrays/filter")
    assert r.status_code == 200 and "only available in Indonesian" in r.text
    assert '<article class="lesson-body" lang="id">' in r.text  # pembaca layar memakai lafal Indonesia
    idn = web.get("/id/learn/dynamic-arrays/filter").text
    assert "only available in Indonesian" not in idn and '<article class="lesson-body">' in idn


# ---------- konten per bahasa (fase 2) ----------

@pytest.fixture
def konten_sementara(tmp_path, monkeypatch):
    """Salinan content/ yang boleh diubah tes; cache pemuat konten dikosongkan sebelum dan sesudahnya."""
    from app import konten
    salinan = tmp_path / "content"
    shutil.copytree(konten.KONTEN, salinan)

    def kosongkan():
        for f in (konten._dasar, konten._kurikulum, konten._isi_pelajaran, konten._referensi):
            f.cache_clear()
    monkeypatch.setattr(konten, "KONTEN", salinan)
    kosongkan()
    yield salinan
    kosongkan()


def test_teks_kurikulum_per_bahasa():
    from app.konten import _teks
    assert _teks("XLOOKUP", "id") == "XLOOKUP"
    assert _teks({"en": "Foundations", "id": "Fondasi"}, "id") == "Fondasi"
    assert _teks({"en": "Foundations", "id": "Fondasi"}, "en") == "Foundations"
    assert _teks({"id": "Fondasi"}, "en") == "Fondasi"  # belum ada versi Inggris: cadangan


def test_tiap_bahasa_memakai_kontennya_sendiri(konten_sementara, web):
    folder = konten_sementara / "modul-dynamic-arrays" / "02-filter"
    shutil.rmtree(folder / "en")
    shutil.copytree(folder / "id", folder / "en")
    meta = yaml.safe_load((folder / "en" / "kartu.yaml").read_text(encoding="utf-8"))
    meta["judul"] = "Penanda versi Inggris"
    (folder / "en" / "kartu.yaml").write_text(yaml.safe_dump(meta, allow_unicode=True, sort_keys=False), encoding="utf-8")
    en = web.get("/en/learn/dynamic-arrays/filter").text
    idn = web.get("/id/learn/dynamic-arrays/filter").text
    assert "Penanda versi Inggris" in en and "Penanda versi Inggris" not in idn
    assert 'class="note"' not in en.split("<h1>")[0] and "lesson-body\">" in en  # tanpa pemberitahuan, tanpa lang lain


def test_pelajaran_belum_diterjemahkan_memakai_versi_inggris(konten_sementara, web):
    folder = konten_sementara / "modul-dynamic-arrays" / "02-filter"
    shutil.rmtree(folder / "id")  # hanya ada versi Inggris (arah cadangan mulai fase 3)
    idn = web.get("/id/learn/dynamic-arrays/filter")
    assert idn.status_code == 200
    assert "belum diterjemahkan ke bahasa Indonesia" in idn.text and '<article class="lesson-body" lang="en">' in idn.text
    en = web.get("/en/learn/dynamic-arrays/filter").text
    assert "not been translated" not in en and "only available in Indonesian" not in en
    assert web.get("/id/learn/dynamic-arrays/filter/practice.xlsx").status_code == 200


def test_referensi_belum_diterjemahkan_memakai_versi_inggris(konten_sementara, web):
    shutil.rmtree(konten_sementara / "referensi" / "id")  # hanya ada versi Inggris
    assert "belum diterjemahkan ke bahasa Indonesia" in web.get("/id/reference").text
    assert "belum diterjemahkan ke bahasa Indonesia" in web.get("/id/reference/FILTER").text
    assert "not been translated" not in web.get("/en/reference").text


def test_catatan_pemisah_mengikuti_bahasa_referensi(konten_sementara, web):
    """Contoh en memakai koma, contoh id titik koma; catatan di halaman indeks harus sesuai isi yang tampil."""
    assert "use a comma (<code>,</code>)" in web.get("/en/reference").text
    assert "memakai titik koma (<code>;</code>)" in web.get("/id/reference").text
    shutil.rmtree(konten_sementara / "referensi" / "id")  # halaman id memakai isi en: catatannya koma
    assert "memakai koma (<code>,</code>)" in web.get("/id/reference").text


def test_referensi_sama_antarbahasa():
    """Versi Inggris dan Indonesia memuat fungsi yang sama, urutan dan kategori yang sepadan, dan tautan yang sama."""
    def muat(b):
        return yaml.safe_load((AKAR / "content" / "referensi" / b / "fungsi.yaml").read_text(encoding="utf-8"))["fungsi"]
    en, idn = muat("en"), muat("id")
    assert [f["nama"] for f in en] == [f["nama"] for f in idn]
    peta_kategori = {}
    for e, i in zip(en, idn):
        assert peta_kategori.setdefault(i["kategori"], e["kategori"]) == e["kategori"], e["nama"]
        assert e.get("terkait") == i.get("terkait") and e.get("pelajaran") == i.get("pelajaran"), e["nama"]
        assert len(e["argumen"]) == len(i["argumen"]) and len(e["contoh"]) == len(i["contoh"]), e["nama"]
        assert bool(e.get("catatan")) == bool(i.get("catatan")), e["nama"]
        assert ";" not in e["sintaks"] and all(";" not in c["rumus"] for c in e["contoh"]), e["nama"]
    assert len(set(peta_kategori.values())) == len(peta_kategori)


def test_tautan_pelajaran_referensi_menuju_pelajaran_yang_ada():
    """`pelajaran:` di referensi (<id modul>/<id pelajaran>) harus menuju pelajaran yang tersedia."""
    from app import konten
    fungsi = yaml.safe_load((AKAR / "content" / "referensi" / "en" / "fungsi.yaml").read_text(encoding="utf-8"))["fungsi"]
    tautan = {f["nama"]: f["pelajaran"] for f in fungsi if f.get("pelajaran")}
    assert {"FILTER", "XLOOKUP", "TEXTSPLIT", "LAMBDA"} <= set(tautan)
    for nama, t in tautan.items():
        p = konten.cari_pelajaran(*t.split("/"))
        assert p and p["tersedia"], f"{nama}: {t}"


def test_bahasa_tidak_dikenal_404(web):
    assert web.get("/fr/learn").status_code == 404


# ---------- URL lama ----------

@pytest.mark.parametrize("lama, baru", [
    ("/belajar", "/id/learn"),
    ("/belajar/dynamic-arrays/filter", "/id/learn/dynamic-arrays/filter"),
    ("/belajar/fondasi-365/xlookup", "/id/learn/foundations-365/xlookup"),
    ("/belajar/migrasi-365/vlookup-ke-xlookup", "/id/learn/migrating-to-365/vlookup-to-xlookup"),
    ("/belajar/fondasi-365/xlookup/soal.xlsx", "/id/learn/foundations-365/xlookup/practice.xlsx"),
    ("/referensi", "/id/reference"),
    ("/referensi/FILTER", "/id/reference/FILTER"),
    ("/progres", "/id/progress"),
    ("/masuk/verifikasi?token=abc", "/id/login/verify?token=abc"),
])
def test_url_lama_dialihkan_permanen(web, lama, baru):
    assert lokasi(web, lama) == (301, baru)


def test_post_url_lama_mempertahankan_metode(web):
    r = web.post("/belajar/dynamic-arrays/filter/nilai", follow_redirects=False)
    assert r.status_code == 308 and r.headers["location"] == "/id/learn/dynamic-arrays/filter/grade"


def test_slug_modul_lama_dialihkan_ke_url_kanonis(web):
    assert lokasi(web, "/en/learn/fondasi-365/xlookup") == (301, "/en/learn/foundations-365/xlookup")


def test_slug_pelajaran_lama_dialihkan_dan_progres_tetap(web):
    """Slug pelajaran berganti (ADR 0013): URL lama dialihkan sekali, kunci progres tetap ID lama."""
    assert lokasi(web, "/en/learn/migrating-to-365/vlookup-ke-xlookup") == (301, "/en/learn/migrating-to-365/vlookup-to-xlookup")
    assert lokasi(web, "/id/learn/migrasi-365/cse-ke-dynamic-array") == (301, "/id/learn/migrating-to-365/cse-to-dynamic-arrays")
    assert lokasi(web, "/belajar/migrasi-365/cse-ke-dynamic-array/soal.xlsx") == (301, "/id/learn/migrating-to-365/cse-to-dynamic-arrays/practice.xlsx")
    assert web.get("/en/learn/migrating-to-365/vlookup-ke-xlookup/practice.xlsx").status_code == 200
    from app import konten
    assert {p["id"] for p in konten.semua_pelajaran() if p["modul"] == "migrating-to-365"} == {
        "migrasi-365/vlookup-ke-xlookup", "migrasi-365/cse-ke-dynamic-array", "migrasi-365/sumifs-unique-pivot"}
    halaman = web.get("/en/learn/migrating-to-365/vlookup-to-xlookup").text
    assert 'data-pelajaran="migrasi-365/vlookup-ke-xlookup"' in halaman
    # progres kartu dikirim dengan ID tetap dan tetap dikenali
    web.get("/en/learn/migrating-to-365/vlookup-to-xlookup")
    r = web.post("/api/progres-kartu", json={"pelajaran": "migrasi-365/vlookup-ke-xlookup", "sampai": 3},
                 headers={"X-CSRF": web.cookies.get("csrf")})
    assert r.status_code == 200 and r.json()["ok"]


def test_sitemap_memuat_kedua_bahasa(web):
    x = web.get("/sitemap.xml").text
    assert "<loc>http://localhost:8000/en/learn/foundations-365/xlookup</loc>" in x
    assert "<loc>http://localhost:8000/id/learn/foundations-365/xlookup</loc>" in x
    assert 'hreflang="x-default" href="http://localhost:8000/en/reference/FILTER"' in x
    assert "/belajar" not in x


# ---------- penilaian dan progres ----------

def _unggah(c, path, isi):
    c.get(path)
    return c.post(f"{path}/grade", data={"csrf": c.cookies.get("csrf")},
                  files={"jawaban": ("j.xlsx", isi, "application/octet-stream")})


def test_pesan_penilai_mengikuti_bahasa(web):
    en = _unggah(web, "/en/learn/dynamic-arrays/filter", b"bukan excel").text
    idn = _unggah(web, "/id/learn/dynamic-arrays/filter", b"bukan excel").text
    assert "This isn&#39;t an .xlsx file" in en or "This isn't an .xlsx file" in en
    assert "Ini bukan file .xlsx" in idn


def test_progres_sama_di_semua_bahasa(web):
    r = _unggah(web, "/id/learn/dynamic-arrays/filter", buat_jawaban(semua_benar()))
    assert "4/4" in r.text
    assert "Proyek selesai" in web.get("/id/progress").text
    assert "Project done" in web.get("/en/progress").text


def test_lembar_inggris_dinilai_dan_progres_lintas_bahasa(web):
    """Versi Inggris memakai lembar Task1..Task4; progres tetap satu kunci per soal (ADR 0012)."""
    import io
    from openpyxl import load_workbook
    from grader import muat_kunci
    folder = AKAR / "content" / "modul-fondasi-365" / "01-table" / "en"
    unduhan = web.get("/en/learn/foundations-365/table/practice.xlsx").content
    assert load_workbook(io.BytesIO(unduhan)).sheetnames == ["Instructions", "Data", "Task1", "Task2", "Task3", "Task4"]
    hasil = {s["lembar"]: s["hasil_diharapkan"] for s in muat_kunci(folder / "kunci.yaml")["soal"]}
    rumus = {"Task1": "SUM(Sales[Qty])", "Task2": "Sales[Qty]*Sales[Price]",
             "Task3": '_xlfn._xlws.FILTER(Sales,Sales[City]="Chicago")', "Task4": "_xlfn._xlws.SORT(_xlfn.UNIQUE(Sales[City]))"}
    isi = buat_jawaban({k: (rumus[k], hasil[k]) for k in rumus}, folder=folder)
    r = _unggah(web, "/en/learn/foundations-365/table", isi)
    assert "4/4" in r.text and "Task1" in r.text
    # yang tersimpan kunci urutan soal (sama dengan nama lembar versi Indonesia), bukan Task1..Task4
    from app.db import db
    with db() as c:
        assert sorted(x[0] for x in c.execute("select lembar from soal_lulus")) == ["Soal1", "Soal2", "Soal3", "Soal4"]
    assert "Proyek selesai" in web.get("/id/progress").text


def test_nama_file_unduhan_mengikuti_bahasa(web):
    assert "filter-practice.xlsx" in web.get("/en/learn/dynamic-arrays/filter/practice.xlsx").headers["content-disposition"]
    assert "filter-latihan.xlsx" in web.get("/id/learn/dynamic-arrays/filter/practice.xlsx").headers["content-disposition"]


def test_kamus_js_hanya_untuk_terjemahan(web):
    def kamus(path):
        teks = web.get(path).text
        return json.loads(re.search(r'<script type="application/json" id="i18n">(.*?)</script>', teks, re.S).group(1))
    idn = kamus("/id/learn/dynamic-arrays/filter")
    en = kamus("/en/learn/dynamic-arrays/filter")
    assert idn["bahasa"] == "id" and idn["angka"] == "id-ID" and idn["pesan"]["Check"] == "Periksa"
    assert en["bahasa"] == "en" and en["pesan"] == {}


# ---------- katalog ----------

def test_katalog_indonesia_lengkap_dan_mutakhir(tmp_path):
    """Setiap string di kode punya terjemahan Indonesia. Gagal? Jalankan perintah di docs/terjemahan.md."""
    pot = tmp_path / "baru.pot"
    subprocess.run([sys.executable, "-m", "babel.messages.frontend", "extract", "-F", "babel.cfg", "-k", "tr", "-k", "trN",
                    "-o", str(pot), "--no-wrap", "."], cwd=AKAR, check=True, capture_output=True)
    with pot.open("rb") as f:
        kode = {m.id if isinstance(m.id, str) else m.id[0] for m in read_po(f) if m.id}
    with PO_ID.open("rb") as f:
        po = read_po(f, locale="id")
    terjemahan = {(m.id if isinstance(m.id, str) else m.id[0]): m for m in po if m.id}
    hilang = sorted(k for k in kode if k not in terjemahan or not terjemahan[k].string or terjemahan[k].fuzzy)
    assert not hilang, f"Belum diterjemahkan: {hilang[:5]}"


def test_placeholder_terjemahan_cocok():
    with PO_ID.open("rb") as f:
        po = read_po(f, locale="id")
    pola = re.compile(r"%\(\w+\)[sd]")
    for m in po:
        if not m.id:
            continue
        ids = m.id if isinstance(m.id, tuple) else (m.id,)
        isi = m.string if isinstance(m.string, tuple) else (m.string,)
        harap_ = set(pola.findall(ids[-1]))
        for s in isi:
            assert set(pola.findall(s)) == harap_, (m.id, s)
