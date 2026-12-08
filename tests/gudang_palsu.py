"""Tiruan Worker "Gudang" untuk tes (kontrak di docs/specs/cloudflare.md).

D1 ditiru dengan file SQLite (memakai migrations/ seperti `d1 migrations apply`), R2 dengan dict di memori.
Dengan ini seluruh tes web bisa dijalankan dengan DB_DRIVER=d1 tanpa akun Cloudflare.
"""
from __future__ import annotations

import json
import re
import sqlite3
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

AKAR = Path(__file__).resolve().parent.parent
POLA_KUNCI = re.compile(r"^/laporan/[0-9]+\.xlsx$")


class GudangPalsu:
    def __init__(self, db_file: Path):
        self.db_file = Path(db_file)
        self.r2: dict[str, bytes] = {}
        self.kueri: list[str] = []
        k = sqlite3.connect(self.db_file)
        for f in sorted((AKAR / "migrations").glob("[0-9][0-9][0-9][0-9]_*.sql")):
            k.executescript(f.read_text(encoding="utf-8"))
        k.close()
        gudang = self

        class Penangan(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _jawab(self, kode: int, badan: bytes = b"", jenis: str = "application/json"):
                self.send_response(kode)
                self.send_header("Content-Type", jenis)
                self.send_header("Content-Length", str(len(badan)))
                self.end_headers()
                self.wfile.write(badan)

            def _badan(self) -> bytes:
                return self.rfile.read(int(self.headers.get("Content-Length") or 0))

            def do_POST(self):
                if self.path != "/query":
                    return self._jawab(404)
                q = json.loads(self._badan())
                gudang.kueri.append(q["sql"])
                k = sqlite3.connect(gudang.db_file, isolation_level=None)
                k.execute("pragma foreign_keys = on")  # D1 menegakkan foreign key
                try:
                    cur = k.execute(q["sql"], q.get("params") or [])
                    kolom = [d[0] for d in cur.description] if cur.description else []
                    rows = [list(r) for r in cur.fetchall()]
                    meta = {"last_row_id": cur.lastrowid, "changes": max(cur.rowcount, 0) if not kolom else 0}
                    self._jawab(200, json.dumps({"columns": kolom, "rows": rows, "meta": meta}).encode())
                except sqlite3.Error as e:
                    self._jawab(400, json.dumps({"error": str(e)}).encode())
                finally:
                    k.close()

            def _kunci(self):
                return self.path[1:] if POLA_KUNCI.match(self.path) else None

            def do_PUT(self):
                kunci = self._kunci()
                if not kunci:
                    return self._jawab(400, b'{"error":"kunci tidak sah"}')
                gudang.r2[kunci] = self._badan()
                self._jawab(204)

            def do_GET(self):
                kunci = self._kunci()
                if not kunci or kunci not in gudang.r2:
                    return self._jawab(404)
                self._jawab(200, gudang.r2[kunci], "application/octet-stream")

            def do_DELETE(self):
                kunci = self._kunci()
                if not kunci:
                    return self._jawab(400, b'{"error":"kunci tidak sah"}')
                gudang.r2.pop(kunci, None)
                self._jawab(204)

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Penangan)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def tutup(self):
        self.server.shutdown()
        self.server.server_close()
