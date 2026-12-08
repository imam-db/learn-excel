# Belajar Excel 365 (nama kerja)

Platform belajar Excel 365 berbahasa Indonesia: pelajaran singkat, kasus kerja Indonesia, dan latihan yang dinilai otomatis.

Status: **web MVP berjalan lokal, siap deploy ke Cloudflare** (belum dideploy; lihat [docs/specs/cloudflare.md](docs/specs/cloudflare.md)). Belum ada login: progres disimpan anonim per browser ([ADR 0010](docs/adr/0010-akun-email-ditunda-progres-anonim.md)). Semua 12 pelajaran MVP tersedia dalam format kartu interaktif: modul Fondasi 365 (Table & structured references, XLOOKUP, IFS & SWITCH, TEXTJOIN & CONCAT), Dynamic arrays (Spill & operator #, FILTER, SORT & SORTBY, UNIQUE, SEQUENCE), dan Migrasi ke 365 (VLOOKUP → XLOOKUP, Rumus CSE → dynamic array, SUMIFS + UNIQUE vs PivotTable).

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

Produksi: Cloudflare Containers (image [Dockerfile](Dockerfile)) + D1 + R2, dengan Worker di [cloudflare/worker.ts](cloudflare/worker.ts) dan konfigurasi [cloudflare.config.ts](cloudflare.config.ts). Langkah lengkap: [docs/specs/cloudflare.md](docs/specs/cloudflare.md). Opsi VPS ([docker-compose.yml](docker-compose.yml) + Caddy, [.env.contoh](.env.contoh)) tetap tersedia: [docs/specs/deploy.md](docs/specs/deploy.md). Cek tipe Worker: `npm install` lalu `npm run types && npm run cek`.

## Struktur

- `app/`: aplikasi web (FastAPI + Jinja2 + SQLite)
- `grader/`: penilai jawaban `.xlsx` (bisa juga dipakai lewat `python -m grader <kunci.yaml> <jawaban.xlsx>`)
- `content/`: kurikulum, pelajaran (`kartu.yaml` + soal + kunci, per bahasa di `en/`/`id/`), referensi fungsi
- `scripts/`: pembuat file soal
- `prototype/`: prototipe awal satu file (dibekukan)
- `tests/`: tes

## Dokumen

- Rencana produk: [docs/rencana-produk.md](docs/rencana-produk.md)
- Spesifikasi MVP: [docs/specs/mvp.md](docs/specs/mvp.md)
- Roadmap: [docs/roadmap.md](docs/roadmap.md)
- Keputusan (ADR): [docs/adr/](docs/adr/README.md)
- Perubahan: [CHANGELOG.md](CHANGELOG.md)
