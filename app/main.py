"""Aplikasi web MVP Belajar Excel 365 (lihat docs/specs/web-mvp.md).

Jalankan (dev):  uvicorn app.main:app --reload
"""
from __future__ import annotations

import base64
import json
import logging
import os
import secrets
import time
from contextlib import asynccontextmanager
from pathlib import Path
from xml.sax.saxutils import escape

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, PlainTextResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.exceptions import HTTPException as StarletteHTTPException

import grader.penilai
from grader import FileDitolak, nilai
from grader.penilai import MAKS_UKURAN, aplikasi_pembuat, bersihkan_metadata, periksa_file

from . import auth, i18n, konten, lampiran
from .i18n import _, tautan
from .batas import Pembatas
from .db import catat, db, init

log = logging.getLogger("belajar-excel")

DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=DIR / "templates")


def aset(nama: str) -> str:
    """URL file statis dengan penanda versi (waktu ubah file), supaya browser tidak memakai versi lama."""
    try:
        v = int((DIR / "static" / nama).stat().st_mtime)
    except OSError:
        v = 0
    return f"/static/{nama}?v={v}"


templates.env.globals["aset"] = aset
# Teks tampilan lewat gettext (docs/specs/i18n.md). newstyle: _("... %(n)s", n=1) dan variabel di-escape.
templates.env.add_extension("jinja2.ext.i18n")
templates.env.install_gettext_callables(i18n.gettext, i18n.ngettext, newstyle=True)
templates.env.globals.update(tautan=tautan, bahasa=i18n.bahasa, BAHASA=i18n.BAHASA, BAHASA_BAWAAN=i18n.BAHASA_BAWAAN, NAMA_BAHASA=i18n.NAMA_BAHASA,
                             LOCALE_HTML=i18n.LOCALE_HTML, LOCALE_ANGKA=i18n.LOCALE_ANGKA, kamus_js=i18n.kamus_js,
                             base_url=auth.base_url, bahasa_referensi=konten.bahasa_referensi)
grader.penilai.terjemah = i18n.gettext  # pesan penilai mengikuti bahasa permintaan


@asynccontextmanager
async def lifespan(app_):
    if auth.produksi():
        masalah = auth.masalah_konfigurasi()
        if masalah:
            raise RuntimeError("Konfigurasi produksi belum lengkap: " + "; ".join(masalah))
    init()
    app_.state.pembatas = Pembatas()
    yield


class MiddlewareHead:
    """ASGI: jawab HEAD seperti GET tanpa badan (RFC 9110), untuk pemantau uptime dan pemeriksa tautan.
    FastAPI hanya mendaftarkan GET, jadi tanpa ini HEAD mendapat 405.

    Rute yang mengubah keadaan saat dibuka tidak ikut: /login/verify memakai token sekali pakai, yang tidak
    boleh habis oleh pemindai tautan email yang mengirim HEAD. Handler bisa mengenali HEAD lewat
    request.state.head, mis. supaya tidak mencatat analitik."""

    TANPA_HEAD = frozenset({"/login/verify"})

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] != "HEAD" or scope["path"] in self.TANPA_HEAD:
            return await self.app(scope, receive, send)
        scope = {**scope, "method": "GET", "state": {**scope.get("state", {}), "head": True}}

        async def tanpa_badan(pesan):
            if pesan["type"] == "http.response.body":
                pesan = {**pesan, "body": b""}  # header (termasuk Content-Length) tetap seperti GET
            await send(pesan)

        await self.app(scope, receive, tanpa_badan)


def permintaan_head(request: Request) -> bool:
    return getattr(request.state, "head", False)


app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
app.mount("/static", StaticFiles(directory=DIR / "static"), name="static")
# Paling dalam: melihat path tanpa awalan bahasa (sudah dilepas MiddlewareBahasa).
app.add_middleware(MiddlewareHead)
# Ditambahkan sebelum header_keamanan, jadi berada di dalamnya: pengalihan bahasa tetap mendapat header keamanan.
app.add_middleware(i18n.MiddlewareBahasa, slug_modul=konten.slug_modul, slug_pelajaran=konten.slug_pelajaran)

# Skrip sebaris masih dipakai di beberapa template, jadi 'unsafe-inline' untuk script. Selain situs sendiri, hanya
# Cloudflare Web Analytics yang diizinkan: skripnya disisipkan Cloudflare di produksi dan mengirim data ke
# cloudflareinsights.com (docs/specs/deploy.md).
ANALITIK_SKRIP = "https://static.cloudflareinsights.com"
ANALITIK_KIRIM = "https://cloudflareinsights.com"
CSP = (f"default-src 'self'; script-src 'self' 'unsafe-inline' {ANALITIK_SKRIP}; style-src 'self' 'unsafe-inline'; "
       f"img-src 'self' data:; font-src 'self'; connect-src 'self' {ANALITIK_KIRIM}; object-src 'none'; base-uri 'self'; "
       "form-action 'self'; frame-ancestors 'none'")


@app.middleware("http")
async def header_keamanan(request: Request, call_next):
    resp = await call_next(request)
    h = resp.headers
    h.setdefault("X-Content-Type-Options", "nosniff")
    h.setdefault("X-Frame-Options", "DENY")
    h.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    h.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=()")
    h.setdefault("Content-Security-Policy", CSP)
    if not auth.mode_dev():
        h.setdefault("Strict-Transport-Security", "max-age=31536000")
    return resp


