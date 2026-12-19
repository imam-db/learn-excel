"""Membuat docs/uji-excel.md: daftar uji proyek di Excel 365 sungguhan.

Jalankan dari akar repo:
    python scripts/buat_daftar_uji.py          # tulis ulang docs/uji-excel.md
    python scripts/buat_daftar_uji.py --cek    # hanya periksa file itu masih sama

Rumus diambil dari RUMUS_PROYEK di tests/test_kartu.py (rumus yang sama yang diperiksa mesin terhadap
kunci.yaml), lalu rujukan selnya diberi awalan Data! supaya bisa ditempel langsung di lembar soal.
Hasil yang diharapkan diringkas dari kunci.yaml. Daftar pelajaran yang diuji ada di UJI; keluarkan
pelajaran dari daftar setelah pemilik mengujinya dan mencatat hasilnya di docs/roadmap.md.
tests/test_kartu.py memastikan file ini sama dengan keluaran skrip.
"""
import re
import sys
from pathlib import Path

import yaml

AKAR = Path(__file__).resolve().parent.parent
KONTEN = AKAR / "content"
TUJUAN = AKAR / "docs" / "uji-excel.md"
sys.path[:0] = [str(AKAR / "tests"), str(AKAR)]  # test_kartu mengimpor grader
from test_kartu import RUMUS_PROYEK  # noqa: E402

# Pelajaran yang proyeknya belum pernah diuji di Excel 365 sungguhan.
UJI = [
    "modul-rumus-lanjutan/01-let-lambda",
    "modul-fondasi-365/05-textsplit",
    "modul-dynamic-arrays/06-vstack",
    "modul-rumus-lanjutan/02-groupby",
    "modul-rumus-lanjutan/03-byrow",
    "modul-rumus-lanjutan/04-regex",
    "modul-tanggal-waktu/01-dasar",
    "modul-tanggal-waktu/02-eomonth",
    "modul-tanggal-waktu/03-workday",
    "modul-tanggal-waktu/04-jam",
    "modul-angka-keuangan/01-pembulatan",
    "modul-angka-keuangan/02-persen",
]

