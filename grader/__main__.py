"""Nilai file jawaban dari baris perintah.

    python -m grader content/modul-dynamic-arrays/02-filter/kunci.yaml jawaban.xlsx
"""
import argparse
import json
import sys
from pathlib import Path

from .penilai import FileDitolak, muat_kunci, nilai


def main() -> int:
    ap = argparse.ArgumentParser(prog="python -m grader", description="Nilai jawaban latihan .xlsx")
    ap.add_argument("kunci", help="path kunci.yaml")
    ap.add_argument("jawaban", help="path file .xlsx jawaban")
    a = ap.parse_args()
    try:
        hasil = nilai(Path(a.jawaban).read_bytes(), muat_kunci(a.kunci))
    except FileDitolak as e:
        hasil = {"ditolak": True, "pesan": str(e)}
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(hasil, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
