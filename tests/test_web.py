"""Tes aplikasi web MVP (docs/specs/web-mvp.md)."""
import io
import re
import zipfile

import pytest
from fastapi.testclient import TestClient

from test_penilai import buat_jawaban, harap, semua_benar

PEL = "/belajar/dynamic-arrays/filter"


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_DB", str(tmp_path / "tes.db"))
    monkeypatch.delenv("APP_SECRET", raising=False)
    monkeypatch.delenv("SMTP_HOST", raising=False)
    monkeypatch.setenv("ADMIN_EMAILS", "admin@contoh.com")
    from app.main import app
    with TestClient(app) as c:
        yield c


def csrf(c, path="/"):
    c.get(path)
    return c.cookies.get("csrf")


def masuk(c, email="budi@contoh.com", next_="/progres"):
    r = c.post("/masuk", data={"email": email, "next": next_, "csrf": csrf(c, "/masuk")})
    assert r.status_code == 200
    tautan = re.search(r'id="tautanDev" href="([^"]+)"|href="([^"]+)" id="tautanDev"', r.text)
    url = (tautan.group(1) or tautan.group(2)).replace("&amp;", "&")
    return url.replace("http://localhost:8000", "")


def unggah(c, data: bytes):
    return c.post(f"{PEL}/nilai", data={"csrf": csrf(c, PEL)},
                  files={"jawaban": ("jawaban.xlsx", data, "application/octet-stream")})


# ---------- halaman publik ----------

@pytest.mark.parametrize("path", ["/", "/belajar", PEL, "/referensi", "/referensi/FILTER", "/pro", "/masuk"])
def test_halaman_publik(client, path):
    r = client.get(path)
    assert r.status_code == 200
    assert "Tidak berafiliasi dengan Microsoft" in r.text


def test_pelajaran_belum_tersedia_404(client):
    assert client.get("/belajar/dynamic-arrays/sort").status_code == 404
    assert client.get("/belajar/tidak-ada/apa").status_code == 404


def test_lembar_mini_dan_konten(client):
    r = client.get(PEL)
    assert 'class="lembar-mini"' in r.text and "/static/lembar-mini.js" in r.text
    assert client.get("/static/lembar-mini.js").status_code == 200


def test_unduh_soal_dan_kunci_tertutup(client):
    r = client.get(f"{PEL}/soal.xlsx")
    assert r.status_code == 200 and zipfile.is_zipfile(io.BytesIO(r.content))
    assert "filter-latihan.xlsx" in r.headers["content-disposition"]
    for p in (f"{PEL}/kunci.yaml", "/static/../content/modul-dynamic-arrays/02-filter/kunci.yaml", "/content/modul-dynamic-arrays/02-filter/kunci.yaml"):
        assert client.get(p).status_code == 404, p


def test_referensi_lengkap_dan_huruf_kecil_dialihkan(client):
    r = client.get("/referensi")
    for nama in ("XLOOKUP", "LET", "LAMBDA", "TEXTSPLIT", "GROUPBY", "REGEXTEST"):
        assert f"/referensi/{nama}" in r.text
    r = client.get("/referensi/xlookup", follow_redirects=False)
    assert r.status_code == 301 and r.headers["location"] == "/referensi/XLOOKUP"
    assert client.get("/referensi/TIDAKADA").status_code == 404


def test_semua_halaman_fungsi_tanpa_tautan_mati(client):
    from app import konten
    for f in konten.referensi():
        r = client.get(f"/referensi/{f['nama']}")
        assert r.status_code == 200, f["nama"]
        for t in re.findall(r'href="(/referensi/[A-Z]+)"', r.text):
            assert client.get(t).status_code == 200, (f["nama"], t)


def test_sitemap_dan_robots(client):
    r = client.get("/sitemap.xml")
    assert PEL in r.text and "/referensi/FILTER" in r.text and "/belajar/dynamic-arrays/sort" not in r.text
    assert "Disallow: /admin/" in client.get("/robots.txt").text


