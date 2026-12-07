"""Pembatas laju sederhana di memori (satu proses; lihat docs/specs/deploy.md).

Cukup untuk satu kontainer dengan satu worker. Bila nanti berjalan di beberapa proses/server,
ganti dengan penyimpanan bersama (mis. tabel SQLite atau Redis).
"""
from __future__ import annotations

import time
from collections import defaultdict, deque


class Pembatas:
    def __init__(self) -> None:
        self._jejak: dict[str, deque[float]] = defaultdict(deque)
        self._bersih_terakhir = time.monotonic()

    def boleh(self, kunci: str, batas: int, jendela: float) -> bool:
        """True bila `kunci` belum melewati `batas` kejadian dalam `jendela` detik terakhir (lalu dicatat)."""
        now = time.monotonic()
        self._bersihkan(now)
        q = self._jejak[kunci]
        while q and now - q[0] > jendela:
            q.popleft()
        if len(q) >= batas:
            return False
        q.append(now)
        return True

    def _bersihkan(self, now: float, tiap: float = 600, umur: float = 3600) -> None:
        """Buang kunci yang lama tidak dipakai supaya memori tidak terus bertambah."""
        if now - self._bersih_terakhir < tiap:
            return
        self._bersih_terakhir = now
        for k in [k for k, q in self._jejak.items() if not q or now - q[-1] > umur]:
            del self._jejak[k]
