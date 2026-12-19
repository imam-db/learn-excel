"""Tes aplikasi web MVP (docs/specs/web-mvp.md)."""
import io
import re
import zipfile

import pytest
from fastapi.testclient import TestClient

from test_penilai import buat_jawaban, harap, semua_benar

PEL = "/id/learn/dynamic-arrays/filter"


ADMIN_TOKEN = "t" * 30


def _siapkan(tmp_path, monkeypatch, penggerak: str, akun_email: bool):
    """Lingkungan tes. penggerak "d1" memakai tiruan Worker Gudang (tests/gudang_palsu.py)."""
    monkeypatch.setenv("APP_DB", str(tmp_path / "tes.db"))
    monkeypatch.delenv("APP_SECRET", raising=False)
    monkeypatch.delenv("SMTP_HOST", raising=False)
    monkeypatch.setenv("ADMIN_EMAILS", "admin@contoh.com")
    monkeypatch.setenv("ADMIN_TOKEN", ADMIN_TOKEN)
    if akun_email:
        monkeypatch.setenv("AKUN_EMAIL", "1")
    else:
        monkeypatch.delenv("AKUN_EMAIL", raising=False)
    gudang = None
    if penggerak == "d1":
        from gudang_palsu import GudangPalsu
        gudang = GudangPalsu(tmp_path / "tes.db")
        monkeypatch.setenv("DB_DRIVER", "d1")
        monkeypatch.setenv("D1_URL", gudang.url)
        monkeypatch.setenv("R2_URL", gudang.url)
    else:
        monkeypatch.delenv("DB_DRIVER", raising=False)
    return gudang


@pytest.fixture(params=["sqlite", "d1"])
def client(request, tmp_path, monkeypatch):
    """Login email aktif (AKUN_EMAIL=1), dijalankan dengan kedua penggerak database."""
    gudang = _siapkan(tmp_path, monkeypatch, request.param, akun_email=True)
    from app.main import app
    with TestClient(app) as c:
        yield c
    if gudang:
        gudang.tutup()


@pytest.fixture(params=["sqlite", "d1"])
def anon(request, tmp_path, monkeypatch):
    """Bawaan produksi sekarang: tanpa akun email, progres anonim (ADR 0010)."""
    gudang = _siapkan(tmp_path, monkeypatch, request.param, akun_email=False)
    from app.main import app
    with TestClient(app) as c:
        yield c
    if gudang:
        gudang.tutup()


def csrf(c, path="/"):
    c.get(path)
    return c.cookies.get("csrf")


def masuk(c, email="budi@contoh.com", next_="/id/progress"):
    r = c.post("/id/login", data={"email": email, "next": next_, "csrf": csrf(c, "/id/login")})
    assert r.status_code == 200
    tautan = re.search(r'id="tautanDev" href="([^"]+)"|href="([^"]+)" id="tautanDev"', r.text)
    url = (tautan.group(1) or tautan.group(2)).replace("&amp;", "&")
    return url.replace("http://localhost:8000", "")


def unggah(c, data: bytes):
    return c.post(f"{PEL}/grade", data={"csrf": csrf(c, PEL)},
                  files={"jawaban": ("jawaban.xlsx", data, "application/octet-stream")})


# ---------- halaman publik ----------

@pytest.mark.parametrize("path", ["/id/", "/id/learn", PEL, "/id/reference", "/id/reference/FILTER", "/id/pro", "/id/login"])
def test_halaman_publik(client, path):
    r = client.get(path)
    assert r.status_code == 200
    assert "Tidak berafiliasi dengan Microsoft" in r.text


def test_pelajaran_belum_tersedia_404(client, monkeypatch):
    # Semua pelajaran di kurikulum sudah ada; tandai satu sebagai belum tersedia untuk menguji jalurnya.
    import copy
    from app import konten
    data = copy.deepcopy(konten.kurikulum())
    data[-1]["pelajaran"][-1]["tersedia"] = False
    monkeypatch.setattr(konten, "kurikulum", lambda bahasa=None: data)
    konten._isi_pelajaran.cache_clear()
    try:
        assert client.get(f"/id/learn/{data[-1]['slug']}/{data[-1]['pelajaran'][-1]['slug']}").status_code == 404
    finally:
        konten._isi_pelajaran.cache_clear()
    assert client.get("/id/learn/tidak-ada/apa").status_code == 404


@pytest.mark.parametrize("path", [PEL, "/id/learn/dynamic-arrays/sort", "/id/learn/dynamic-arrays/unique", "/id/learn/dynamic-arrays/sequence", "/id/learn/dynamic-arrays/spill", "/id/learn/foundations-365/xlookup", "/id/learn/foundations-365/table", "/id/learn/foundations-365/ifs-switch", "/id/learn/foundations-365/textjoin", "/id/learn/migrating-to-365/vlookup-to-xlookup", "/id/learn/migrating-to-365/cse-to-dynamic-arrays", "/id/learn/migrating-to-365/sumifs-unique-pivot"])
def test_kartu_dirender_server(client, path):
    from app import konten
    r = client.get(path)
    assert r.status_code == 200
    from app import i18n
    bahasa, _, modul, slug = path.strip("/").split("/")
    token = i18n.atur_bahasa(bahasa)  # isi pelajaran dalam bahasa halaman
    try:
        p = konten.isi_pelajaran(modul, slug)
    finally:
        i18n._bahasa.reset(token)
    assert r.text.count('<section class="kartu k-') == p["jumlah_kartu"]
    for k in p["kartu"]:
        assert k["judul"].replace("&", "&amp;").replace('"', "&#34;") in r.text or k["judul"] in r.text, k["judul"]
    assert 'id="data-kartu"' in r.text and "k-langkah" in r.text
    for js in ("mesin-rumus.js", "lembar-mini.js", "kartu.js"):
        url = re.search(rf'src="(/static/{re.escape(js)}\?v=\d+)"', r.text)
        assert url, f"{js} harus dimuat dengan penanda versi"
        assert client.get(url.group(1)).status_code == 200


