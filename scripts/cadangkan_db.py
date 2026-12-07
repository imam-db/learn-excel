"""Cadangkan database SQLite dengan aman saat aplikasi berjalan (API backup sqlite3, aman untuk mode WAL).

    python scripts/cadangkan_db.py [tujuan.db]

Sumber: APP_DB (bawaan data/app.db). Tujuan bawaan: cadangan/app-<waktu UTC>.db.
Di Docker Compose:
    docker compose exec app python scripts/cadangkan_db.py /data/cadangan/app.db
lalu salin file itu keluar server (lihat docs/specs/deploy.md).
"""
import os
import sqlite3
import sys
import time
from pathlib import Path

AKAR = Path(__file__).resolve().parent.parent


def cadangkan(sumber: Path, tujuan: Path) -> Path:
    tujuan.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(sumber) as src, sqlite3.connect(tujuan) as dst:
        src.backup(dst)
    with sqlite3.connect(tujuan) as cek:
        hasil = cek.execute("pragma integrity_check").fetchone()[0]
    if hasil != "ok":
        raise SystemExit(f"Cadangan rusak: {hasil}")
    return tujuan


if __name__ == "__main__":
    sumber = Path(os.environ.get("APP_DB", AKAR / "data" / "app.db"))
    tujuan = Path(sys.argv[1]) if len(sys.argv) > 1 else AKAR / "cadangan" / time.strftime("app-%Y%m%d-%H%M%S.db", time.gmtime())
    print("dicadangkan ke", cadangkan(sumber, tujuan))
