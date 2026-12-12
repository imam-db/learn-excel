"""Memuat konten dari folder content/ (kurikulum, pelajaran, referensi)."""
from __future__ import annotations

import copy
from functools import lru_cache
from pathlib import Path

import markdown
import yaml

from grader import muat_kunci
from grader.tanggal import seri_baris

from . import i18n

KONTEN = Path(__file__).resolve().parent.parent / "content"
BERKAS_PELAJARAN = ("kartu.yaml", "soal.xlsx", "kunci.yaml")
# Konten tiap pelajaran ada di subfolder per bahasa (<folder pelajaran>/en/, /id/; docs/specs/i18n.md).
# Bila bahasa halaman belum punya konten, dipakai bahasa pertama yang ada menurut urutan ini.
URUTAN_CADANGAN = ("en", "id")


def urutan_bahasa(bahasa: str) -> tuple[str, ...]:
    return (bahasa, *[b for b in URUTAN_CADANGAN if b != bahasa])


def _teks(nilai, bahasa: str):
    """`judul`/`ringkas` di kurikulum boleh string (sama di semua bahasa) atau peta per bahasa."""
    if not isinstance(nilai, dict):
        return nilai
    return next((nilai[b] for b in urutan_bahasa(bahasa) if nilai.get(b)), "")


@lru_cache
def _dasar() -> list[dict]:
    """Kurikulum mentah plus bahasa konten yang tersedia per pelajaran (tidak bergantung bahasa halaman)."""
    data = yaml.safe_load((KONTEN / "kurikulum.yaml").read_text(encoding="utf-8"))
    for nomor, m in enumerate(data["modul"], start=1):
        m["jalur"] = (nomor - 1) % 3 + 1  # warna jalur di peta (DESIGN.md): 1 vermilion, 2 teal, 3 kuning
        m.setdefault("id", m["slug"])
        m.setdefault("alias", [])
        for p in m["pelajaran"]:
            # kunci progres: tetap walau slug URL modul atau pelajaran berganti (ADR 0013)
            p["id"] = f"{m['id']}/{p.get('id', p['slug'])}"
            p.setdefault("alias", [])
            p["modul"] = m["slug"]
            p["jalur"] = m["jalur"]
            folder = KONTEN / m.get("folder", "") / p["folder"] if p.get("folder") else None
            p["bahasa_konten"] = tuple(
                b for b in URUTAN_CADANGAN
                if folder and all((folder / b / f).is_file() for f in BERKAS_PELAJARAN)
            )
            p["tersedia"] = bool(p["bahasa_konten"])
            # jumlah soal sama di semua bahasa (tests/test_kartu.py)
            p["jumlah_soal"] = (len(muat_kunci(folder / p["bahasa_konten"][0] / "kunci.yaml")["soal"])
                                if p["tersedia"] else 0)
            p["_folder"] = folder
    return data["modul"]


@lru_cache
def _kurikulum(bahasa: str) -> list[dict]:
    modul = copy.deepcopy(_dasar())
    for m in modul:
        m["judul"], m["ringkas"] = _teks(m.get("judul"), bahasa), _teks(m.get("ringkas"), bahasa)
        for p in m["pelajaran"]:
            p["judul"] = _teks(p.get("judul"), bahasa)
            # bahasa konten yang ditampilkan untuk bahasa halaman ini, dan foldernya
            p["bahasa"] = next((b for b in urutan_bahasa(bahasa) if b in p["bahasa_konten"]), None)
            p["folder_konten"] = p["_folder"] / p["bahasa"] if p["bahasa"] else None
    return modul


def kurikulum(bahasa: str | None = None) -> list[dict]:
    return _kurikulum(bahasa or i18n.bahasa())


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
    """Pelajaran dari slug URL, ID tetap (bagian setelah "/" di p["id"]), atau slug lama (alias)."""
    m = cari_modul(modul)
    if not m:
        return None
    return next((p for p in m["pelajaran"]
                 if slug == p["slug"] or slug == p["id"].split("/", 1)[1] or slug in p["alias"]), None)


def slug_pelajaran(modul: str, slug: str) -> str:
    """Slug URL terkini untuk slug pelajaran lama/ID; tidak dikenal -> apa adanya."""
    p = cari_pelajaran(modul, slug)
    return p["slug"] if p else slug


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
    """Isi pelajaran dalam bahasa halaman, atau bahasa cadangan bila belum ada (lihat p["bahasa"])."""
    p = cari_pelajaran(modul, slug)
    return _isi_pelajaran(p["modul"], p["slug"], i18n.bahasa()) if p else None


@lru_cache
def _isi_pelajaran(modul: str, slug: str, bahasa: str) -> dict | None:
    p = cari_pelajaran(modul, slug)
    if not p or not p["tersedia"]:
        return None
    meta = yaml.safe_load((p["folder_konten"] / "kartu.yaml").read_text(encoding="utf-8"))
    pasangan = [_siapkan_kartu(k) for k in meta["kartu"]]
    kunci = muat_kunci(p["folder_konten"] / "kunci.yaml")
    return {
        **p,
        "meta": meta,
        "kartu": [a for a, _ in pasangan],
        # tanggal/jam dikirim sebagai nomor seri Excel; `format` mengatur tampilannya (ADR 0015)
        "kartu_json": {"data": seri_baris(meta["data"], meta.get("format"), lewati_judul=True), "format": meta.get("format") or {},
                       "tabel": meta.get("tabel"), "kartu": [b for _, b in pasangan]},
        "jumlah_kartu": len(pasangan),
        "kunci": kunci,
        "jumlah_soal": len(kunci["soal"]),
    }


def modul_dari(pelajaran_id: str) -> dict | None:
    return next((m for m in kurikulum() if any(p["id"] == pelajaran_id for p in m["pelajaran"])), None)


def bahasa_referensi(bahasa: str | None = None) -> str:
    """Bahasa referensi fungsi yang ditampilkan untuk bahasa halaman (content/referensi/<bahasa>/fungsi.yaml)."""
    tersedia = [b for b in urutan_bahasa(bahasa or i18n.bahasa()) if (KONTEN / "referensi" / b / "fungsi.yaml").is_file()]
    return tersedia[0]


def referensi(bahasa: str | None = None) -> list[dict]:
    return _referensi(bahasa_referensi(bahasa))


@lru_cache
def _referensi(bahasa: str) -> list[dict]:
    data = yaml.safe_load((KONTEN / "referensi" / bahasa / "fungsi.yaml").read_text(encoding="utf-8"))
    return sorted(data["fungsi"], key=lambda f: f["nama"])


def cari_fungsi(nama: str) -> dict | None:
    nama = nama.upper()
    return next((f for f in referensi() if f["nama"] == nama), None)


def kategori_referensi() -> list[tuple[str, list[dict]]]:
    """Kategori dalam urutan kemunculannya di fungsi.yaml; fungsi di dalamnya urut abjad."""
    data = yaml.safe_load((KONTEN / "referensi" / bahasa_referensi() / "fungsi.yaml").read_text(encoding="utf-8"))
    urutan: dict[str, list[dict]] = {f["kategori"]: [] for f in data["fungsi"]}
    for f in referensi():
        urutan[f["kategori"]].append(f)
    return list(urutan.items())
