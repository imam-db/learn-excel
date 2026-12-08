"""Tes bahasa tampilan (docs/specs/i18n.md, ADR 0011)."""
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest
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
    assert lokasi(web, "/") == (302, "/id/")  # bawaan fase 1
    assert lokasi(web, "/", headers={"Accept-Language": "en-US,en;q=0.9"}) == (302, "/en/")
    assert lokasi(web, "/", headers={"Accept-Language": "fr-FR, id;q=0.5, en;q=0.8"}) == (302, "/en/")
    assert lokasi(web, "/", headers={"Accept-Language": "fr-FR"}) == (302, "/id/")
    web.cookies.set("bahasa", "en")
    assert lokasi(web, "/", headers={"Accept-Language": "id"}) == (302, "/en/")


def test_halaman_tanpa_awalan_dialihkan_ke_bahasa_pilihan(web):
    assert lokasi(web, "/learn", headers={"Accept-Language": "en"}) == (302, "/en/learn")
    assert lokasi(web, "/pro") == (302, "/id/pro")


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
    assert 'hreflang="x-default" href="http://localhost:8000/id/learn"' in idn


def test_konten_indonesia_di_halaman_inggris_diberi_tahu(web):
    r = web.get("/en/learn/dynamic-arrays/filter")
    assert r.status_code == 200 and "only available in Indonesian" in r.text
    assert "only available in Indonesian" not in web.get("/id/learn/dynamic-arrays/filter").text


def test_bahasa_tidak_dikenal_404(web):
    assert web.get("/fr/learn").status_code == 404


# ---------- URL lama ----------

@pytest.mark.parametrize("lama, baru", [
    ("/belajar", "/id/learn"),
    ("/belajar/dynamic-arrays/filter", "/id/learn/dynamic-arrays/filter"),
    ("/belajar/fondasi-365/xlookup", "/id/learn/foundations-365/xlookup"),
    ("/belajar/migrasi-365/vlookup-ke-xlookup", "/id/learn/migrating-to-365/vlookup-ke-xlookup"),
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


def test_sitemap_memuat_kedua_bahasa(web):
    x = web.get("/sitemap.xml").text
    assert "<loc>http://localhost:8000/en/learn/foundations-365/xlookup</loc>" in x
    assert "<loc>http://localhost:8000/id/learn/foundations-365/xlookup</loc>" in x
    assert 'hreflang="x-default" href="http://localhost:8000/id/reference/FILTER"' in x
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
    r = _unggah(web, "/en/learn/dynamic-arrays/filter", buat_jawaban(semua_benar()))
    assert "4/4" in r.text and "All tasks correct" in r.text
    assert "Proyek selesai" in web.get("/id/progress").text
    assert "Project done" in web.get("/en/progress").text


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