# ---------------- helper ----------------

def pengguna_saat_ini(request: Request):
    uid = auth.baca_sesi(request.cookies.get("sesi"))
    if uid is None:
        return None
    with db() as c:
        return c.execute("select id, email from pengguna where id=?", (uid,)).fetchone()


def render(request: Request, nama: str, status: int = 200, **ctx) -> HTMLResponse:
    token = request.cookies.get("csrf") or secrets.token_urlsafe(24)
    ctx.setdefault("pengguna", pengguna_saat_ini(request))
    resp = templates.TemplateResponse(
        request, nama, {"csrf": token, "dev": auth.mode_dev(), "akun_email": auth.akun_email_aktif(),
                        "kurikulum": konten.kurikulum(), **ctx}, status_code=status
    )
    if request.cookies.get("csrf") != token:
        resp.set_cookie("csrf", token, httponly=True, samesite="lax", secure=not auth.mode_dev())
    return resp


def ip_klien(request: Request) -> str:
    # Di Cloudflare Containers hanya Worker yang bisa menghubungi kontainer, jadi CF-Connecting-IP bisa dipercaya.
    # Di balik reverse proxy biasa, uvicorn --proxy-headers sudah mengisi client.host dari X-Forwarded-For.
    if os.environ.get("PERCAYA_CF_IP") == "1" and request.headers.get("cf-connecting-ip"):
        return request.headers["cf-connecting-ip"]
    return request.client.host if request.client else "?"


def pasang_sesi(resp: Response, uid: int) -> None:
    resp.set_cookie("sesi", auth.buat_sesi(uid), max_age=auth.UMUR_SESI, httponly=True, samesite="lax",
                    secure=not auth.mode_dev())


def pastikan_pengguna(request: Request):
    """Pengguna saat ini, atau pengguna anonim baru (ADR 0010). Mengembalikan (pengguna, uid_baru).

    uid_baru diisi bila pengguna baru dibuat: pemanggil wajib memasang cookie sesi di responsnya.
    Pembuatan dibatasi 20 per IP per jam; bila lewat batas, (None, None) dan progres tidak disimpan."""
    u = pengguna_saat_ini(request)
    if u:
        return u, None
    if not request.app.state.pembatas.boleh(f"anon:{ip_klien(request)}", 20, 3600):
        return None, None
    with db() as c:
        uid = c.execute("insert into pengguna(email, dibuat) values (null, ?)", (int(time.time()),)).lastrowid
        catat(c, "pengguna_anonim", uid)
    return {"id": uid, "email": None}, uid


def batasi(request: Request, kunci: str, batas: int, jendela: float) -> None:
    if not request.app.state.pembatas.boleh(kunci, batas, jendela):
        raise HTTPException(429, _("Too many requests. Wait a few minutes and try again."))


def periksa_csrf(request: Request, token: str) -> None:
    cookie = request.cookies.get("csrf")
    if not cookie or not token or not secrets.compare_digest(cookie, token):
        raise HTTPException(403, _("This form has expired. Reload the page and try again."))


def kartu_pengguna(uid: int | None) -> dict[str, int]:
    if uid is None:
        return {}
    with db() as c:
        return {r["pelajaran"]: r["sampai"] for r in c.execute(
            "select pelajaran, sampai from kartu_progres where pengguna_id=?", (uid,))}


def progres_pengguna(uid: int | None) -> dict[str, set[str]]:
    if uid is None:
        return {}
    with db() as c:
        rows = c.execute("select pelajaran, lembar from soal_lulus where pengguna_id=?", (uid,)).fetchall()
    out: dict[str, set[str]] = {}
    for r in rows:
        out.setdefault(r["pelajaran"], set()).add(r["lembar"])
    return out


def kunci_soal(nomor: int) -> str:
    """Kunci soal di tabel soal_lulus: "Soal<n>" menurut urutan di kunci.yaml, sama di semua bahasa (ADR 0012).
    Nama ini sama dengan nama lembar konten Indonesia, jadi baris lama tetap terbaca."""
    return f"Soal{nomor}"


def ambil_pelajaran(modul: str, slug: str) -> dict:
    p = konten.isi_pelajaran(modul, slug)
    if not p:
        raise HTTPException(404)
    return p


# ---------------- halaman publik ----------------

@app.get("/", response_class=HTMLResponse)
def beranda(request: Request):
    tersedia = [p for p in konten.semua_pelajaran() if p["tersedia"]]
    u = pengguna_saat_ini(request)
    progres = progres_pengguna(u["id"] if u else None)
    # stasiun berikutnya: pelajaran tersedia pertama yang proyeknya belum lulus semua
    berikut = next((p for p in tersedia if len(progres.get(p["id"], ())) < p["jumlah_soal"]), tersedia[0] if tersedia else None)
    return render(request, "beranda.html", pengguna=u, progres=progres, pertama=berikut,
                  jumlah_fungsi=len(konten.referensi()))


@app.get("/learn", response_class=HTMLResponse)
def belajar(request: Request):
    u = pengguna_saat_ini(request)
    return render(request, "belajar.html", pengguna=u, progres=progres_pengguna(u["id"] if u else None))