def test_unduh_soal_dan_kunci_tertutup(client):
    r = client.get(f"{PEL}/practice.xlsx")
    assert r.status_code == 200 and zipfile.is_zipfile(io.BytesIO(r.content))
    assert "filter-latihan.xlsx" in r.headers["content-disposition"]
    for p in (f"{PEL}/kunci.yaml", "/static/../content/modul-dynamic-arrays/02-filter/id/kunci.yaml", "/content/modul-dynamic-arrays/02-filter/id/kunci.yaml"):
        assert client.get(p).status_code == 404, p


def test_referensi_lengkap_dan_huruf_kecil_dialihkan(client):
    r = client.get("/id/reference")
    for nama in ("XLOOKUP", "LET", "LAMBDA", "TEXTSPLIT", "GROUPBY", "REGEXTEST"):
        assert f"/id/reference/{nama}" in r.text
    r = client.get("/id/reference/xlookup", follow_redirects=False)
    assert r.status_code == 301 and r.headers["location"] == "/id/reference/XLOOKUP"
    assert client.get("/id/reference/TIDAKADA").status_code == 404


def test_semua_halaman_fungsi_tanpa_tautan_mati(client):
    from app import konten
    for f in konten.referensi():
        r = client.get(f"/id/reference/{f['nama']}")
        assert r.status_code == 200, f["nama"]
        for t in re.findall(r'href="(/id/reference/[A-Z]+)"', r.text):
            assert client.get(t).status_code == 200, (f["nama"], t)


def test_sitemap_dan_robots(client):
    r = client.get("/sitemap.xml")
    assert PEL in r.text and "/id/learn/dynamic-arrays/sort" in r.text and "/id/reference/FILTER" in r.text
    assert "/id/learn/dynamic-arrays/unique" in r.text and "/id/learn/dynamic-arrays/sequence" in r.text
    assert "/id/learn/dynamic-arrays/spill" in r.text and "/id/learn/foundations-365/xlookup" in r.text
    assert "/id/learn/foundations-365/table" in r.text and "/id/learn/foundations-365/ifs-switch" in r.text and "/id/learn/foundations-365/textjoin" in r.text and "/id/learn/migrating-to-365/vlookup-to-xlookup" in r.text and "/id/learn/migrating-to-365/cse-to-dynamic-arrays" in r.text and "/id/learn/migrating-to-365/sumifs-unique-pivot" in r.text
    assert "Disallow: /admin/" in client.get("/robots.txt").text


# ---------- penilaian ----------

def test_unggah_tanpa_csrf_ditolak(client):
    r = client.post(f"{PEL}/grade", files={"jawaban": ("j.xlsx", b"x", "application/octet-stream")})
    assert r.status_code == 403


def test_unggah_tanpa_login_disimpan_sebagai_anonim(client):
    r = unggah(client, buat_jawaban(semua_benar()))
    assert r.status_code == 200 and "4/4" in r.text and "tidak tersimpan" not in r.text
    assert client.cookies.get("sesi")