# ---------- penilaian ----------

def test_unggah_tanpa_csrf_ditolak(client):
    r = client.post(f"{PEL}/nilai", files={"jawaban": ("j.xlsx", b"x", "application/octet-stream")})
    assert r.status_code == 403


def test_unggah_anonim_dinilai_tidak_disimpan(client):
    r = unggah(client, buat_jawaban(semua_benar()))
    assert r.status_code == 200 and "4/4" in r.text and "tidak tersimpan" in r.text


def test_get_nilai_dialihkan(client):
    r = client.get(f"{PEL}/nilai", follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == f"{PEL}#latihan"


def test_unggah_file_rusak(client):
    r = unggah(client, b"bukan excel")
    assert r.status_code == 400 and "File tidak bisa dinilai" in r.text


def test_umpan_balik_salah_tampil(client):
    j = semua_benar()
    j["Soal3"] = (j["Soal3"][0], sorted(harap("Soal3"), key=lambda r: r[2]))
    r = unggah(client, buat_jawaban(j))
    assert "3/4" in r.text and "urutannya belum" in r.text


# ---------- akun & progres ----------

def test_alur_login_progres(client):
    assert client.get("/progres", follow_redirects=False).status_code == 303
    url = masuk(client)
    r = client.get(url, follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/progres" and client.cookies.get("sesi")
    assert "Belum mulai" in client.get("/progres").text

    j = semua_benar()
    j["Soal4"] = (j["Soal4"][0], [["#CALC!"]])
    unggah(client, buat_jawaban(j))
    assert "3/4 soal" in client.get("/progres").text
    unggah(client, buat_jawaban(semua_benar()))
    r = client.get("/progres")
    assert "Selesai" in r.text and "4/4" in r.text


def test_token_sekali_pakai(client):
    url = masuk(client)
    assert client.get(url, follow_redirects=False).status_code == 303
    client.cookies.clear()
    r = client.get(url)
    assert r.status_code == 400 and "sudah dipakai" in r.text


def test_token_palsu_ditolak(client):
    assert client.get("/masuk/verifikasi?token=palsu").status_code == 400


def test_next_eksternal_diabaikan(client):
    url = masuk(client, next_="//jahat.example/curi")
    r = client.get(url, follow_redirects=False)
    assert r.headers["location"] == "/progres"


def test_email_tidak_valid(client):
    r = client.post("/masuk", data={"email": "bukan-email", "csrf": csrf(client, "/masuk")})
    assert r.status_code == 400 and "belum benar" in r.text


def test_cookie_sesi_palsu_diabaikan(client):
    client.cookies.set("sesi", "1")
    assert client.get("/progres", follow_redirects=False).status_code == 303


# ---------- Pro, analitik, admin ----------

def test_daftar_tunggu(client):
    token = csrf(client, "/pro")
    r = client.post("/pro", data={"email": "Ani@Contoh.com", "csrf": token})
    assert "sudah masuk daftar tunggu" in r.text
    client.post("/pro", data={"email": "ani@contoh.com", "csrf": token})  # duplikat aman
    from app.db import db
    with db() as c:
        assert c.execute("select count(*) from daftar_tunggu").fetchone()[0] == 1


def test_admin_metrik(client):
    assert client.get("/admin/metrik").status_code == 404
    client.get(masuk(client, "budi@contoh.com"))
    assert client.get("/admin/metrik").status_code == 404
    client.cookies.clear()
    client.get(masuk(client, "admin@contoh.com"))
    unggah(client, buat_jawaban(semua_benar()))
    client.get("/pro")
    r = client.get("/admin/metrik")
    assert r.status_code == 200
    for nama in ("daftar", "latihan_dikirim", "latihan_lulus", "modul_selesai", "klik_pro"):
        assert f"<td>{nama}</td>" in r.text, nama
