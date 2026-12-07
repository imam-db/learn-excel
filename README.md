# Belajar Excel 365 (nama kerja)

Platform belajar Excel 365 berbahasa Indonesia: pelajaran singkat, kasus kerja Indonesia, dan latihan yang dinilai otomatis.

Status: **web MVP berjalan lokal, siap deploy** (belum dideploy; lihat [docs/specs/deploy.md](docs/specs/deploy.md)). Semua 12 pelajaran MVP tersedia dalam format kartu interaktif: modul Fondasi 365 (Table & structured references, XLOOKUP, IFS & SWITCH, TEXTJOIN & CONCAT), Dynamic arrays (Spill & operator #, FILTER, SORT & SORTBY, UNIQUE, SEQUENCE), dan Migrasi ke 365 (VLOOKUP → XLOOKUP, Rumus CSE → dynamic array, SUMIFS + UNIQUE vs PivotTable).

## Menjalankan

```powershell
pip install -r requirements-dev.txt
```

```powershell
python -m uvicorn app.main:app --reload
```

Buka http://localhost:8000. Tanpa `APP_SECRET`, aplikasi berjalan dalam mode pengembangan: tautan masuk ditampilkan di halaman, tidak dikirim lewat email. Data tersimpan di `data/app.db`.

Tes semua (penilai, web, validasi kartu; validasi kartu butuh Node.js):

```powershell
python -m pytest
```

Produksi: image [Dockerfile](Dockerfile) + [docker-compose.yml](docker-compose.yml) (aplikasi + Caddy untuk HTTPS). Variabel lingkungan dan penjelasannya ada di [.env.contoh](.env.contoh); dengan `APP_ENV=produksi` aplikasi menolak start bila `APP_SECRET`, `APP_BASE_URL` (https), atau SMTP belum diisi. Langkah lengkap: [docs/specs/deploy.md](docs/specs/deploy.md).

## Struktur

- `app/`: aplikasi web (FastAPI + Jinja2 + SQLite)
- `grader/`: penilai jawaban `.xlsx` (bisa juga dipakai lewat `python -m grader <kunci.yaml> <jawaban.xlsx>`)
- `content/`: kurikulum, pelajaran (`kartu.yaml` + soal + kunci), referensi fungsi
- `scripts/`: pembuat file soal
- `prototype/`: prototipe awal satu file (dibekukan)
- `tests/`: tes

## Dokumen

- Rencana produk: [docs/rencana-produk.md](docs/rencana-produk.md)
- Spesifikasi MVP: [docs/specs/mvp.md](docs/specs/mvp.md)
- Roadmap: [docs/roadmap.md](docs/roadmap.md)
- Keputusan (ADR): [docs/adr/](docs/adr/README.md)
- Perubahan: [CHANGELOG.md](CHANGELOG.md)