def test_get_nilai_dialihkan(client):
    r = client.get(f"{PEL}/grade", follow_redirects=False)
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
    assert client.get("/id/progress", follow_redirects=False).status_code == 303
    url = masuk(client)
    r = client.get(url, follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/id/progress" and client.cookies.get("sesi")
    assert "Proyek belum" in client.get("/id/progress").text

    j = semua_benar()
    j["Soal4"] = (j["Soal4"][0], [["#CALC!"]])
    unggah(client, buat_jawaban(j))
    assert "3/4 soal" in client.get("/id/progress").text
    unggah(client, buat_jawaban(semua_benar()))
    r = client.get("/id/progress")
    assert "Proyek selesai" in r.text and "4/4" in r.text


def test_token_sekali_pakai(client):
    url = masuk(client)
    assert client.get(url, follow_redirects=False).status_code == 303
    client.cookies.clear()
    r = client.get(url)
    assert r.status_code == 400 and "sudah dipakai" in r.text


def test_token_palsu_ditolak(client):
    assert client.get("/id/login/verify?token=palsu").status_code == 400


def test_next_eksternal_diabaikan(client):
    url = masuk(client, next_="//jahat.example/curi")
    r = client.get(url, follow_redirects=False)
    assert r.headers["location"] == "/progress"


def test_email_tidak_valid(client):
    r = client.post("/id/login", data={"email": "bukan-email", "csrf": csrf(client, "/id/login")})
    assert r.status_code == 400 and "belum benar" in r.text


def test_cookie_sesi_palsu_diabaikan(client):
    client.cookies.set("sesi", "1")
    assert client.get("/id/progress", follow_redirects=False).status_code == 303


# ---------- Pro, analitik, admin ----------

def test_daftar_tunggu(client):
    token = csrf(client, "/id/pro")
    r = client.post("/id/pro", data={"email": "Ani@Contoh.com", "csrf": token})
    assert "sudah masuk daftar tunggu" in r.text
    client.post("/id/pro", data={"email": "ani@contoh.com", "csrf": token})  # duplikat aman
    from app.db import db
    with db() as c:
        assert c.execute("select count(*) from daftar_tunggu").fetchone()[0] == 1


def test_admin_metrik(client):
    assert client.get("/admin/metrik").status_code == 401
    client.get(masuk(client, "budi@contoh.com"))
    assert client.get("/admin/metrik").status_code == 401
    client.cookies.clear()
    client.get(masuk(client, "admin@contoh.com"))
    unggah(client, buat_jawaban(semua_benar()))
    client.get("/pro")
    r = client.get("/admin/metrik")
    assert r.status_code == 200
    for nama in ("daftar", "latihan_dikirim", "latihan_lulus", "klik_pro"):
        assert f"<td>{nama}</td>" in r.text, nama
    # modul Dynamic arrays punya beberapa pelajaran tersedia; baru FILTER yang selesai
    assert "<td>modul_selesai</td>" not in r.text
    # unggahan dikelompokkan per aplikasi pembuat file (openpyxl untuk file buatan tes)
    assert re.search(r"<td>Microsoft Excel Compatible / Openpyxl [^<]*</td><td>1</td><td>1</td><td>100%</td>", r.text)


# ---------- progres kartu ----------

def kirim_progres(c, sampai, pelajaran="dynamic-arrays/filter", csrf_header=True):
    token = csrf(c, PEL)
    headers = {"X-CSRF": token} if csrf_header else {}
    return c.post("/api/progres-kartu", json={"pelajaran": pelajaran, "sampai": sampai}, headers=headers)


def test_progres_kartu_butuh_csrf_dan_tanpa_login_jadi_anonim(client):
    assert kirim_progres(client, 3, csrf_header=False).status_code == 403
    r = kirim_progres(client, 3)
    assert r.status_code == 200 and client.cookies.get("sesi")


def test_progres_kartu_tersimpan_dan_tidak_mundur(client):
    from app import konten
    n = konten.isi_pelajaran("dynamic-arrays", "filter")["jumlah_kartu"]
    client.get(masuk(client))
    assert kirim_progres(client, 3).json() == {"ok": True, "sampai": 3}
    assert kirim_progres(client, 1).json()["sampai"] == 3
    assert f"3/{n} kartu" in client.get("/id/progress").text
    assert 'data-sampai="3"' in client.get(PEL).text
    assert kirim_progres(client, n + 1).status_code == 400
    assert kirim_progres(client, 2, pelajaran="tidak/ada").status_code == 400
    assert kirim_progres(client, n).json()["sampai"] == n
    from app.db import db
    with db() as c:
        assert c.execute("select count(*) from peristiwa where nama='kartu_selesai'").fetchone()[0] == 1


def test_modul_selesai_setelah_semua_proyek(client):
    client.get(masuk(client, "admin@contoh.com"))
    unggah(client, buat_jawaban(semua_benar()))
    from app.db import db
    from app import konten
    with db() as c:
        uid = c.execute("select id from pengguna where email='admin@contoh.com'").fetchone()[0]
        for slug in ("spill", "sort", "unique", "sequence", "vstack"):
            from app.main import kunci_soal
            for nomor, _ in enumerate(konten.isi_pelajaran("dynamic-arrays", slug)["kunci"]["soal"], start=1):
                c.execute("insert into soal_lulus values (?,?,?,0)", (uid, f"dynamic-arrays/{slug}", kunci_soal(nomor)))
    unggah(client, buat_jawaban(semua_benar()))
    with db() as c:
        assert c.execute("select count(*) from peristiwa where nama='modul_selesai'").fetchone()[0] == 1


# ---------------- kesiapan produksi (docs/specs/deploy.md) ----------------

PRODUKSI_LENGKAP = {
    "APP_ENV": "produksi",
    "APP_SECRET": "x" * 40,
    "APP_BASE_URL": "https://contoh.id",
    "SMTP_HOST": "smtp.contoh.id",
    "ADMIN_TOKEN": "a" * 30,
}


def test_healthz_dan_header_keamanan(client):
    r = client.get("/healthz")
    assert r.status_code == 200 and r.json() == {"ok": True}
    h = client.get("/").headers
    assert h["x-content-type-options"] == "nosniff"
    assert h["x-frame-options"] == "DENY"
    csp = h["content-security-policy"]
    assert "frame-ancestors 'none'" in csp
    # Cloudflare Web Analytics (disisipkan Cloudflare di produksi): skrip dan pengiriman datanya diizinkan, tidak lebih
    arahan = dict(a.strip().split(" ", 1) for a in csp.split(";"))
    assert arahan["script-src"] == "'self' 'unsafe-inline' https://static.cloudflareinsights.com"
    assert arahan["connect-src"] == "'self' https://cloudflareinsights.com"
    assert "strict-transport-security" not in h  # HSTS hanya bila bukan mode dev


def test_produksi_menolak_jalan_tanpa_konfigurasi(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_DB", str(tmp_path / "tes.db"))
    for k in PRODUKSI_LENGKAP:
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("APP_ENV", "produksi")
    from app.main import app
    with pytest.raises(RuntimeError, match="APP_SECRET"):
        with TestClient(app):
            pass


def test_produksi_lengkap_jalan_dengan_hsts_dan_cookie_secure(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_DB", str(tmp_path / "tes.db"))
    for k, v in PRODUKSI_LENGKAP.items():
        monkeypatch.setenv(k, v)
    from app.main import app
    with TestClient(app, base_url="https://testserver") as c:
        r = c.get("/")
        assert r.headers["strict-transport-security"].startswith("max-age=")
        assert "secure" in r.headers["set-cookie"].lower()


def test_masuk_dibatasi_per_email(client):
    token = csrf(client, "/id/login")
    kode = [client.post("/id/login", data={"email": "budi@contoh.com", "csrf": token}).status_code for _ in range(6)]
    assert kode[:5] == [200] * 5 and kode[5] == 429


def test_smtp_gagal_tidak_jadi_galat_500(client, monkeypatch):
    from app import auth

    def gagal(*_a, **_k):
        raise OSError("SMTP mati")

    monkeypatch.setattr(auth, "kirim_tautan", gagal)
    r = client.post("/id/login", data={"email": "budi@contoh.com", "csrf": csrf(client, "/id/login")})
    assert r.status_code == 503 and "gagal dikirim" in r.text


# ---------------- laporan nilai salah (docs/specs/laporan-nilai.md) ----------------

def _dengan_nama_pribadi(data: bytes) -> bytes:
    """Sisipkan nama penyusun pribadi ke docProps/core.xml, seperti file yang disimpan Excel."""
    import io as _io
    buf = _io.BytesIO()
    with zipfile.ZipFile(_io.BytesIO(data)) as zin, zipfile.ZipFile(buf, "w") as zout:
        for item in zin.infolist():
            isi = zin.read(item.filename)
            if item.filename == "docProps/core.xml":
                teks = isi.decode("utf-8")
                teks = re.sub(r"<cp:lastModifiedBy>.*?</cp:lastModifiedBy>|<cp:lastModifiedBy/>", "", teks)
                teks = teks.replace("</cp:coreProperties>", "<cp:lastModifiedBy>Budi Rahasia</cp:lastModifiedBy></cp:coreProperties>")
                isi = teks.encode("utf-8")
            zout.writestr(item, isi)
    return buf.getvalue()


def lapor(c, data: dict, berkas: bytes | None = None):
    files = {"jawaban": ("jawaban.xlsx", berkas, "application/octet-stream")} if berkas is not None else None
    return c.post(f"{PEL}/report", data={"csrf": csrf(c, PEL), **data}, files=files)


def baris_laporan():
    import sqlite3
    import os
    with sqlite3.connect(os.environ["APP_DB"]) as k:
        k.row_factory = sqlite3.Row
        return k.execute("select * from laporan order by id").fetchall()


def isi_lampiran(row):
    from app import lampiran
    return lampiran.ambil(row["file_kunci"]) if row["file_kunci"] else None


def test_tautan_laporan_muncul_di_bawah_hasil(client):
    assert "Laporkan" not in client.get(PEL).text
    r = unggah(client, buat_jawaban(semua_benar()))
    assert "Nilainya terasa salah? Laporkan" in r.text
    assert 'name="ringkasan" value="Soal1:lulus' in r.text
    r = unggah(client, b"bukan xlsx")
    assert "Nilainya terasa salah? Laporkan" in r.text and 'value="ditolak"' in r.text


def test_laporan_dengan_file_disimpan_bersih_dan_dinilai_ulang(client):
    berkas = _dengan_nama_pribadi(buat_jawaban(semua_benar()))
    assert b"Budi Rahasia" in zipfile.ZipFile(io.BytesIO(berkas)).read("docProps/core.xml")
    r = lapor(client, {"komentar": "Soal1 harusnya benar", "ringkasan": "Soal1:isi_beda", "email": "Budi@Contoh.com"}, berkas)
    assert r.status_code == 200 and "laporanmu sudah kami terima" in r.text
    (row,) = baris_laporan()
    assert row["komentar"] == "Soal1 harusnya benar" and row["ringkasan"] == "Soal1:isi_beda"
    assert row["email"] == "budi@contoh.com" and row["pelajaran"] == "dynamic-arrays/filter"
    import json
    hasil = json.loads(row["hasil"])
    lulus, total = hasil["skor"].split("/")
    assert lulus == total and all(s["kode"] == "lulus" for s in hasil["soal"])
    z = zipfile.ZipFile(io.BytesIO(isi_lampiran(row)))
    assert b"Budi Rahasia" not in z.read("docProps/core.xml")
    assert "Openpyxl" in row["aplikasi"]


def test_laporan_kosong_dan_file_bukan_xlsx_ditolak(client):
    r = lapor(client, {"komentar": "  "})
    assert r.status_code == 400 and "Tulis apa yang salah" in r.text
    r = lapor(client, {"komentar": "coba"}, b"bukan xlsx")
    assert r.status_code == 400 and "File tidak bisa dilampirkan" in r.text
    r = lapor(client, {"komentar": "coba", "email": "bukan-email"})
    assert r.status_code == 400 and "email belum benar" in r.text
    assert baris_laporan() == []


def test_laporan_tanpa_file_dan_batas_laju(client):
    kode = [lapor(client, {"komentar": f"laporan {i}"}).status_code for i in range(6)]
    assert kode == [200] * 5 + [429]
    rows = baris_laporan()
    assert len(rows) == 5 and all(r["file_kunci"] is None and r["hasil"] is None for r in rows)


def test_file_laporan_lama_dihapus_setelah_90_hari(client):
    import os
    import sqlite3
    lapor(client, {"komentar": "lama"}, buat_jawaban(semua_benar()))
    with sqlite3.connect(os.environ["APP_DB"]) as k:
        k.execute("update laporan set waktu = waktu - 91 * 24 * 3600")
    lapor(client, {"komentar": "baru"}, buat_jawaban(semua_benar()))
    lama, baru = baris_laporan()
    assert lama["file_kunci"] is None and lama["komentar"] == "lama"
    assert isi_lampiran(baru) is not None
    from app import lampiran
    assert lampiran.ambil("laporan/1.xlsx") is None  # filenya benar-benar dihapus, bukan hanya kolomnya


def test_admin_laporan_hanya_untuk_admin(client):
    lapor(client, {"komentar": "cek <b>tebal</b>"}, buat_jawaban(semua_benar()))
    assert client.get("/admin/laporan").status_code == 401
    assert client.get("/admin/laporan/1/jawaban.xlsx").status_code == 401
    client.get(masuk(client, "budi@contoh.com"))
    assert client.get("/admin/laporan").status_code == 401
    assert client.get("/admin/laporan/1/jawaban.xlsx").status_code == 401
    client.cookies.clear()
    client.get(masuk(client, "admin@contoh.com"))
    r = client.get("/admin/laporan")
    assert r.status_code == 200 and "cek &lt;b&gt;tebal&lt;/b&gt;" in r.text
    assert 'href="/admin/laporan/1/jawaban.xlsx"' in r.text
    f = client.get("/admin/laporan/1/jawaban.xlsx")
    assert f.status_code == 200 and "attachment" in f.headers["content-disposition"]
    assert zipfile.is_zipfile(io.BytesIO(f.content))
    assert client.get("/admin/laporan/99/jawaban.xlsx").status_code == 404


# ---------------- progres anonim tanpa akun email (docs/specs/progres-anonim.md) ----------------

def jumlah(sql):
    from app.db import db
    with db() as c:
        return c.execute(sql).fetchone()[0]


def test_tanpa_akun_email_tidak_ada_halaman_masuk(anon):
    for path in ("/id/login", "/id/login/verify?token=x"):
        assert anon.get(path).status_code == 404
    assert anon.post("/id/login", data={"email": "a@b.co", "csrf": csrf(anon)}).status_code == 404
    assert anon.post("/id/logout", data={"csrf": csrf(anon)}).status_code == 404
    r = anon.get("/")
    assert 'href="/id/login' not in r.text and 'href="/id/progress"' in r.text
    assert "Progres tersimpan di browser ini" in anon.get(PEL).text


def test_progres_anonim_tersimpan_di_browser(anon):
    assert jumlah("select count(*) from pengguna") == 0
    r = anon.get("/id/progress")
    assert r.status_code == 200 and "Progres tersimpan di browser ini" in r.text
    assert jumlah("select count(*) from pengguna") == 0  # melihat saja tidak membuat pengguna

    j = semua_benar()
    j["Soal4"] = (j["Soal4"][0], [["#CALC!"]])
    unggah(anon, buat_jawaban(j))
    assert anon.cookies.get("sesi")
    assert jumlah("select count(*) from pengguna where email is null") == 1
    assert "3/4 soal" in anon.get("/id/progress").text

    unggah(anon, buat_jawaban(semua_benar()))
    assert kirim_progres(anon, 2).json() == {"ok": True, "sampai": 2}
    assert jumlah("select count(*) from pengguna") == 1  # pengguna yang sama
    assert "4/4" in anon.get("/id/progress").text
    assert jumlah("select count(*) from peristiwa where nama='pengguna_anonim'") == 1


def test_unggah_ditolak_tidak_membuat_pengguna(anon):
    unggah(anon, b"bukan xlsx")
    assert jumlah("select count(*) from pengguna") == 0 and not anon.cookies.get("sesi")


def test_pengguna_anonim_dibatasi_per_ip(anon):
    for i in range(20):
        anon.cookies.clear()
        assert kirim_progres(anon, 1).status_code == 200, i
    anon.cookies.clear()
    assert kirim_progres(anon, 1).status_code == 429
    anon.cookies.clear()
    r = unggah(anon, buat_jawaban(semua_benar()))  # hasil tetap tampil, hanya tidak disimpan
    assert r.status_code == 200 and "4/4" in r.text and "tidak tersimpan" in r.text
    assert jumlah("select count(*) from pengguna") == 20


def test_login_dari_sesi_anonim_menempelkan_email(client):
    unggah(client, buat_jawaban(semua_benar()))
    (uid,) = [jumlah("select id from pengguna where email is null")]
    client.get(masuk(client, "ani@contoh.com"))
    assert jumlah("select count(*) from pengguna") == 1
    assert jumlah("select id from pengguna where email='ani@contoh.com'") == uid
    assert "Masuk sebagai ani@contoh.com" in client.get("/id/progress").text and "4/4" in client.get("/id/progress").text


def test_admin_dengan_token(anon):
    import base64
    lapor(anon, {"komentar": "cek"}, buat_jawaban(semua_benar()))
    r = anon.get("/admin/laporan")
    assert r.status_code == 401 and r.headers["www-authenticate"].startswith("Basic")

    def kepala(sandi):
        return {"Authorization": "Basic " + base64.b64encode(f"admin:{sandi}".encode()).decode()}

    assert anon.get("/admin/laporan", headers=kepala("salah")).status_code == 401
    assert anon.get("/admin/laporan", headers={"Authorization": "Basic !!!"}).status_code == 401
    assert anon.get("/admin/laporan", headers=kepala(ADMIN_TOKEN)).status_code == 200
    assert anon.get("/admin/metrik", headers=kepala(ADMIN_TOKEN)).status_code == 200
    f = anon.get("/admin/laporan/1/jawaban.xlsx", headers=kepala(ADMIN_TOKEN))
    assert f.status_code == 200 and zipfile.is_zipfile(io.BytesIO(f.content))


def test_admin_tanpa_token_404(anon, monkeypatch):
    monkeypatch.delenv("ADMIN_TOKEN")
    assert anon.get("/admin/laporan").status_code == 404


def test_produksi_tanpa_akun_email_tidak_butuh_smtp(monkeypatch):
    from app import auth
    for k in ("SMTP_HOST", "SMTP_FROM", "AKUN_EMAIL"):
        monkeypatch.delenv(k, raising=False)
    for k, v in PRODUKSI_LENGKAP.items():
        monkeypatch.setenv(k, v)
    monkeypatch.delenv("SMTP_HOST")
    assert auth.masalah_konfigurasi() == []
    monkeypatch.setenv("AKUN_EMAIL", "1")
    assert any("SMTP_HOST" in m for m in auth.masalah_konfigurasi())
    monkeypatch.delenv("AKUN_EMAIL")
    monkeypatch.setenv("ADMIN_TOKEN", "pendek")
    assert any("ADMIN_TOKEN" in m for m in auth.masalah_konfigurasi())


def test_db_lama_dibangun_ulang_tanpa_kehilangan_data(tmp_path, monkeypatch):
    import sqlite3
    f = tmp_path / "lama.db"
    k = sqlite3.connect(f)
    k.executescript("""
        create table pengguna(id integer primary key, email text unique not null, dibuat integer not null);
        create table laporan(id integer primary key, pengguna_id integer, email text, pelajaran text not null,
          komentar text not null, ringkasan text, hasil text, aplikasi text, file blob, waktu integer not null);
        insert into pengguna values (7, 'lama@contoh.com', 1);
        insert into laporan(pelajaran, komentar, waktu) values ('x', 'y', 1);
    """)
    k.close()
    monkeypatch.setenv("APP_DB", str(f))
    monkeypatch.delenv("DB_DRIVER", raising=False)
    from app import db as dbmod
    dbmod.init()
    dbmod.init()  # aman dijalankan berulang
    with dbmod.db() as c:
        assert c.execute("select email from pengguna where id=7").fetchone()[0] == "lama@contoh.com"
        c.execute("insert into pengguna(email, dibuat) values (null, 2)")
        assert "file_kunci" in {r["name"] for r in c.execute("pragma table_info(laporan)")}
        assert c.execute("select count(*) from _migrasi").fetchone()[0] == len(dbmod.berkas_migrasi())


def test_token_masuk_atomik_di_d1(tmp_path, monkeypatch):
    """Dua permintaan verifikasi dengan token yang sama: hanya satu yang berhasil (tanpa transaksi)."""
    gudang = _siapkan(tmp_path, monkeypatch, "d1", akun_email=True)
    from app.main import app
    try:
        with TestClient(app) as c:
            url = masuk(c)
            c.cookies.clear()
            assert c.get(url, follow_redirects=False).status_code == 303
            c.cookies.clear()
            assert c.get(url).status_code == 400
        assert any("on conflict(jti) do nothing" in q for q in gudang.kueri)
    finally:
        gudang.tutup()


def test_head_dijawab_seperti_get_tanpa_badan(anon):
    """Pemantau uptime dan pemeriksa tautan memakai HEAD; dulu semua halaman menjawab 405."""
    for path in ("/en/", "/id/learn", "/en/learn/dynamic-arrays/filter", "/en/reference", "/en/reference/FILTER",
                 "/en/learn/dynamic-arrays/filter/practice.xlsx", "/healthz", "/robots.txt", "/sitemap.xml",
                 "/static/gaya.css"):
        get, head = anon.get(path), anon.head(path)
        assert get.status_code == head.status_code == 200, path
        assert head.content == b"", path
        assert head.headers["content-type"] == get.headers["content-type"], path
        assert head.headers.get("content-security-policy") == get.headers.get("content-security-policy"), path
    r = anon.head("/en/learn/no-such-module/x")
    assert r.status_code == 404 and r.content == b""
    r = anon.head("/", follow_redirects=False)  # pengalihan bahasa tetap jalan
    assert r.status_code == 302 and r.headers["location"] == "/en/"


def test_head_tidak_mencatat_klik_pro_dan_tidak_memakai_token_masuk(client):
    from app.db import db
    client.head("/en/pro")
    with db() as c:
        assert c.execute("select count(*) from peristiwa where nama='klik_pro'").fetchone()[0] == 0
    client.get("/en/pro")
    with db() as c:
        assert c.execute("select count(*) from peristiwa where nama='klik_pro'").fetchone()[0] == 1
    # token tautan masuk sekali pakai: HEAD (mis. pemindai tautan email) tidak boleh menghabiskannya
    tautan = masuk(client)
    assert client.head(tautan, follow_redirects=False).status_code == 405
    assert client.get(tautan, follow_redirects=False).status_code in (302, 303)


# ---------------- umpan balik & laporan uji pengguna (docs/specs/uji-pengguna.md, ADR 0014) ----------------

def kirim_umpan(c, data: dict, dengan_csrf=True):
    token = csrf(c, PEL)
    return c.post(f"{PEL}/feedback", data={**({"csrf": token} if dengan_csrf else {}), **data})


def umpan_tersimpan():
    import json
    from app.db import db
    with db() as c:
        return [(r["pengguna_id"], json.loads(r["data"]))
                for r in c.execute("select pengguna_id, data from peristiwa where nama = 'umpan_balik' order by id").fetchall()]


def test_formulir_umpan_balik_tampil(anon):
    r = anon.get(PEL)
    assert 'id="umpan-balik"' in r.text and f'action="{PEL}/feedback#umpan-balik"' in r.text
    assert r.text.count('name="nilai"') == 5
    assert 'href="#umpan-balik"' in r.text  # tautan dari kartu "selesai"


def test_umpan_balik_tersimpan_sebagai_peristiwa(anon):
    r = kirim_umpan(anon, {"nilai": "4", "komentar": "  Kartu 3 membingungkan " + "x" * 600})
    assert r.status_code == 200 and "fb ok show" in r.text
    assert f'action="{PEL}/feedback' not in r.text  # formulir diganti ucapan terima kasih
    assert anon.cookies.get("sesi")  # pengirim baru jadi pengguna anonim, sama seperti progres
    [(uid, data)] = umpan_tersimpan()
    assert uid is not None and data["pelajaran"] == "dynamic-arrays/filter" and data["nilai"] == 4
    assert data["komentar"].startswith("Kartu 3 membingungkan") and len(data["komentar"]) == 500
    kirim_umpan(anon, {"nilai": "5"})
    assert "komentar" not in umpan_tersimpan()[1][1]


def test_umpan_balik_tidak_valid_ditolak(anon):
    assert kirim_umpan(anon, {"nilai": "3"}, dengan_csrf=False).status_code == 403
    for nilai in ("", "0", "6", "lima"):
        r = kirim_umpan(anon, {"nilai": nilai, "komentar": "tetap ada"})
        assert r.status_code == 400 and 'role="alert"' in r.text and ">tetap ada</textarea>" in r.text, nilai
    assert umpan_tersimpan() == []
    r = anon.get(f"{PEL}/feedback", follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"].endswith(f"{PEL}#umpan-balik")


def test_admin_metrik_per_pelajaran(client):
    import json
    from app import konten
    from app.db import catat, db
    n = konten.isi_pelajaran("dynamic-arrays", "filter")["jumlah_kartu"]
    pid = "dynamic-arrays/filter"
    with db() as c:
        uid = [c.execute("insert into pengguna(email, dibuat) values (null, 0)").lastrowid for _ in range(4)]
        for u, sampai in zip(uid, (3, 3, 5, n)):
            c.execute("insert into kartu_progres values (?,?,?,0)", (u, pid, sampai))
        for u, lulus in ((uid[0], [True, False, True, True]), (uid[1], [False, False, True, True]),
                         (uid[2], [True, True, True, True])):
            detail = json.dumps({"skor": "x", "soal": [{"lembar": f"Soal{i}", "lulus": x} for i, x in enumerate(lulus, 1)]})
            c.execute("insert into percobaan(pengguna_id, pelajaran, skor, lulus_semua, detail, waktu) values (?,?,?,?,?,0)",
                      (u, pid, "x", int(all(lulus)), detail))
        catat(c, "umpan_balik", uid[0], pelajaran=pid, nilai=2)
        catat(c, "umpan_balik", uid[0], pelajaran=pid, nilai=4)  # kiriman terakhir yang dipakai
        catat(c, "umpan_balik", uid[1], pelajaran=pid, nilai=5, komentar="Contoh <b>FILTER</b> jelas")
    client.get(masuk(client, "admin@contoh.com"))
    r = client.get("/admin/metrik")
    assert r.status_code == 200
    baris = re.search(r"<td>FILTER<br>.*?</tr>", r.text, re.S).group(0)
    sel = [re.sub(r"<[^>]+>", "", x).strip() for x in re.findall(r"<td>(.*?)</td>", baris, re.S)]
    assert sel[1:] == ["4", "1", "setelah kartu 3 (2 orang)setelah kartu 5 (1 orang)", "3", "1",
                       "Soal 2 · 67% gagal dari 3", "4.5 (2)"]
    assert "Contoh &lt;b&gt;FILTER&lt;/b&gt; jelas" in r.text  # komentar di-escape


# ---------- pindah perangkat (docs/specs/pindah-perangkat.md, ADR 0016) ----------

def buat_kode(c):
    r = c.post("/id/progress/transfer", data={"csrf": csrf(c, "/id/progress")})
    assert r.status_code == 200
    m = re.search(r'class="kode-pindah[^"]*"[^>]*>([A-Z0-9]{4})-([A-Z0-9]{4})<', r.text)
    assert m, "kode tidak tampil"
    assert "/id/continue?code=" + m.group(1) + m.group(2) in r.text
    return m.group(1) + m.group(2)


def pakai_kode(c, kode):
    return c.post("/id/continue", data={"code": kode, "csrf": csrf(c, "/id/continue")}, follow_redirects=False)


def test_pindah_perangkat_menggabungkan_progres(anon):
    from app.main import HURUF_KODE
    unggah(anon, buat_jawaban(semua_benar()))  # perangkat asal: proyek lulus
    kode = buat_kode(anon)
    assert len(kode) == 8 and set(kode) <= set(HURUF_KODE)

    anon.cookies.clear()  # perangkat tujuan, dengan progresnya sendiri
    kirim_progres(anon, 5)
    j = semua_benar()
    j["Soal4"] = (j["Soal4"][0], [["#CALC!"]])
    unggah(anon, buat_jawaban(j))
    assert jumlah("select count(*) from pengguna") == 2

    assert anon.get(f"/id/continue?code={kode}").status_code == 200  # GET tidak memakai kode
    r = pakai_kode(anon, kode.lower()[:4] + "-" + kode.lower()[4:])  # masukan dinormalkan
    assert r.status_code == 303 and r.headers["location"] == "/id/progress?joined=1"
    halaman = anon.get(r.headers["location"]).text
    assert "4/4" in halaman and "5/" in halaman and "melanjutkan progresmu" in halaman
    with __import__("app.db", fromlist=["db"]).db() as c:
        ids = [r[0] for r in c.execute("select id from pengguna order by id")]
        asal_id, tujuan_id = ids
        assert c.execute("select count(*) from kartu_progres where pengguna_id=?", (tujuan_id,)).fetchone()[0] == 0
        assert c.execute("select count(*) from soal_lulus where pengguna_id=?", (tujuan_id,)).fetchone()[0] == 0
        assert c.execute("select count(*) from percobaan where pengguna_id=?", (asal_id,)).fetchone()[0] == 2
        assert c.execute("select sampai from kartu_progres where pengguna_id=?", (asal_id,)).fetchone()[0] == 5
        assert c.execute("select count(*) from peristiwa where nama='pindah_perangkat'").fetchone()[0] == 1

    r = pakai_kode(anon, kode)  # sekali pakai
    assert r.status_code == 400 and "sudah dipakai" in r.text


def test_pindah_perangkat_kode_salah_kedaluwarsa_dan_batas(anon, monkeypatch):
    import time as waktu
    kirim_progres(anon, 2)
    kode = buat_kode(anon)
    anon.cookies.clear()
    r = pakai_kode(anon, "ZZZZ9999")
    assert r.status_code == 400 and "tidak ada atau sudah kedaluwarsa" in r.text
    nyata = waktu.time
    monkeypatch.setattr(waktu, "time", lambda: nyata() + 31 * 60)
    assert pakai_kode(anon, kode).status_code == 400
    monkeypatch.setattr(waktu, "time", nyata)
    for _i in range(8):
        pakai_kode(anon, "SALAH222")
    assert pakai_kode(anon, kode).status_code == 429  # 11 percobaan dalam 15 menit


def test_pindah_perangkat_butuh_sesi_dan_csrf(anon):
    assert "Buat kode" not in anon.get("/id/progress").text  # belum ada progres
    r = anon.post("/id/progress/transfer", data={"csrf": csrf(anon, "/id/progress")}, follow_redirects=False)
    assert r.status_code == 303
    kirim_progres(anon, 1)
    assert "Buat kode" in anon.get("/id/progress").text
    assert anon.post("/id/progress/transfer", data={"csrf": "salah"}).status_code == 403
    assert anon.post("/id/continue", data={"code": "ABCD2345", "csrf": "salah"}).status_code == 403
    assert 'href="/id/progress#pindah"' in anon.get(PEL).text
    r = anon.get("/en/progress/transfer", follow_redirects=False)  # tautan ganti bahasa dari halaman hasil
    assert r.status_code == 303 and r.headers["location"] == "/en/progress#pindah"


def test_pindah_perangkat_ditolak_di_browser_beremail(client):
    kirim_progres(client, 2)
    kode = buat_kode(client)
    client.cookies.clear()
    client.get(masuk(client))
    r = pakai_kode(client, kode)
    assert r.status_code == 400 and "masuk dengan email" in r.text.lower()
    assert "Buat kode" not in client.get("/id/progress").text  # pengguna beremail tidak membuat kode
