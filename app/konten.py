"""Memuat konten dari folder content/ (kurikulum, pelajaran, referensi)."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import markdown
import yaml

from grader import muat_kunci

KONTEN = Path(__file__).resolve().parent.parent / "content"
# Bahasa yang kontennya (kartu, soal, referensi) sudah ada. Fase 1: konten masih hanya Indonesia;
# halaman /en/ menampilkannya dengan pemberitahuan (docs/specs/i18n.md).
BAHASA_KONTEN = ("id",)


@lru_cache
def kurikulum() -> list[dict]:
    data = yaml.safe_load((KONTEN / "kurikulum.yaml").read_text(encoding="utf-8"))
    for nomor, m in enumerate(data["modul"], start=1):
        m["jalur"] = (nomor - 1) % 3 + 1  # warna jalur di peta (DESIGN.md): 1 vermilion, 2 teal, 3 kuning
        m.setdefault("id", m["slug"])
        m.setdefault("alias", [])
        for p in m["pelajaran"]:
            p["id"] = f"{m['id']}/{p['slug']}"  # tetap walau slug URL modul berganti (kunci progres)
            p["modul"] = m["slug"]
            p["jalur"] = m["jalur"]
            folder = KONTEN / m.get("folder", "") / p.get("folder", "") if p.get("folder") else None
            p["_folder"] = folder
            p["tersedia"] = bool(
                folder and all((folder / f).is_file() for f in ("kartu.yaml", "soal.xlsx", "kunci.yaml"))
            )
            p["jumlah_soal"] = len(muat_kunci(folder / "kunci.yaml")["soal"]) if p["tersedia"] else 0
    return data["modul"]


def semua_pelajaran() -> list[dict]:
    return [p for m in kurikulum() for p in m["pelajaran"]]


def cari_modul(modul: str) -> dict | None:
    """Modul dari slug URL, ID tetap, atau slug lama (alias)."""
    return next((m for m in kurikulum() if modul == m["slug"] or modul == m["id"] or modul in m["alias"]), None)


def slug_modul(modul: str) -> str:
    """Slug URL terkini untuk slug lama/ID; tidak dikenal -> apa adanya."""
    m = cari_modul(modul)
    return m["slug"] if m else modul


def cari_pelajaran(modul: str, slug: str) -> dict | None:
    m = cari_modul(modul)
    return next((p for p in m["pelajaran"] if p["slug"] == slug), None) if m else None


JENIS_KARTU = {"teks", "langkah", "pilihan", "ketik", "susun"}


def _md(teks: str | None) -> str:
    return markdown.markdown(teks or "", extensions=["tables", "fenced_code"]) if teks else ""


def _md_baris(teks: str | None) -> str:
    """Markdown satu baris tanpa pembungkus <p>."""
    html = _md(str(teks) if teks is not None else "")
    if html.startswith("<p>") and html.endswith("</p>") and html.count("<p>") == 1:
        html = html[3:-4]
    return html


def _siapkan_kartu(k: dict) -> tuple[dict, dict]:
    """Kembalikan (kartu untuk template, data mesin untuk JavaScript)."""
    if k.get("jenis") not in JENIS_KARTU:
        raise ValueError(f"Jenis kartu tidak dikenal: {k.get('jenis')}")
    t = dict(k)
    t["isi_html"] = _md(k.get("isi"))
    t["tanya_html"] = _md(k.get("tanya"))
    t["penjelasan_html"] = _md(k.get("penjelasan"))
    t["langkah"] = [{**L, "teks_html": _md_baris(L.get("teks"))} for L in k.get("langkah", [])]
    t["pilihan"] = [{**o, "teks_html": _md_baris(o.get("teks")), "alasan_html": _md_baris(o.get("alasan"))}
                    for o in k.get("pilihan", [])]
    mesin = {
        "jenis": k["jenis"],
        "lembar": k.get("lembar"),
        "dasar": k.get("dasar") or "",
        "langkah": [{x: L[x] for x in ("sorot", "uji", "pilih_baris", "rumus", "dasar", "tambah_baris") if x in L} for L in k.get("langkah", [])],
        "pilihan": [{"benar": bool(o.get("benar")), "alasan_html": _md_baris(o.get("alasan"))} for o in k.get("pilihan", [])],
        "jawaban": k.get("jawaban"),
        "awal": k.get("awal"),
        "wajib_fungsi": k.get("wajib_fungsi", []),
        "urutan_bebas": bool(k.get("urutan_bebas")),
        "potongan": k.get("potongan", []),
        "petunjuk_html": [_md_baris(x) for x in k.get("petunjuk", [])],
    }
    return t, mesin


def isi_pelajaran(modul: str, slug: str) -> dict | None:
    p = cari_pelajaran(modul, slug)
    return _isi_pelajaran(p["modul"], p["slug"]) if p else None


@lru_cache
def _isi_pelajaran(modul: str, slug: str) -> dict | None:
    p = cari_pelajaran(modul, slug)
    if not p or not p["tersedia"]:
        return None
    meta = yaml.safe_load((p["_folder"] / "kartu.yaml").read_text(encoding="utf-8"))
    pasangan = [_siapkan_kartu(k) for k in meta["kartu"]]
    kunci = muat_kunci(p["_folder"] / "kunci.yaml")
    return {
        **p,
        "meta": meta,
        "kartu": [a for a, _ in pasangan],
        "kartu_json": {"data": meta["data"], "tabel": meta.get("tabel"), "kartu": [b for _, b in pasangan]},
        "jumlah_kartu": len(pasangan),
        "kunci": kunci,
        "jumlah_soal": len(kunci["soal"]),
    }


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
