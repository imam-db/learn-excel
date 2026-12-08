"""Penggerak Cloudflare D1 lewat Worker "Gudang" (docs/specs/cloudflare.md, ADR 0009).

Kontainer tidak memegang token API. Permintaan ke http://d1.internal dicegat Worker (outbound intercept)
dan dijalankan dengan binding D1. Kelas di sini meniru bagian sqlite3 yang dipakai aplikasi:
execute(), fetchone(), fetchall(), iterasi, lastrowid, rowcount, dan baris yang bisa dibaca
lewat nama kolom atau indeks.
"""
from __future__ import annotations

import json
import os
import sqlite3
import urllib.error
import urllib.request


def _url() -> str:
    return os.environ.get("D1_URL", "http://d1.internal").rstrip("/")


class Baris:
    __slots__ = ("_kolom", "_nilai")

    def __init__(self, kolom: list[str], nilai: list):
        self._kolom = kolom
        self._nilai = nilai

    def __getitem__(self, k):
        if isinstance(k, (int, slice)):
            return self._nilai[k]
        try:
            return self._nilai[self._kolom.index(k)]
        except ValueError:
            raise IndexError(f"Tidak ada kolom {k!r}") from None

    def keys(self) -> list[str]:
        return list(self._kolom)

    def __len__(self) -> int:
        return len(self._nilai)

    def __iter__(self):
        return iter(self._nilai)

    def __eq__(self, other):
        return tuple(self._nilai) == tuple(other)

    def __repr__(self) -> str:
        return f"Baris({dict(zip(self._kolom, self._nilai))!r})"


class Kursor:
    def __init__(self, baris: list[Baris], lastrowid: int | None, rowcount: int):
        self._baris = baris
        self._i = 0
        self.lastrowid = lastrowid
        self.rowcount = rowcount

    def fetchone(self):
        if self._i >= len(self._baris):
            return None
        self._i += 1
        return self._baris[self._i - 1]

    def fetchall(self) -> list[Baris]:
        sisa = self._baris[self._i:]
        self._i = len(self._baris)
        return sisa

    def __iter__(self):
        return iter(self.fetchall())


def _param(v):
    if isinstance(v, bool):
        return int(v)
    if isinstance(v, (bytes, bytearray, memoryview)):
        raise TypeError("BLOB tidak dikirim ke D1; simpan file di R2 (app/lampiran.py)")
    return v


class KoneksiD1:
    def execute(self, sql: str, params=()) -> Kursor:
        badan = json.dumps({"sql": sql, "params": [_param(p) for p in params]}).encode()
        req = urllib.request.Request(f"{_url()}/query", data=badan, method="POST",
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                hasil = json.load(r)
        except urllib.error.HTTPError as e:
            try:
                pesan = json.load(e).get("error", str(e))
            except Exception:
                pesan = str(e)
            if "UNIQUE constraint" in pesan or "FOREIGN KEY constraint" in pesan or "NOT NULL constraint" in pesan:
                raise sqlite3.IntegrityError(pesan) from None
            raise sqlite3.DatabaseError(pesan) from None
        except urllib.error.URLError as e:
            raise sqlite3.OperationalError(f"D1 tidak bisa dihubungi: {e.reason}") from None
        kolom = hasil.get("columns") or []
        meta = hasil.get("meta") or {}
        return Kursor([Baris(kolom, b) for b in hasil.get("rows") or []],
                      meta.get("last_row_id"), int(meta.get("changes") or 0))

    def executescript(self, sql: str):
        raise NotImplementedError("Skema D1 dijalankan lewat migrasi CLI Cloudflare, bukan dari aplikasi")

    def commit(self) -> None:  # setiap pernyataan sudah tersimpan
        pass

    def close(self) -> None:
        pass