# Yang paling mungkin berbeda dengan Excel asli, per pelajaran.
PERHATIKAN = {
    "modul-rumus-lanjutan/01-let-lambda": [
        "Soal 3: coba juga cara kedua. Di Formulas > Name Manager > New, buat nama `Kelas` dengan Refers to "
        "berisi bagian `=LAMBDA(...)` dari rumus soal 3 (tanpa `(Data!C2:C11)` di ujungnya), lalu tulis "
        "`=Kelas(Data!C2:C11)` di A5. Penilai harus tetap meluluskannya.",
    ],
    "modul-fondasi-365/05-textsplit": [
        "Soal 2: nomor kartu harus tetap teks dengan nol di depan (mis. `0153`), bukan angka 153.",
    ],
    "modul-dynamic-arrays/06-vstack": [],
    "modul-rumus-lanjutan/04-regex": [
        "Soal 3: hasilnya teks, nol di depan harus tetap ada (081234567890), bukan angka.",
        r'Di luar soal (untuk mesin rumus): catat arah tumpahan `=REGEXEXTRACT(Data!B6;"INV-\d+";1)` (ke bawah atau ke samping) dan `=REGEXEXTRACT(Data!B2;"(\d{4})-(\d{4})";2)`; mesin saat ini: mode 1 ke bawah, mode 2 ke samping.',
    ],
    "modul-tanggal-waktu/01-dasar": [
        "Lembar Data: kolom C harus tampil sebagai tanggal (id `18/12/2025`, en `18-Dec-2025`), rata kanan.",
        "Soal 1 dan 2: hasil tampil sebagai tanggal di sel jawaban yang sudah diformat. Coba juga ubah format "
        "sel jawaban ke General/Umum (tampil angka 46039 dst.); penilai harus tetap meluluskannya.",
        "Soal 3: hasil harus tampil sebagai angka (3, -3, 0, …), bukan tanggal, karena sel jawaban sudah berformat angka.",
    ],
    "modul-tanggal-waktu/02-eomonth": [
        "Soal 1: L-03 (mulai 31/10/2025, 6 bulan) harus berakhir 29/04/2026, dan L-05 (31/01/2026, 2 bulan) 30/03/2026.",
        "Soal 3: hasil tumpah 12 baris, tampil sebagai tanggal (bukan angka 46054 dst.).",
        "Soal 4: coba juga versi LET; penilai harus meluluskannya (FILTER dan EDATE tetap ada di rumus).",
    ],
    "modul-angka-keuangan/02-persen": [
        "Soal 1: baris cabang baru harus menampilkan teks Baru/New, baris lain tetap persen (bukan semuanya Baru).",
        "Soal 1-3: sel jawaban berformat persen (0.0%).",
        "Soal 3: FILTER menumpahkan 4 cabang x 2 kolom.",
    ],
    "modul-angka-keuangan/01-pembulatan": [
        "Lembar Data: kolom Diskon tampil sebagai persen (7,5%), bukan 0,075.",
        "Soal 1 dan 4 (en): hasil harus tepat sampai sen; Soal 4 harus 2526.99 (bukan 2526.98) dan versi id 10.882.099.",
        "Soal 2: coba juga CEILING.MATH; penilai harus tetap meluluskannya.",
    ],
    "modul-tanggal-waktu/04-jam": [
        "Lembar Data: kolom Masuk/Keluar tampil sebagai jam (hh:mm), bukan pecahan.",
        "Soal 2-4: sel jawaban berformat 0.00; pastikan Excel tidak menampilkan hasil ×24 sebagai jam.",
        "Soal 4: GROUPBY menumpahkan 3 nama + baris Total.",
    ],
    "modul-tanggal-waktu/03-workday": [
        "Lembar Data: kolom E (daftar libur) hanya terisi E2:E6; E7:E9 kosong.",
        "Soal 3: cek file tersimpan dengan NETWORKDAYS.INTL (mungkin berawalan `_xlfn.`); penilai harus tetap mengenali fungsi wajibnya.",
        "Soal 4: hasil tumpah 2 baris (T-02, T-06).",
    ],
    "modul-rumus-lanjutan/03-byrow": [
        "Soal 2: `--` mengubah TRUE/FALSE menjadi 1/0. Cek hasilnya angka 0–4, bukan #VALUE!.",
    ],
    "modul-rumus-lanjutan/02-groupby": [
        "Label baris dan kolom total harus `Total`. Di Excel berbahasa Indonesia, cek apakah labelnya tetap `Total`.",
        "Soal 4: sel kiri atas hasil PIVOTBY (A5) harus kosong.",
        "Di file yang tersimpan, `SUM` tanpa kurung menjadi `_xleta.SUM`. Penilai sudah membuangnya; cek tidak ada "
        "pesan fungsi wajib yang hilang.",
    ],
}

SEL_REF = re.compile(r"(?<![A-Za-z0-9_.!$])(\$?[A-Z]{1,3}\$?\d+(?::\$?[A-Z]{1,3}\$?\d+)?)(?![A-Za-z0-9_(])")


def awalan_data(rumus: str) -> str:
    """Tambahkan Data! ke setiap rujukan sel di luar teks berkutip."""
    bagian = re.split(r'("[^"]*")', rumus)
    return "".join(b if b.startswith('"') else SEL_REF.sub(r"Data!\1", b) for b in bagian)


def kurikulum() -> dict[str, tuple[str, str, str]]:
    """folder pelajaran -> (slug modul, slug pelajaran, judul)."""
    data = yaml.safe_load((KONTEN / "kurikulum.yaml").read_text(encoding="utf-8"))
    hasil = {}
    for m in data["modul"]:
        for p in m["pelajaran"]:
            judul = p["judul"] if isinstance(p["judul"], str) else p["judul"]["id"]
            hasil[f"{m['folder']}/{p['folder']}"] = (m["slug"], p["slug"], judul)
    return hasil