@app.get("/learn/{modul}/{slug}", response_class=HTMLResponse)
def pelajaran(request: Request, modul: str, slug: str):
    p = ambil_pelajaran(modul, slug)
    if modul != p["modul"] or slug != p["slug"]:  # slug modul/pelajaran lama (alias) -> URL kanonis
        return RedirectResponse(tautan(f"/learn/{p['modul']}/{p['slug']}"), status_code=301)
    u = pengguna_saat_ini(request)
    uid = u["id"] if u else None
    return render(request, "pelajaran.html", p=p, pengguna=u, progres=progres_pengguna(uid),
                  kartu_sampai=kartu_pengguna(uid).get(p["id"], 0))


@app.get("/learn/{modul}/{slug}/practice.xlsx")
def unduh_soal(modul: str, slug: str):
    p = ambil_pelajaran(modul, slug)
    return FileResponse(
        p["folder_konten"] / "soal.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=_("%(slug)s-practice.xlsx") % {"slug": p["slug"]},
    )


@app.post("/learn/{modul}/{slug}/grade", response_class=HTMLResponse)
async def nilai_jawaban(request: Request, modul: str, slug: str,
                        jawaban: UploadFile = File(...), csrf: str = Form("")):
    periksa_csrf(request, csrf)
    p = ambil_pelajaran(modul, slug)
    batasi(request, f"nilai:{ip_klien(request)}", 30, 300)
    u = pengguna_saat_ini(request)
    data = await jawaban.read(MAKS_UKURAN + 1)
    try:
        hasil = nilai(data, p["kunci"])
        ditolak = None
    except FileDitolak as e:
        hasil, ditolak = None, str(e)

    uid_baru = None
    if hasil and not u:
        u, uid_baru = pastikan_pengguna(request)
    uid = u["id"] if u else None
    if hasil:
        with db() as c:
            catat(c, "latihan_dikirim", uid, pelajaran=p["id"], skor=hasil["skor"],
                  lulus_semua=hasil["lulus_semua"], aplikasi=hasil["aplikasi"])
            if uid is not None:
                now = int(time.time())
                c.execute(
                    "insert into percobaan(pengguna_id, pelajaran, skor, lulus_semua, detail, waktu) values (?,?,?,?,?,?)",
                    (uid, p["id"], hasil["skor"], int(hasil["lulus_semua"]), json.dumps(hasil, ensure_ascii=False), now),
                )
                for nomor, s in enumerate(hasil["soal"], start=1):
                    if s["lulus"]:
                        # Kunci progres = urutan soal, bukan nama lembar (yang boleh berbeda per bahasa; ADR 0012).
                        c.execute("insert or ignore into soal_lulus values (?,?,?,?)", (uid, p["id"], kunci_soal(nomor), now))
            if hasil["lulus_semua"]:
                catat(c, "latihan_lulus", uid, pelajaran=p["id"])
                if uid is not None:
                    _cek_modul_selesai(c, uid, p["id"])

    resp = render(request, "pelajaran.html", status=400 if ditolak else 200, p=p, pengguna=u,
                  progres=progres_pengguna(uid), hasil=hasil, ditolak=ditolak,
                  kartu_sampai=kartu_pengguna(uid).get(p["id"], 0))
    if uid_baru:
        pasang_sesi(resp, uid_baru)
    return resp


UMUR_FILE_LAPORAN = 90 * 24 * 3600  # file lampiran laporan dihapus setelah 90 hari (ADR 0007)


@app.post("/learn/{modul}/{slug}/report", response_class=HTMLResponse)
async def lapor_nilai(request: Request, modul: str, slug: str, komentar: str = Form(""), ringkasan: str = Form(""),
                      email: str = Form(""), jawaban: UploadFile | None = File(None), csrf: str = Form("")):
    """Laporan "nilai terasa salah" (docs/specs/laporan-nilai.md). File hanya disimpan bila dilampirkan."""
    periksa_csrf(request, csrf)
    p = ambil_pelajaran(modul, slug)
    u = pengguna_saat_ini(request)
    uid = u["id"] if u else None
    komentar = komentar.strip()[:1000]
    ringkasan = ringkasan.strip()[:500]
    data = await jawaban.read(MAKS_UKURAN + 1) if jawaban is not None and jawaban.filename else b""

    def tampil(status: int = 200, **ctx) -> HTMLResponse:
        return render(request, "pelajaran.html", status=status, p=p, pengguna=u, progres=progres_pengguna(uid),
                      kartu_sampai=kartu_pengguna(uid).get(p["id"], 0), **ctx)

    def gagal(pesan: str) -> HTMLResponse:
        return tampil(400, galat_laporan=pesan, komentar_laporan=komentar, ringkasan=ringkasan, email_laporan=email)

    alamat = None
    if not u and email.strip():
        alamat = auth.normalisasi_email(email)
        if not alamat:
            return gagal(_("That email address doesn't look right. Leave it empty if you don't want a reply."))
    if not komentar and not data:
        return gagal(_("Tell us what is wrong, or attach your answer file."))
    batasi(request, f"laporan:{ip_klien(request)}", 5, 3600)

    berkas = hasil = aplikasi = None
    if data:
        try:
            periksa_file(data)
            berkas = bersihkan_metadata(data)
        except FileDitolak as e:
            return gagal(_("The file can't be attached. %(alasan)s") % {"alasan": e})
        except Exception:
            return gagal(_("The file can't be attached. The .xlsx file is damaged or incomplete."))
        aplikasi = aplikasi_pembuat(berkas)
        try:  # dinilai ulang di server; ringkasan dari halaman hanya pelengkap
            h = nilai(berkas, p["kunci"])
            hasil = {"skor": h["skor"], "soal": [{"lembar": x["lembar"], "kode": x["kode"]} for x in h["soal"]]}
        except FileDitolak as e:
            hasil = {"ditolak": str(e)}

    now = int(time.time())
    with db() as c:
        hapus_lampiran_lama(c, now)
        lid = c.execute("insert into laporan(pengguna_id, email, pelajaran, komentar, ringkasan, hasil, aplikasi, waktu) "
                        "values (?,?,?,?,?,?,?,?)",
                        (uid, alamat, p["id"], komentar, ringkasan or None,
                         json.dumps(hasil, ensure_ascii=False) if hasil else None, aplikasi, now)).lastrowid
        if berkas is not None:
            kunci = lampiran.kunci_laporan(lid)
            lampiran.simpan(kunci, berkas)
            c.execute("update laporan set file_kunci = ? where id = ?", (kunci, lid))
        catat(c, "laporan_nilai", uid, pelajaran=p["id"], ada_file=berkas is not None)
    return tampil(laporan_terkirim=True)


