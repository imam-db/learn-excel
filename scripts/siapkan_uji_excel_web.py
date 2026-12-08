"""Siapkan folder uji Excel for the web: salinan soal.xlsx + daftar rumus yang diketik di Excel for the web.

    python scripts/siapkan_uji_excel_web.py

Hasil di uji-excel-web/ (diabaikan git):
- unggah/<nama>.xlsx : salinan soal.xlsx yang diunggah ke OneDrive lalu dibuka di Excel for the web;
- rencana.json        : per file, lembar → {sel: rumus} (pemisah koma, gaya en-US) + harapan nilai.
Setelah rumus diisi di Excel for the web, unduh file-file itu ke uji-excel-web/hasil/ lalu jalankan
scripts/rekam_excel365.py --dari-web uji-excel-web/hasil untuk membersihkan metadata dan menyalinnya
ke tests/data/excel-web/.
"""
import json
import shutil
import sys
from pathlib import Path

AKAR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AKAR / "scripts"))
from rekam_excel365 import KASUS_SALAH, rencana_benar  # noqa: E402

TUJUAN = AKAR / "uji-excel-web"


def main() -> None:
    if (TUJUAN / "unggah").exists():
        shutil.rmtree(TUJUAN / "unggah")
    (TUJUAN / "unggah").mkdir(parents=True)
    rencana = {}
    for nama, rel, isi in rencana_benar():
        rencana[nama] = {"pelajaran": rel, "semua_lulus": True, "isi": isi}
    for nama, rel, lembar, sel, cara, kode in KASUS_SALAH:
        if cara == "cse":  # Excel for the web tidak bisa membuat rumus CSE baru
            continue
        rencana[nama] = {"pelajaran": rel, "lembar": lembar, "kode": kode, "isi": {lembar: sel}}
    for nama, r in rencana.items():
        shutil.copy(AKAR / "content" / r["pelajaran"] / "id" / "soal.xlsx", TUJUAN / "unggah" / f"{nama}.xlsx")
    (TUJUAN / "rencana.json").write_text(json.dumps(rencana, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(rencana), "file di", TUJUAN / "unggah")


if __name__ == "__main__":
    main()
