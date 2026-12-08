"""Akses database (ADR 0004, 0009).

Dua penggerak, dipilih dengan DB_DRIVER:
- "sqlite" (bawaan): file SQLite di APP_DB, untuk dev lokal, tes, dan VPS.
- "d1": Cloudflare D1 lewat Worker "Gudang" (app/d1.py), untuk produksi di Cloudflare Containers.

Setiap pernyataan dianggap langsung tersimpan. D1 tidak punya transaksi interaktif, jadi kode
tidak boleh bergantung pada rollback banyak pernyataan (docs/specs/cloudflare.md).
"""
from __future__ import annotations

import json
import os
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path

AKAR = Path(__file__).resolve().parent.parent
MIGRASI = AKAR / "migrations"


def penggerak() -> str:
    return os.environ.get("DB_DRIVER", "sqlite").strip().lower() or "sqlite"


def db_path() -> Path:
    return Path(os.environ.get("APP_DB", AKAR / "data" / "app.db"))


@contextmanager
def db():
    if penggerak() == "d1":
        from .d1 import KoneksiD1
        yield KoneksiD1()
        return
    conn = sqlite3.connect(db_path(), timeout=10, isolation_level=None)  # autocommit, sama seperti D1
    conn.row_factory = sqlite3.Row
    conn.execute("pragma foreign_keys = on")
    conn.execute("pragma busy_timeout = 10000")
    try:
        yield conn
    finally:
        conn.close()


def berkas_migrasi() -> list[Path]:
    return sorted(MIGRASI.glob("[0-9][0-9][0-9][0-9]_*.sql"))


def init() -> None:
    """SQLite: terapkan migrasi yang belum jalan. D1: migrasi dijalankan lewat CLI Cloudflare saat deploy."""
    if penggerak() == "d1":
        return
    db_path().parent.mkdir(parents=True, exist_ok=True)
    with db() as c:
        c.execute("pragma journal_mode = wal")  # pembaca tidak menunggu penulis
        _tingkatkan_db_lama(c)
        c.execute("create table if not exists _migrasi(nama text primary key, waktu integer not null)")
        sudah = {r[0] for r in c.execute("select nama from _migrasi")}
        for f in berkas_migrasi():
            if f.name not in sudah:
                c.executescript(f.read_text(encoding="utf-8"))
                c.execute("insert into _migrasi values (?,?)", (f.name, int(time.time())))


def _tingkatkan_db_lama(c) -> None:
    """Database lokal dari sebelum ADR 0009/0010: email wajib dan lampiran berupa BLOB."""
    kolom = {r["name"]: r for r in c.execute("pragma table_info(pengguna)")}
    if kolom and kolom["email"]["notnull"]:
        c.executescript("""
            pragma foreign_keys = off;
            begin;
            create table pengguna_baru(id integer primary key, email text unique, dibuat integer not null);
            insert into pengguna_baru select id, email, dibuat from pengguna;
            drop table pengguna;
            alter table pengguna_baru rename to pengguna;
            commit;
            pragma foreign_keys = on;
        """)
    kolom = {r["name"] for r in c.execute("pragma table_info(laporan)")}
    if kolom and "file_kunci" not in kolom:
        c.execute("alter table laporan add column file_kunci text")


def catat(c, nama: str, pengguna_id: int | None = None, **data) -> None:
    """Catat peristiwa analitik."""
    c.execute(
        "insert into peristiwa(nama, pengguna_id, data, waktu) values (?,?,?,?)",
        (nama, pengguna_id, json.dumps(data, ensure_ascii=False) if data else None, int(time.time())),
    )
