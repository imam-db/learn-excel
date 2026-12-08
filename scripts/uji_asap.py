"""Uji asap situs yang sudah dideploy (langkah 6 di docs/specs/deploy.md). Hanya pustaka standar Python.

    python scripts/uji_asap.py https://domain-kamu.id

Dijalankan dari laptop pengembang (butuh tests/data/excel365/ untuk uji unggah) setelah
`docker compose up -d --build` di server. Yang diperiksa:
- /healthz, beranda, kurikulum, satu pelajaran, referensi, robots.txt, sitemap.xml, berkas statis;
- HTTPS: header HSTS, cookie Secure, http:// dialihkan ke https://;
- header keamanan;
- unggah jawaban Excel 365 asli lalu lulus semua soal.
Tidak meminta tautan masuk (supaya tidak mengirim email); itu diuji manual.
"""
from __future__ import annotations

import http.cookiejar
import re
import sys
import urllib.error
import urllib.request
import uuid
from pathlib import Path

AKAR = Path(__file__).resolve().parent.parent
JAWABAN = AKAR / "tests" / "data" / "excel365" / "benar-03-sumifs-unique-pivot.xlsx"
PELAJARAN = "/id/learn/migrating-to-365/sumifs-unique-pivot"
PELAJARAN_LAMA = "/belajar/migrasi-365/sumifs-unique-pivot"  # URL sebelum i18n, harus 301 ke PELAJARAN

hasil: list[tuple[bool, str]] = []


def cek(ok: bool, pesan: str) -> bool:
    hasil.append((ok, pesan))
    print(("  OK   " if ok else "  GAGAL ") + pesan)
    return ok


class TanpaAlih(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def main(base: str) -> int:
    base = base.rstrip("/")
    jar = http.cookiejar.CookieJar()
    buka = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar)).open

    def ambil(path: str, headers: dict | None = None, polos: bool = False, **kw):
        req = urllib.request.Request(base + path, headers={"User-Agent": "uji-asap", **(headers or {})}, **kw)
        try:
            return (urllib.request.urlopen if polos else buka)(req, timeout=30)
        except urllib.error.HTTPError as e:
            return e

    r = ambil("/healthz")
    cek(r.status == 200 and b'"ok":true' in r.read().replace(b" ", b""), "/healthz membalas ok")

    r = ambil("/")
    cek(r.status == 200, "beranda 200")
    h = r.headers
    if base.startswith("https://"):
        cek("max-age" in (h.get("Strict-Transport-Security") or ""), "HSTS terpasang (bukan mode dev)")
        cek(any(c.name == "csrf" and c.secure for c in jar), "cookie csrf bertanda Secure")
    cek(h.get("X-Frame-Options") == "DENY" and "frame-ancestors" in (h.get("Content-Security-Policy") or ""),
        "header keamanan ada")
    cek("uvicorn" not in (h.get("Server") or "").lower(), "header Server tidak menyebut uvicorn")

    for path in ["/id/learn", "/en/learn", PELAJARAN, PELAJARAN.replace("/id/", "/en/", 1), "/id/reference",
                 "/robots.txt", "/static/mesin-rumus.js"]:
        cek(ambil(path).status == 200, f"{path} 200")
    r = ambil("/sitemap.xml")
    isi = r.read().decode("utf-8", "replace")
    cek(r.status == 200 and base + "/id/learn" in isi and base + "/en/learn" in isi, "sitemap.xml memakai APP_BASE_URL dan memuat kedua bahasa")
    try:
        urllib.request.build_opener(TanpaAlih).open(urllib.request.Request(base + PELAJARAN_LAMA, headers={"User-Agent": "uji-asap"}), timeout=30)
        cek(False, "URL lama dialihkan permanen ke URL berbahasa")
    except urllib.error.HTTPError as e:
        cek(e.code == 301 and (e.headers.get("Location") or "") == PELAJARAN, "URL lama dialihkan permanen ke URL berbahasa")
    cek(ambil("/tidak-ada-halaman-ini").status == 404, "halaman tak dikenal 404")

    if base.startswith("https://"):
        try:
            urllib.request.build_opener(TanpaAlih).open(urllib.request.Request(
                "http://" + base[len("https://"):] + "/", headers={"User-Agent": "uji-asap"}), timeout=30)
            cek(False, "http:// dialihkan ke https://")
        except urllib.error.HTTPError as e:
            cek(e.code in (301, 302, 307, 308) and (e.headers.get("Location") or "").startswith("https://"),
                "http:// dialihkan ke https://")
        except OSError as e:
            cek(False, f"http:// dialihkan ke https:// ({e})")

    if not JAWABAN.exists():
        cek(False, f"file jawaban contoh tidak ada: {JAWABAN}")
    else:
        ambil(PELAJARAN)
        token = next((c.value for c in jar if c.name == "csrf"), "")
        batas = uuid.uuid4().hex
        badan = (
            f'--{batas}\r\nContent-Disposition: form-data; name="csrf"\r\n\r\n{token}\r\n'
            f'--{batas}\r\nContent-Disposition: form-data; name="jawaban"; filename="jawaban.xlsx"\r\n'
            "Content-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet\r\n\r\n"
        ).encode() + JAWABAN.read_bytes() + f"\r\n--{batas}--\r\n".encode()
        # cookie dikirim manual: cookie Secure tidak dikirim balik oleh CookieJar bila diuji lewat http lokal
        r = ambil(f"{PELAJARAN}/grade", data=badan, method="POST", polos=True,
                  headers={"Content-Type": f"multipart/form-data; boundary={batas}", "Cookie": f"csrf={token}"})
        teks = r.read().decode("utf-8", "replace")
        # skor tampil sebagai <span class="big">4/4</span>; "N dari M" juga dipakai label kartu, jadi jangan dipakai
        skor = re.search(r'class="big">(\d+)/(\d+)<', teks)
        cek(r.status == 200 and bool(skor) and skor.group(1) == skor.group(2),
            f"unggah jawaban Excel 365 dinilai lulus ({skor.group(1) + '/' + skor.group(2) if skor else 'skor tidak ditemukan'})")

    gagal = sum(1 for ok, _ in hasil if not ok)
    print(f"\n{len(hasil) - gagal}/{len(hasil)} lolos.")
    print("Masih manual: minta tautan masuk, pastikan email sampai (bukan spam) dan bisa dipakai masuk; buka /admin/metrik.")
    return 1 if gagal else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
