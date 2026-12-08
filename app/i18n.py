"""Bahasa tampilan (docs/specs/i18n.md, ADR 0011).

- Bahasa sumber Inggris: string di kode dan template ditulis dalam bahasa Inggris.
- Terjemahan dibaca langsung dari locales/<bahasa>/LC_MESSAGES/messages.po (tanpa kompilasi .mo).
- Bahasa permintaan diambil dari awalan URL (/en/..., /id/...) oleh MiddlewareBahasa dan disimpan di
  contextvar, jadi gettext() di mana saja (template, main.py, penilai) memakai bahasa yang benar.
"""
from __future__ import annotations

import gettext as _gettext_std
from contextvars import ContextVar
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote

from babel.messages.pofile import read_po

from . import auth

BAHASA = ("en", "id")
BAHASA_BAWAAN = "en"  # sejak fase 4 (docs/specs/i18n.md); sebelumnya "id"
NAMA_BAHASA = {"en": "English", "id": "Bahasa Indonesia"}
LOCALE_HTML = {"en": "en", "id": "id"}
LOCALE_ANGKA = {"en": "en-US", "id": "id-ID"}  # untuk toLocaleString di browser
LOCALES = Path(__file__).resolve().parent.parent / "locales"

# Di luar permintaan (tes, skrip) dipakai bahasa sumber; setiap permintaan diisi MiddlewareBahasa.
_bahasa: ContextVar[str] = ContextVar("bahasa", default="en")


def bahasa() -> str:
    return _bahasa.get()


def atur_bahasa(kode: str):
    """Untuk tes dan skrip: pasang bahasa aktif. Mengembalikan token untuk ContextVar.reset."""
    return _bahasa.set(kode if kode in BAHASA else BAHASA_BAWAAN)


# ---------------- katalog ----------------

class Katalog:
    def __init__(self, kode: str):
        self.pesan: dict[str, str | tuple[str, ...]] = {}
        self.js: dict[str, str] = {}
        self._jamak = lambda n: 0 if n == 1 else 1
        berkas = LOCALES / kode / "LC_MESSAGES" / "messages.po"
        if not berkas.is_file():
            return
        with berkas.open("rb") as f:
            cat = read_po(f, locale=kode)
        self._jamak = _gettext_std.c2py(cat.plural_expr)
        for m in cat:
            if not m.id or m.fuzzy:
                continue
            kunci = m.id[0] if isinstance(m.id, tuple) else m.id
            isi = m.string
            if isinstance(isi, tuple) and not all(isi) or not isi:
                continue
            self.pesan[kunci] = isi
            if any(lok[0].endswith(".js") for lok in m.locations) and isinstance(isi, str):
                self.js[kunci] = isi

    def gettext(self, s: str) -> str:
        isi = self.pesan.get(s)
        return isi if isinstance(isi, str) else s

    def ngettext(self, s: str, p: str, n: int) -> str:
        isi = self.pesan.get(s)
        if isinstance(isi, tuple):
            return isi[min(self._jamak(n), len(isi) - 1)]
        return s if n == 1 else p


@lru_cache
def katalog(kode: str) -> Katalog:
    return Katalog(kode)


def gettext(s: str) -> str:
    return katalog(bahasa()).gettext(s)


def ngettext(s: str, p: str, n: int) -> str:
    return katalog(bahasa()).ngettext(s, p, n)


_ = gettext


def kamus_js() -> dict[str, str]:
    """Terjemahan string JavaScript (t("...")) untuk bahasa aktif; kosong untuk bahasa sumber."""
    return katalog(bahasa()).js


# ---------------- URL ----------------

def tautan(path: str = "/", kode: str | None = None) -> str:
    """URL halaman ber-awalan bahasa: tautan("/learn") -> "/id/learn"."""
    return f"/{kode or bahasa()}{path if path.startswith('/') else '/' + path}"


def pilih_bahasa(cookie: str | None, accept_language: str | None) -> str:
    if cookie in BAHASA:
        return cookie
    pilihan = []
    for i, bagian in enumerate((accept_language or "").split(",")):
        tag, _sep, param = bagian.strip().partition(";")
        q = 1.0
        if param.strip().startswith("q="):
            try:
                q = float(param.strip()[2:])
            except ValueError:
                q = 0.0
        kode = tag.strip().lower().split("-")[0]
        if kode in BAHASA and q > 0:
            pilihan.append((-q, i, kode))
    return min(pilihan)[2] if pilihan else BAHASA_BAWAAN