MAKS_KOMENTAR_UMPAN = 500


@app.get("/learn/{modul}/{slug}/feedback")
def umpan_balik_get(modul: str, slug: str):
    p = ambil_pelajaran(modul, slug)
    return RedirectResponse(tautan(f"/learn/{p['modul']}/{p['slug']}") + "#umpan-balik", status_code=303)


@app.post("/learn/{modul}/{slug}/feedback", response_class=HTMLResponse)
def umpan_balik(request: Request, modul: str, slug: str, nilai: str = Form(""), komentar: str = Form(""),
                csrf: str = Form("")):
    """Umpan balik kejelasan pelajaran (docs/specs/uji-pengguna.md, ADR 0014): disimpan sebagai peristiwa."""
    periksa_csrf(request, csrf)
    p = ambil_pelajaran(modul, slug)
    komentar = komentar.strip()[:MAKS_KOMENTAR_UMPAN]
    try:
        angka = int(nilai)
    except ValueError:
        angka = 0
    if not 1 <= angka <= 5:
        u = pengguna_saat_ini(request)
        uid = u["id"] if u else None
        return render(request, "pelajaran.html", status=400, p=p, pengguna=u, progres=progres_pengguna(uid),
                      kartu_sampai=kartu_pengguna(uid).get(p["id"], 0),
                      galat_umpan=_("Choose a rating from 1 to 5."), komentar_umpan=komentar)
    batasi(request, f"umpan:{ip_klien(request)}", 10, 3600)
    u, uid_baru = pastikan_pengguna(request)
    uid = u["id"] if u else None
    data = {"pelajaran": p["id"], "nilai": angka, **({"komentar": komentar} if komentar else {})}
    with db() as c:
        catat(c, "umpan_balik", uid, **data)
    resp = render(request, "pelajaran.html", p=p, pengguna=u, progres=progres_pengguna(uid),
                  kartu_sampai=kartu_pengguna(uid).get(p["id"], 0), umpan_terkirim=True)
    if uid_baru:
        pasang_sesi(resp, uid_baru)
    return resp


def hapus_lampiran_lama(c, now: int) -> None:
    """File lampiran dihapus 90 hari setelah laporan masuk; teks laporannya tetap (ADR 0007)."""
    for r in c.execute("select id, file_kunci from laporan where file_kunci is not null and waktu < ?",
                       (now - UMUR_FILE_LAPORAN,)).fetchall():
        lampiran.hapus(r["file_kunci"])
        c.execute("update laporan set file_kunci = null where id = ?", (r["id"],))


@app.post("/api/progres-kartu")
async def progres_kartu(request: Request):
    token = request.headers.get("x-csrf", "")
    cookie = request.cookies.get("csrf")
    if not cookie or not token or not secrets.compare_digest(cookie, token):
        return JSONResponse({"ok": False, "pesan": "CSRF"}, status_code=403)
    try:
        body = await request.json()
        modul, slug = str(body["pelajaran"]).split("/", 1)
        sampai = int(body["sampai"])
    except Exception:
        return JSONResponse({"ok": False, "pesan": "Data tidak valid"}, status_code=400)
    p = konten.isi_pelajaran(modul, slug)
    if not p or not 0 <= sampai <= p["jumlah_kartu"]:
        return JSONResponse({"ok": False, "pesan": "Data tidak valid"}, status_code=400)
    u, uid_baru = pastikan_pengguna(request)
    if not u:
        return JSONResponse({"ok": False, "pesan": "Terlalu banyak permintaan"}, status_code=429)
    with db() as c:
        lama = c.execute("select sampai from kartu_progres where pengguna_id=? and pelajaran=?", (u["id"], p["id"])).fetchone()
        lama = lama["sampai"] if lama else 0
        if sampai > lama:
            c.execute("insert into kartu_progres values (?,?,?,?) on conflict(pengguna_id, pelajaran) "
                      "do update set sampai=excluded.sampai, waktu=excluded.waktu",
                      (u["id"], p["id"], sampai, int(time.time())))
            if sampai == p["jumlah_kartu"]:
                catat(c, "kartu_selesai", u["id"], pelajaran=p["id"])
    resp = JSONResponse({"ok": True, "sampai": max(sampai, lama)})
    if uid_baru:
        pasang_sesi(resp, uid_baru)
    return resp


