"""Penyimpanan file lampiran laporan (ADR 0007, 0009).

DB_DRIVER=d1  -> R2 lewat Worker "Gudang" (http://r2.internal/<kunci>).
selain itu    -> folder lokal LAMPIRAN_DIR (bawaan: folder "lampiran" di samping APP_DB).
Kunci selalu diawali "laporan/".
"""
from __future__ import annotations

import os
import re
import urllib.error
import urllib.request
from pathlib import Path

from .db import db_path, penggerak

POLA_KUNCI = re.compile(r"^laporan/[0-9]+\.xlsx$")


def kunci_laporan(laporan_id: int) -> str:
    return f"laporan/{int(laporan_id)}.xlsx"


def _periksa(kunci: str) -> str:
    if not POLA_KUNCI.match(kunci):
        raise ValueError(f"Kunci lampiran tidak sah: {kunci!r}")
    return kunci


def _folder() -> Path:
    return Path(os.environ.get("LAMPIRAN_DIR") or db_path().parent / "lampiran")


def _url(kunci: str) -> str:
    return os.environ.get("R2_URL", "http://r2.internal").rstrip("/") + "/" + kunci


def _r2(metode: str, kunci: str, data: bytes | None = None) -> bytes | None:
    req = urllib.request.Request(_url(kunci), data=data, method=metode,
                                 headers={"Content-Type": "application/octet-stream"} if data is not None else {})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def simpan(kunci: str, data: bytes) -> None:
    _periksa(kunci)
    if penggerak() == "d1":
        _r2("PUT", kunci, data)
        return
    f = _folder() / kunci
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(data)


def ambil(kunci: str) -> bytes | None:
    _periksa(kunci)
    if penggerak() == "d1":
        return _r2("GET", kunci)
    f = _folder() / kunci
    return f.read_bytes() if f.is_file() else None


def hapus(kunci: str) -> None:
    _periksa(kunci)
    if penggerak() == "d1":
        _r2("DELETE", kunci)
        return
    (_folder() / kunci).unlink(missing_ok=True)
