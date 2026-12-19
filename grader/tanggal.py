"""Tanggal dan jam sebagai nomor seri Excel (ADR 0015).

Dipakai bersama oleh penilai, pemuat konten (app/konten.py), pembuat soal (scripts/soal_umum.py), dan tes.
Nomor seri mengikuti sistem 1900 Excel (lewat openpyxl, termasuk 29-2-1900 fiktif); jam = pecahan hari.
"""
from __future__ import annotations

import re
from datetime import date, datetime, time

from openpyxl.utils.datetime import from_excel, to_excel

FORMAT = ("tanggal", "jam", "tanggal_jam")
# Format sel Excel per bahasa (kode format disimpan di file dalam bentuk bahasa Inggris; Excel menampilkannya
# sesuai regional pengguna). Sama dengan tampilan lembar latihan di mesin-rumus.js.
NUMBER_FORMAT = {
    "id": {"tanggal": "dd/mm/yyyy", "jam": "hh:mm", "tanggal_jam": "dd/mm/yyyy hh:mm", "desimal": "0.00", "persen": "0.0%"},
    "en": {"tanggal": "dd-mmm-yyyy", "jam": "hh:mm", "tanggal_jam": "dd-mmm-yyyy hh:mm", "desimal": "0.00", "persen": "0.0%"},
}
# "persen" juga bukan tanggal: tampilan kolom tarif/diskon (0,075 -> 7.5%).
# "desimal" bukan tanggal/jam: hanya format sel jawaban (mis. jam kerja 9,25), supaya Excel tidak otomatis
# menampilkan (keluar-masuk)*24 sebagai jam. Nilainya angka biasa di kunci.
_ISO = re.compile(r"^\s*(?:(\d{4})-(\d{1,2})-(\d{1,2}))?(?:[ T]?(\d{1,2}):(\d{2})(?::(\d{2}))?)?\s*$")


def ke_seri(v):
    """date/datetime/time → nomor seri; nilai lain dikembalikan apa adanya."""
    if isinstance(v, (datetime, date, time)):
        return float(to_excel(v))
    return v


def dari_teks(t: str) -> float | None:
    """Teks ISO '2026-01-15', '08:30', atau '2026-01-15 08:30' → nomor seri; None bila bukan."""
    m = _ISO.match(str(t))
    if not m or not (m[1] or m[4]):
        return None
    try:
        tgl = date(int(m[1]), int(m[2]), int(m[3])) if m[1] else None
        jam = time(int(m[4]), int(m[5]), int(m[6] or 0)) if m[4] else None
    except ValueError:
        return None
    if tgl and jam:
        return ke_seri(datetime.combine(tgl, jam))
    return ke_seri(tgl or jam)


def nilai_python(seri: float, fmt: str):
    """Nomor seri → date/time/datetime, untuk ditulis openpyxl sebagai sel bertanggal."""
    if fmt == "jam":
        detik = round((seri - int(seri)) * 86400) % 86400
        return time(detik // 3600, detik // 60 % 60, detik % 60)
    dt = from_excel(round(seri * 86400) / 86400)
    return dt.date() if fmt == "tanggal" else dt


def ke_iso(v) -> str:
    """date/time/datetime → teks ISO untuk kunci.yaml (jam tanpa detik bila nol)."""
    if isinstance(v, datetime):
        return v.strftime("%Y-%m-%d %H:%M" + (":%S" if v.second else ""))
    if isinstance(v, date):
        return v.isoformat()
    if isinstance(v, time):
        return v.strftime("%H:%M" + (":%S" if v.second else ""))
    raise TypeError(f"bukan tanggal/jam: {v!r}")


def _kolom(k) -> int:
    """Kolom 'B' atau 2 (1-based) → indeks 0-based."""
    if isinstance(k, int) or str(k).isdigit():
        return int(k) - 1
    n = 0
    for ch in str(k).upper():
        n = n * 26 + ord(ch) - 64
    return n - 1


def seri_baris(baris: list[list], format_kolom: dict | None, lewati_judul: bool = False) -> list[list]:
    """Ubah nilai tanggal/jam di tabel ke nomor seri. Kolom berformat juga menerima teks ISO ('08:30')."""
    fk = {_kolom(k): f for k, f in (format_kolom or {}).items()}
    hasil = []
    for i, row in enumerate(baris):
        out = []
        for j, v in enumerate(row):
            if lewati_judul and i == 0:
                out.append(v)
            elif isinstance(v, (datetime, date, time)):
                out.append(ke_seri(v))
            elif j in fk and isinstance(v, str) and (s := dari_teks(v)) is not None:
                out.append(s)
            else:
                out.append(v)
        hasil.append(out)
    return hasil