@app.get("/learn/{modul}/{slug}/grade")
def nilai_get(modul: str, slug: str):
    p = ambil_pelajaran(modul, slug)
    return RedirectResponse(tautan(f"/learn/{p['modul']}/{p['slug']}") + "#latihan", status_code=303)


def _cek_modul_selesai(c, uid: int, pelajaran_id: str) -> None:
    m = konten.modul_dari(pelajaran_id)
    tersedia = [x for x in m["pelajaran"] if x["tersedia"]]
    for x in tersedia:
        jumlah = konten.isi_pelajaran(x["modul"], x["slug"])["jumlah_soal"]
        lulus = c.execute("select count(*) from soal_lulus where pengguna_id=? and pelajaran=?", (uid, x["id"])).fetchone()[0]
        if lulus < jumlah:
            return
    sudah = c.execute("select 1 from peristiwa where nama='modul_selesai' and pengguna_id=? and data like ?",
                      (uid, f'%"{m["id"]}"%')).fetchone()
    if not sudah:
        catat(c, "modul_selesai", uid, modul=m["id"])


# ---------------- akun ----------------

def wajib_akun_email() -> None:
    if not auth.akun_email_aktif():
        raise HTTPException(404)


@app.get("/login", response_class=HTMLResponse)
def masuk(request: Request, next: str = ""):
    wajib_akun_email()
    return render(request, "masuk.html", next=auth.path_aman(next))


@app.post("/login", response_class=HTMLResponse)
def masuk_kirim(request: Request, email: str = Form(""), next: str = Form(""), csrf: str = Form("")):
    wajib_akun_email()
    periksa_csrf(request, csrf)
    alamat = auth.normalisasi_email(email)
    if not alamat:
        return render(request, "masuk.html", status=400, next=auth.path_aman(next), galat=_("That email address doesn't look right."), email=email)
    batasi(request, f"masuk-ip:{ip_klien(request)}", 10, 900)
    batasi(request, f"masuk-email:{alamat}", 5, 900)
    url = f"{auth.base_url()}{tautan('/login/verify')}?token={auth.buat_token_masuk(alamat, auth.path_aman(next))}"
    try:
        terkirim = auth.kirim_tautan(alamat, url)
    except Exception:  # SMTP mati/menolak: jangan tampilkan galat 500
        log.exception("Gagal mengirim email tautan masuk")
        return render(request, "masuk.html", status=503, next=auth.path_aman(next), email=email,
                      galat=_("We couldn't send the sign-in email. Try again in a moment."))
    return render(request, "cek_email.html", email=alamat, tautan_dev=None if terkirim else (url if auth.mode_dev() else None))


@app.get("/login/verify")
def verifikasi(request: Request, token: str = ""):
    wajib_akun_email()
    data = auth.baca_token_masuk(token)
    if not data:
        return render(request, "masuk.html", status=400, next=auth.path_aman(None),
                      galat=_("This sign-in link is invalid or has expired. Request a new one."))
    anon = pengguna_saat_ini(request)
    with db() as c:
        # Satu pernyataan atomik: token yang sama tidak bisa dipakai dua kali, juga di D1 tanpa transaksi.
        pakai = c.execute("insert into token_terpakai values (?,?) on conflict(jti) do nothing",
                          (data["j"], int(time.time())))
        if pakai.rowcount == 0:
            return render(request, "masuk.html", status=400, next=auth.path_aman(None),
                          galat=_("This link has already been used. Request a new one."))
        # jti yang tokennya sudah kedaluwarsa tidak perlu disimpan lagi
        c.execute("delete from token_terpakai where waktu < ?", (int(time.time()) - auth.UMUR_TOKEN - 60,))
        row = c.execute("select id from pengguna where email=?", (data["e"],)).fetchone()
        if row:
            uid = row["id"]
        elif anon and anon["email"] is None:
            # progres anonim di browser ini ikut ke akun (docs/specs/progres-anonim.md)
            c.execute("update pengguna set email = ? where id = ? and email is null", (data["e"], anon["id"]))
            uid = anon["id"]
            catat(c, "daftar", uid, dari_anonim=True)
        else:
            c.execute("insert into pengguna(email, dibuat) values (?,?) on conflict(email) do nothing",
                      (data["e"], int(time.time())))
            uid = c.execute("select id from pengguna where email=?", (data["e"],)).fetchone()["id"]
            catat(c, "daftar", uid)
    resp = RedirectResponse(auth.path_aman(data.get("n")), status_code=303)
    pasang_sesi(resp, uid)
    return resp


@app.post("/logout")
def keluar(request: Request, csrf: str = Form("")):
    wajib_akun_email()
    periksa_csrf(request, csrf)
    resp = RedirectResponse(tautan("/"), status_code=303)
    resp.delete_cookie("sesi")
    return resp


@app.get("/progress", response_class=HTMLResponse)
def progres(request: Request):
    return halaman_progres(request)


def halaman_progres(request: Request, status: int = 200, **ekstra):
    u = pengguna_saat_ini(request)
    if not u and auth.akun_email_aktif():
        return RedirectResponse(f"{tautan('/login')}?next={tautan('/progress')}", status_code=303)
    uid = u["id"] if u else None
    jumlah = {p["id"]: konten.isi_pelajaran(p["modul"], p["slug"])["jumlah_soal"]
              for p in konten.semua_pelajaran() if p["tersedia"]}
    riwayat = []
    if uid is not None:
        with db() as c:
            riwayat = c.execute("select pelajaran, skor, waktu from percobaan where pengguna_id=? order by waktu desc limit 10",
                                (uid,)).fetchall()
    kartu_total = {p["id"]: konten.isi_pelajaran(p["modul"], p["slug"])["jumlah_kartu"]
                   for p in konten.semua_pelajaran() if p["tersedia"]}
    return render(request, "progres.html", status=status, pengguna=u, progres=progres_pengguna(uid), jumlah=jumlah,
                  riwayat=riwayat, kartu=kartu_pengguna(uid), kartu_total=kartu_total,
                  bergabung=request.query_params.get("joined") == "1", **ekstra)


