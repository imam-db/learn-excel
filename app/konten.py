"""Memuat konten dari folder content/ (kurikulum, pelajaran, referensi)."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import markdown
import yaml

from grader import muat_kunci

KONTEN = Path(__file__).resolve().parent.parent / "content"


@lru_cache
def kurikulum() -> list[dict]:
    data = yaml.safe_load((KONTEN / "kurikulum.yaml").read_text(encoding="utf-8"))
    for m in data["modul"]:
        for p in m["pelajaran"]:
            p["id"] = f"{m['slug']}/{p['slug']}"
            p["modul"] = m["slug"]
            folder = KONTEN / m.get("folder", "") / p.get("folder", "") if p.get("folder") else None
            p["_folder"] = folder
            p["tersedia"] = bool(
                folder and all((folder / f).is_file() for f in ("pelajaran.md", "soal.xlsx", "kunci.yaml"))
            )
            p["jumlah_soal"] = len(muat_kunci(folder / "kunci.yaml")["soal"]) if p["tersedia"] else 0
    return data["modul"]


def semua_pelajaran() -> list[dict]:
    return [p for m in kurikulum() for p in m["pelajaran"]]


def cari_pelajaran(modul: str, slug: str) -> dict | None:
    return next((p for p in semua_pelajaran() if p["modul"] == modul and p["slug"] == slug), None)


def _front_matter(teks: str) -> tuple[dict, str]:
    if teks.startswith("---"):
        _, fm, isi = teks.split("---", 2)
        return yaml.safe_load(fm) or {}, isi
    return {}, teks


@lru_cache
def isi_pelajaran(modul: str, slug: str) -> dict | None:
    p = cari_pelajaran(modul, slug)
    if not p or not p["tersedia"]:
        return None
    meta, md = _front_matter((p["_folder"] / "pelajaran.md").read_text(encoding="utf-8"))
    html = markdown.markdown(md, extensions=["tables", "fenced_code", "attr_list"])
    kunci = muat_kunci(p["_folder"] / "kunci.yaml")
    return {**p, "meta": meta, "html": html, "kunci": kunci, "jumlah_soal": len(kunci["soal"])}


def modul_dari(pelajaran_id: str) -> dict | None:
    return next((m for m in kurikulum() if any(p["id"] == pelajaran_id for p in m["pelajaran"])), None)


@lru_cache
def referensi() -> list[dict]:
    data = yaml.safe_load((KONTEN / "referensi" / "fungsi.yaml").read_text(encoding="utf-8"))
    return sorted(data["fungsi"], key=lambda f: f["nama"])


def cari_fungsi(nama: str) -> dict | None:
    nama = nama.upper()
    return next((f for f in referensi() if f["nama"] == nama), None)


def kategori_referensi() -> list[tuple[str, list[dict]]]:
    urutan: dict[str, list[dict]] = {}
    for f in referensi():
        urutan.setdefault(f["kategori"], []).append(f)
    return list(urutan.items())