# Jalur tanpa awalan bahasa: dilayani apa adanya.
TANPA_AWALAN = ("/static/", "/api/", "/admin/", "/admin")
BERKAS_AKAR = {"/healthz", "/robots.txt", "/sitemap.xml", "/favicon.ico"}
# Segmen pertama halaman (bahasa Inggris). Tanpa awalan bahasa -> dialihkan ke bahasa pilihan.
HALAMAN = {"learn", "reference", "progress", "pro", "login", "logout"}
# URL lama sebelum i18n (semuanya berbahasa Indonesia) -> 301 ke /id/...
LAMA = {"belajar": "learn", "referensi": "reference", "progres": "progress", "masuk": "login", "keluar": "logout"}
AKHIRAN_LAMA = {"soal.xlsx": "practice.xlsx", "nilai": "grade", "laporan": "report", "verifikasi": "verify"}


def alihkan_lama(path: str, slug_modul, slug_pelajaran=lambda m, s: s) -> str | None:
    """URL baru untuk URL lama, atau None. slug_modul(lama) -> slug modul baru, slug_pelajaran(modul, lama) ->
    slug pelajaran baru (keduanya dari alias di kurikulum.yaml), supaya pengalihannya cukup sekali."""
    bagian = path.strip("/").split("/")
    if not bagian or bagian[0] not in LAMA:
        return None
    baru = [LAMA[bagian[0]]]
    sisa = bagian[1:]
    if baru[0] == "learn" and sisa:
        sisa[0] = slug_modul(sisa[0])
        if len(sisa) > 1:
            sisa[1] = slug_pelajaran(sisa[0], sisa[1])
    sisa = [AKHIRAN_LAMA.get(s, s) if i == len(sisa) - 1 else s for i, s in enumerate(sisa)]
    return "/id/" + "/".join(baru + sisa)


class MiddlewareBahasa:
    """ASGI: lepas awalan /en|/id dari path sebelum routing, isi contextvar bahasa, ingat pilihan di cookie."""

    def __init__(self, app, slug_modul=lambda s: s, slug_pelajaran=lambda m, s: s):
        self.app = app
        self.slug_modul = slug_modul
        self.slug_pelajaran = slug_pelajaran

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        path: str = scope["path"]
        cookie = _baca_cookie(scope, "bahasa")
        segmen = path.split("/")[1] if path.count("/") >= 1 else ""

        if segmen in BAHASA:
            kode = segmen
            sisa = path[len(segmen) + 1:] or "/"
            scope = {**scope, "path": sisa, "raw_path": sisa.encode(), "bahasa": kode}
            token = _bahasa.set(kode)
            try:
                if cookie != kode:
                    send = _dengan_cookie(send, kode)
                return await self.app(scope, receive, send)
            finally:
                _bahasa.reset(token)

        if path.startswith(TANPA_AWALAN) or path in BERKAS_AKAR:
            token = _bahasa.set(cookie if cookie in BAHASA else BAHASA_BAWAAN)
            try:
                return await self.app(scope, receive, send)
            finally:
                _bahasa.reset(token)

        lama = alihkan_lama(path, self.slug_modul, self.slug_pelajaran)
        if lama:
            return await _alihkan(scope, send, lama, 301 if scope["method"] in ("GET", "HEAD") else 308)
        if path == "/" or segmen in HALAMAN:
            kode = pilih_bahasa(cookie, _baca_header(scope, b"accept-language"))
            return await _alihkan(scope, send, tautan(path, kode), 302 if scope["method"] in ("GET", "HEAD") else 307)

        token = _bahasa.set(cookie if cookie in BAHASA else BAHASA_BAWAAN)
        try:
            return await self.app(scope, receive, send)
        finally:
            _bahasa.reset(token)


def _baca_header(scope, nama: bytes) -> str | None:
    for k, v in scope.get("headers", []):
        if k == nama:
            return v.decode("latin-1")
    return None


def _baca_cookie(scope, nama: str) -> str | None:
    h = _baca_header(scope, b"cookie") or ""
    for bagian in h.split(";"):
        k, _sep, v = bagian.strip().partition("=")
        if k == nama:
            return v
    return None


def _dengan_cookie(send, kode: str):
    nilai = f"bahasa={kode}; Max-Age=31536000; Path=/; SameSite=Lax" + ("" if auth.mode_dev() else "; Secure")

    async def kirim(pesan):
        if pesan["type"] == "http.response.start":
            pesan = {**pesan, "headers": [*pesan.get("headers", []), (b"set-cookie", nilai.encode())]}
        await send(pesan)

    return kirim


async def _alihkan(scope, send, lokasi: str, status: int):
    qs = scope.get("query_string", b"")
    if qs:
        lokasi += "?" + qs.decode("latin-1")
    await send({"type": "http.response.start", "status": status,
                "headers": [(b"location", quote(lokasi, safe="/?=&%#:+").encode("latin-1")),
                            (b"content-length", b"0"), (b"vary", b"Cookie, Accept-Language")]})
    await send({"type": "http.response.body", "body": b""})