# ---------------- pindah perangkat (docs/specs/pindah-perangkat.md, ADR 0016) ----------------

HURUF_KODE = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"  # tanpa 0/O dan 1/I/L
UMUR_KODE = 30 * 60


def _norm_kode(kode: str) -> str:
    return "".join(ch for ch in (kode or "").upper() if ch.isalnum())[:16]


@app.post("/progress/transfer", response_class=HTMLResponse)
def buat_kode_pindah(request: Request, csrf: str = Form("")):
    periksa_csrf(request, csrf)
    u = pengguna_saat_ini(request)
    if not u or u["email"]:
        return RedirectResponse(tautan("/progress"), status_code=303)
    batasi(request, f"pindah-buat:{ip_klien(request)}", 10, 3600)
    kode = "".join(secrets.choice(HURUF_KODE) for _i in range(8))
    with db() as c:
        catat(c, "kode_pindah", u["id"], kode=kode)
    url = f"{auth.base_url()}{tautan('/continue')}?code={kode}"
    return halaman_progres(request, kode_pindah=f"{kode[:4]}-{kode[4:]}", tautan_pindah=url)


@app.get("/progress/transfer")
def buat_kode_pindah_get():
    # Tautan ganti bahasa atau muat ulang dari halaman hasil POST: kembali ke Progres tanpa membuat kode.
    return RedirectResponse(tautan("/progress") + "#pindah", status_code=303)


@app.get("/continue", response_class=HTMLResponse)
def lanjut(request: Request, code: str = ""):
    # GET tidak pernah memakai kode: pratinjau tautan di aplikasi chat membuka URL ini sendiri.
    return render(request, "lanjut.html", kode=_norm_kode(code))


@app.post("/continue", response_class=HTMLResponse)
def lanjut_kirim(request: Request, code: str = Form(""), csrf: str = Form("")):
    periksa_csrf(request, csrf)
    batasi(request, f"pindah-pakai:{ip_klien(request)}", 10, 900)
    kode = _norm_kode(code)

    def gagal(pesan: str):
        return render(request, "lanjut.html", status=400, kode=kode, galat=pesan)

    sekarang = pengguna_saat_ini(request)
    if sekarang and sekarang["email"]:
        return gagal(_("This browser is signed in with an email. Sign in with that email on your other device instead."))
    with db() as c:
        row = c.execute("select pengguna_id from peristiwa where nama='kode_pindah' and data=? and waktu>=? "
                        "order by id desc limit 1",
                        (json.dumps({"kode": kode}), int(time.time()) - UMUR_KODE)).fetchone() if len(kode) == 8 else None
        if not row:
            return gagal(_("That code doesn't exist or has expired. Make a new one on your other device."))
        pakai = c.execute("insert into token_terpakai values (?,?) on conflict(jti) do nothing",
                          (f"pindah:{kode}", int(time.time())))
        if pakai.rowcount == 0:
            return gagal(_("That code has already been used. Make a new one on your other device."))
        asal = row["pengguna_id"]
        gabung = sekarang["id"] if sekarang and sekarang["id"] != asal else None
        if gabung is not None:
            # Setiap pernyataan idempoten: aman di D1 tanpa transaksi.
            c.execute("insert into kartu_progres(pengguna_id, pelajaran, sampai, waktu) "
                      "select ?, pelajaran, sampai, waktu from kartu_progres where pengguna_id=? and true "
                      "on conflict(pengguna_id, pelajaran) do update set "
                      "sampai=max(kartu_progres.sampai, excluded.sampai), waktu=max(kartu_progres.waktu, excluded.waktu)",
                      (asal, gabung))
            c.execute("insert or ignore into soal_lulus(pengguna_id, pelajaran, lembar, waktu) "
                      "select ?, pelajaran, lembar, waktu from soal_lulus where pengguna_id=?", (asal, gabung))
            for tabel in ("percobaan", "peristiwa", "laporan"):
                c.execute(f"update {tabel} set pengguna_id=? where pengguna_id=?", (asal, gabung))
            c.execute("delete from kartu_progres where pengguna_id=?", (gabung,))
            c.execute("delete from soal_lulus where pengguna_id=?", (gabung,))
        catat(c, "pindah_perangkat", asal, gabung=gabung)
    resp = RedirectResponse(tautan("/progress") + "?joined=1", status_code=303)
    pasang_sesi(resp, asal)
    return resp


# ---------------- referensi ----------------

@app.get("/reference", response_class=HTMLResponse)
def referensi(request: Request):
    return render(request, "referensi.html", kategori=konten.kategori_referensi())


