# Architecture Decision Records (ADR)

Catatan **kenapa** keputusan besar diambil. ADR yang sudah diterima tidak diubah isinya; bila keputusan berubah, tulis ADR baru dan tandai yang lama "Digantikan oleh NNNN". Gunakan [templat.md](templat.md).

| No. | Judul | Status | Tanggal |
| --- | --- | --- | --- |
| [0001](0001-fokus-excel-365-bahasa-indonesia.md) | Fokus khusus Excel 365, berbahasa Indonesia, berbasis latihan | Digantikan oleh 0011 | 2026-12-05 |
| [0002](0002-penilaian-mvp-lewat-unggah-xlsx.md) | Penilaian latihan MVP lewat unggah file .xlsx | Diterima | 2026-12-05 |
| [0003](0003-penilai-python-openpyxl.md) | Penilai ditulis dengan Python + openpyxl | Diterima | 2026-12-05 |
| [0004](0004-web-fastapi-jinja-sqlite.md) | Web MVP memakai FastAPI + Jinja2 + SQLite dalam satu layanan Python | Diterima | 2026-12-05 |
| [0005](0005-pelajaran-format-kartu-interaktif.md) | Pelajaran memakai format kartu interaktif beranimasi | Diterima | 2026-12-05 |
| [0006](0006-hosting-satu-kontainer-dengan-disk.md) | Produksi berjalan sebagai satu kontainer dengan disk persisten, bukan serverless | Digantikan oleh 0009 | 2026-12-07 |
| [0007](0007-file-jawaban-disimpan-hanya-saat-dilaporkan.md) | File jawaban disimpan hanya bila pengguna melaporkan nilai salah | Diterima | 2026-12-07 |
| [0008](0008-identitas-visual-peta-jalur-komuter.md) | Identitas visual "Peta Jalur Komuter" dengan font Overpass yang di-host sendiri | Diterima | 2026-12-07 |
| [0009](0009-produksi-di-cloudflare-containers-d1.md) | Produksi di Cloudflare: Containers + D1 + R2 (menggantikan 0006) | Diterima | 2026-12-07 |
| [0010](0010-akun-email-ditunda-progres-anonim.md) | Akun email ditunda; progres disimpan anonim per browser | Diterima | 2026-12-07 |
| [0011](0011-bahasa-sumber-inggris-terjemahan-indonesia.md) | Bahasa Inggris jadi bahasa sumber, bahasa Indonesia jadi terjemahan (menggantikan 0001) | Diterima | 2026-12-08 |
| [0012](0012-kunci-progres-soal-menurut-urutan.md) | Kunci progres soal menurut urutan, bukan nama lembar | Diterima | 2026-12-08 |
| [0013](0013-slug-pelajaran-terpisah-dari-kunci-progres.md) | Slug URL pelajaran terpisah dari kunci progres | Diterima | 2026-12-08 |
| [0014](0014-umpan-balik-sebagai-peristiwa.md) | Umpan balik pelajaran disimpan sebagai peristiwa, tanpa analitik pihak ketiga | Diterima | 2026-12-09 |
| [0015](0015-tanggal-sebagai-nomor-seri-excel.md) | Tanggal disimpan sebagai nomor seri Excel; tampilan diatur terpisah | Diterima | 2026-12-11 |
| [0016](0016-pindah-perangkat-dengan-kode-sekali-pakai.md) | Pindah perangkat dengan kode sekali pakai, progres digabungkan, tanpa tabel baru | Diterima | 2026-12-19 |
