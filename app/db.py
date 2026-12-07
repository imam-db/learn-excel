"""Akses SQLite sederhana (lihat ADR 0004)."""
from __future__ import annotations

import json
import os
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path

AKAR = Path(__file__).resolve().parent.parent

SKEMA = """
create table if not exists pengguna(
  id integer primary key,
  email text unique not null,
  dibuat integer not null
);
create table if not exists token_terpakai(
  jti text primary key,
  waktu integer not null
);
create table if not exists percobaan(
  id integer primary key,
  pengguna_id integer references pengguna(id),
  pelajaran text not null,
  skor text not null,
  lulus_semua integer not null,
  detail text not null,
  waktu integer not null
);
create table if not exists soal_lulus(
  pengguna_id integer not null references pengguna(id),
  pelajaran text not null,
  lembar text not null,
  waktu integer not null,
  primary key (pengguna_id, pelajaran, lembar)
);
create table if not exists daftar_tunggu(
  email text primary key,
  waktu integer not null
);
create table if not exists peristiwa(
  id integer primary key,
  nama text not null,
  pengguna_id integer,
  data text,
  waktu integer not null
);
create index if not exists idx_peristiwa_nama on peristiwa(nama);
create table if not exists kartu_progres(
  pengguna_id integer not null references pengguna(id),
  pelajaran text not null,
  sampai integer not null,
  waktu integer not null,
  primary key (pengguna_id, pelajaran)
);
create table if not exists laporan(
  id integer primary key,
  pengguna_id integer references pengguna(id),
  email text,
  pelajaran text not null,
  komentar text not null,
  ringkasan text,
  hasil text,
  aplikasi text,
  file blob,
  waktu integer not null
);
"""


def db_path() -> Path:
    return Path(os.environ.get("APP_DB", AKAR / "data" / "app.db"))


@contextmanager
def db():
    conn = sqlite3.connect(db_path(), timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("pragma foreign_keys = on")
    conn.execute("pragma busy_timeout = 10000")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init() -> None:
    db_path().parent.mkdir(parents=True, exist_ok=True)
    with db() as c:
        c.execute("pragma journal_mode = wal")  # pembaca tidak menunggu penulis
        c.executescript(SKEMA)


def catat(c, nama: str, pengguna_id: int | None = None, **data) -> None:
    """Catat peristiwa analitik."""
    c.execute(
        "insert into peristiwa(nama, pengguna_id, data, waktu) values (?,?,?,?)",
        (nama, pengguna_id, json.dumps(data, ensure_ascii=False) if data else None, int(time.time())),
    )