@app.get("/reference/{nama}", response_class=HTMLResponse)
def fungsi(request: Request, nama: str):
    f = konten.cari_fungsi(nama)
    if not f:
        raise HTTPException(404)
    if nama != f["nama"]:
        return RedirectResponse(tautan(f"/reference/{f['nama']}"), status_code=301)
    pel = None
    if f.get("pelajaran"):
        m, s = f["pelajaran"].split("/")
        pel = konten.cari_pelajaran(m, s)
    terkait = [t for t in f.get("terkait", []) if konten.cari_fungsi(t)]
    return render(request, "fungsi.html", f={**f, "terkait": terkait}, pel=pel)


# ---------------- Pro ----------------

@app.get("/pro", response_class=HTMLResponse)
def pro(request: Request):
    u = pengguna_saat_ini(request)
    if not permintaan_head(request):  # HEAD dari pemantau bukan klik
        with db() as c:
            catat(c, "klik_pro", u["id"] if u else None)
    return render(request, "pro.html", pengguna=u)


@app.post("/pro", response_class=HTMLResponse)
def pro_daftar(request: Request, email: str = Form(""), csrf: str = Form("")):
    periksa_csrf(request, csrf)
    alamat = auth.normalisasi_email(email)
    if not alamat:
        return render(request, "pro.html", status=400, galat=_("That email address doesn't look right."), email=email)
    u = pengguna_saat_ini(request)
    with db() as c:
        baru = c.execute("insert or ignore into daftar_tunggu values (?,?)", (alamat, int(time.time()))).rowcount
        if baru:
            catat(c, "daftar_tunggu", u["id"] if u else None)
    return render(request, "pro.html", pengguna=u, terdaftar=True)


# ---------------- admin & SEO ----------------

def wajib_admin(request: Request) -> None:
    """Halaman admin (docs/specs/progres-anonim.md):
    - ADMIN_TOKEN lewat HTTP Basic (nama pengguna bebas);
    - bila AKUN_EMAIL=1, juga email di ADMIN_EMAILS yang sedang login.
    Tanpa ADMIN_TOKEN dan tanpa akun admin: 404 supaya keberadaannya tidak terlihat."""
    if auth.akun_email_aktif():
        u = pengguna_saat_ini(request)
        admin = {e.strip().lower() for e in os.environ.get("ADMIN_EMAILS", "").split(",") if e.strip()}
        if u and u["email"] and u["email"] in admin:
            return
    token = os.environ.get("ADMIN_TOKEN", "")
    if not token:
        raise HTTPException(404)
    h = request.headers.get("authorization", "")
    if h.lower().startswith("basic "):
        try:
            sandi = base64.b64decode(h[6:]).decode("utf-8").partition(":")[2]
        except Exception:
            sandi = ""
        if secrets.compare_digest(sandi.encode(), token.encode()):
            return
    raise HTTPException(401, _("Enter the admin password."), headers={"WWW-Authenticate": 'Basic realm="admin", charset="UTF-8"'})


@app.get("/admin/laporan", response_class=HTMLResponse)
def daftar_laporan(request: Request):
    wajib_admin(request)
    with db() as c:
        rows = c.execute("""
            select l.id, l.pelajaran, l.komentar, l.ringkasan, l.hasil, l.aplikasi, l.waktu,
                   l.file_kunci is not null ada_file, coalesce(p.email, l.email) email
            from laporan l left join pengguna p on p.id = l.pengguna_id
            order by l.id desc limit 100""").fetchall()
    laporan = [{**dict(r), "hasil": json.loads(r["hasil"]) if r["hasil"] else None} for r in rows]
    return render(request, "laporan.html", laporan=laporan)


@app.get("/admin/laporan/{lid}/jawaban.xlsx")
def unduh_laporan(request: Request, lid: int):
    wajib_admin(request)
    with db() as c:
        r = c.execute("select file_kunci from laporan where id = ?", (lid,)).fetchone()
    isi = lampiran.ambil(r["file_kunci"]) if r and r["file_kunci"] else None
    if isi is None:
        raise HTTPException(404)
    return Response(isi, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    headers={"Content-Disposition": f'attachment; filename="laporan-{lid}.xlsx"',
                             "Cache-Control": "no-store"})


@app.get("/admin/metrik", response_class=HTMLResponse)
def metrik(request: Request):
    wajib_admin(request)
    with db() as c:
        per = c.execute("select nama, count(*) n, count(distinct pengguna_id) orang from peristiwa group by nama order by nama").fetchall()
        # Unggahan per aplikasi pembuat file: bila satu aplikasi (mis. Excel for the web) jauh lebih sering
        # gagal, kemungkinan penilai belum mengenali cara aplikasi itu menyimpan file.
        aplikasi = c.execute("""
            with u as (select json_extract(data, '$.aplikasi') a, json_extract(data, '$.skor') s,
                              json_extract(data, '$.lulus_semua') l
                       from peristiwa where nama = 'latihan_dikirim' and json_extract(data, '$.aplikasi') is not null)
            select a aplikasi, count(*) n, sum(l) lulus,
                   round(100.0 * avg(cast(substr(s, 1, instr(s, '/') - 1) as real)
                                     / cast(substr(s, instr(s, '/') + 1) as real))) persen_soal
            from u group by a order by n desc""").fetchall()
        tot = {
            "pengguna": c.execute("select count(*) from pengguna").fetchone()[0],
            "daftar_tunggu": c.execute("select count(*) from daftar_tunggu").fetchone()[0],
        }
        pelajaran, komentar = laporan_pelajaran(c)
    return render(request, "metrik.html", per=per, tot=tot, aplikasi=aplikasi, pelajaran=pelajaran, komentar=komentar)