def nilai_md(v) -> str:
    if v is None:
        return "(kosong)"
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    if isinstance(v, float):
        return f"{v:.4g}"
    return str(v)


def ringkas_hasil(hasil: list[list]) -> str:
    baris, kolom = len(hasil), len(hasil[0]) if hasil else 0
    pertama = ", ".join(nilai_md(v) for v in hasil[0]) if hasil else ""
    return f"{baris} × {kolom}; baris pertama: {pertama}"


def buat() -> str:
    kur = kurikulum()
    out = [
        "# Daftar uji proyek di Excel 365",
        "",
        "> Dibuat oleh `scripts/buat_daftar_uji.py` dari `RUMUS_PROYEK` (tests/test_kartu.py) dan `kunci.yaml`. "
        "Jangan diedit manual; jalankan ulang skripnya.",
        "",
        "Proyek di bawah ini sudah diperiksa mesin rumus situs, tetapi **belum pernah dikerjakan di Excel 365 sungguhan**. "
        "Penilai membaca nilai yang disimpan Excel, jadi perbedaan kecil (label, sel kosong, teks vs angka) baru terlihat di sini.",
        "",
        "## Cara menguji satu pelajaran",
        "",
        "1. Buka halaman pelajaran, unduh `soal.xlsx`, dan buka di Excel 365 (desktop atau web).",
        "2. Di setiap lembar soal, klik sel kuning **A5** lalu tempel rumusnya.",
        "3. Simpan (Ctrl+S) dan tutup filenya, supaya Excel menyimpan hasil hitungannya.",
        "4. Unggah file itu di halaman pelajaran yang sama. Semua soal harus lulus.",
        "5. Bila ada soal yang gagal, catat pesan dari situs dan apa yang tampil di Excel, lalu laporkan.",
        "",
        "Pemisah argumen mengikuti pengaturan wilayah Windows, bukan bahasa Excel: pakai rumus versi Inggris "
        "(pemisah `,`) bila Excel Anda memakai koma, dan versi Indonesia (pemisah `;`) bila memakai titik koma. "
        "File soal versi Indonesia diunduh dari halaman `/id/`, versi Inggris dari `/en/`.",
        "",
        "| Pelajaran | Halaman | Hasil uji |",
        "| --- | --- | --- |",
    ]
    for folder in UJI:
        mod, slug, judul = kur[folder]
        out.append(f"| {judul} | `/id/learn/{mod}/{slug}`, `/en/learn/{mod}/{slug}` | Belum diuji |")
    for folder in UJI:
        mod, slug, judul = kur[folder]
        out += ["", f"## {judul}", ""]
        for catatan in PERHATIKAN.get(folder, []):
            out.append(f"- Perhatikan: {catatan}")
        if PERHATIKAN.get(folder):
            out.append("")
        for bahasa, nama in (("id", "Indonesia"), ("en", "Inggris")):
            kunci = yaml.safe_load((KONTEN / folder / bahasa / "kunci.yaml").read_text(encoding="utf-8"))
            rumus = RUMUS_PROYEK[bahasa][folder]
            out += [f"### Versi {nama} (`/{bahasa}/learn/{mod}/{slug}`)", ""]
            for soal in kunci["soal"]:
                lembar = soal["lembar"]
                out += [
                    f"- **{lembar}**, sel {soal.get('sel', 'A5')}. Hasil: {ringkas_hasil(soal['hasil_diharapkan'])}",
                    "",
                    "  ```",
                    f"  {awalan_data(rumus[lembar])}",
                    "  ```",
                ]
            out.append("")
    return "\n".join(out).rstrip() + "\n"


if __name__ == "__main__":
    isi = buat()
    if "--cek" in sys.argv:  # dipakai tests/test_kartu.py
        sys.exit(0 if TUJUAN.read_text(encoding="utf-8") == isi else "docs/uji-excel.md usang: jalankan python scripts/buat_daftar_uji.py")
    TUJUAN.write_text(isi, encoding="utf-8")
    print(f"OK: {TUJUAN}")