def laporan_pelajaran(c) -> tuple[list[dict], list[dict]]:
    """Untuk uji pengguna (docs/specs/uji-pengguna.md): per pelajaran, titik berhenti di kartu, soal yang paling
    sering gagal, dan kejelasan menurut umpan balik; plus komentar terbaru. Diolah di Python karena datanya JSON."""
    from collections import Counter
    daftar = [p for p in konten.semua_pelajaran() if p["tersedia"]]
    judul = {p["id"]: p["judul"] for p in daftar}

    nilai: dict[str, dict] = {}  # pelajaran -> {pengguna: nilai terakhir}; peristiwa urut id = urut waktu
    komentar = []
    for r in c.execute("select id, pengguna_id, data, waktu from peristiwa where nama = 'umpan_balik' order by id").fetchall():
        try:
            d = json.loads(r["data"] or "{}")
            n = int(d["nilai"])
        except (ValueError, KeyError, TypeError):
            continue
        kunci = r["pengguna_id"] if r["pengguna_id"] is not None else f"anon-{r['id']}"
        nilai.setdefault(d.get("pelajaran"), {})[kunci] = n
        if d.get("komentar"):
            komentar.append({"waktu": r["waktu"], "pelajaran": judul.get(d.get("pelajaran"), d.get("pelajaran")),
                             "nilai": n, "komentar": d["komentar"]})
    komentar = komentar[::-1][:50]

    hasil = []
    for p in daftar:
        jumlah = konten.isi_pelajaran(p["modul"], p["slug"])["jumlah_kartu"]
        sampai = [r[0] for r in c.execute("select sampai from kartu_progres where pelajaran = ? and sampai >= 1",
                                          (p["id"],)).fetchall()]
        berhenti = Counter(s for s in sampai if s < jumlah).most_common(3)
        unggah = c.execute("select count(distinct pengguna_id) n, "
                           "count(distinct case when lulus_semua = 1 then pengguna_id end) lulus "
                           "from percobaan where pelajaran = ?", (p["id"],)).fetchone()
        gagal, coba = Counter(), Counter()
        for r in c.execute("select detail from percobaan where pelajaran = ? order by id desc limit 500", (p["id"],)).fetchall():
            try:
                soal = json.loads(r["detail"])["soal"]
            except (ValueError, KeyError, TypeError):
                continue
            for i, s in enumerate(soal, start=1):  # menurut urutan: lembar Task1/Soal1 beda nama per bahasa (ADR 0012)
                coba[i] += 1
                gagal[i] += 0 if s.get("lulus") else 1
        sulit = max(coba, key=lambda i: (gagal[i] / coba[i], coba[i]), default=None)
        n_nilai = list(nilai.get(p["id"], {}).values())
        hasil.append({
            "judul": p["judul"], "id": p["id"], "jumlah_kartu": jumlah,
            "mulai": len(sampai), "selesai": sum(1 for s in sampai if s >= jumlah),
            "berhenti": berhenti, "unggah": unggah["n"], "lulus": unggah["lulus"],
            "sulit": ({"soal": sulit, "persen": round(100 * gagal[sulit] / coba[sulit]), "dari": coba[sulit]}
                      if sulit is not None and gagal[sulit] else None),
            "kejelasan": round(sum(n_nilai) / len(n_nilai), 1) if n_nilai else None, "n_nilai": len(n_nilai),
        })
    return hasil, komentar


@app.get("/healthz")
def healthz():
    """Dipakai pemeriksa kesehatan host/kontainer: aplikasi hidup dan database bisa dibaca."""
    with db() as c:
        c.execute("select 1").fetchone()
    return {"ok": True}


@app.get("/robots.txt", response_class=PlainTextResponse)
def robots():
    return f"User-agent: *\nDisallow: /admin/\nSitemap: {auth.base_url()}/sitemap.xml\n"


@app.get("/sitemap.xml")
def sitemap():
    """Setiap halaman di setiap bahasa, dengan pasangan hreflang (docs/specs/i18n.md)."""
    base = auth.base_url()
    urls = ["/", "/learn", "/reference", "/pro"]
    urls += [f"/learn/{p['modul']}/{p['slug']}" for p in konten.semua_pelajaran() if p["tersedia"]]
    urls += [f"/reference/{f['nama']}" for f in konten.referensi()]

    def alternatif(u: str) -> str:
        semua = [(k, base + tautan(u, k)) for k in i18n.BAHASA] + [("x-default", base + tautan(u, i18n.BAHASA_BAWAAN))]
        return "".join(f'<xhtml:link rel="alternate" hreflang="{k}" href="{escape(h)}"/>' for k, h in semua)

    body = "".join(f"<url><loc>{escape(base + tautan(u, k))}</loc>{alternatif(u)}</url>" for u in urls for k in i18n.BAHASA)
    xml = ('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
           f'xmlns:xhtml="http://www.w3.org/1999/xhtml">{body}</urlset>')
    return Response(xml, media_type="application/xml")


@app.exception_handler(StarletteHTTPException)
async def galat_http(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404:
        return render(request, "galat.html", status=404, judul=_("Page not found"),
                      pesan=_("The page you are looking for doesn't exist or isn't available yet."))
    resp = render(request, "galat.html", status=exc.status_code, judul=_("Something went wrong"), pesan=str(exc.detail))
    for k, v in (exc.headers or {}).items():
        resp.headers[k] = v
    return resp
