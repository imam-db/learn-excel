# 0013. Slug URL pelajaran terpisah dari kunci progres

- Status: Diterima
- Tanggal: 2026-12-08

## Konteks

ID pelajaran (`<id modul>/<slug pelajaran>`, mis. `migrasi-365/vlookup-ke-xlookup`) dipakai sebagai kunci progres di tabel `soal_lulus`, `kartu_progres`, dan lainnya. ID ini juga dipakai sebagai kunci `localStorage` progres kartu di browser dan dikirim ke `/api/progres-kartu`. Untuk modul, slug URL sudah dipisahkan dari ID (field `id` dan `alias` di `content/kurikulum.yaml`), sehingga slug modul bisa berganti ke bahasa Inggris tanpa memutus progres.

Setelah bahasa Inggris menjadi bahasa sumber dan bawaan ([ADR 0011](0011-bahasa-sumber-inggris-terjemahan-indonesia.md)), dua slug pelajaran di modul Migrating to 365 masih berbahasa Indonesia: `vlookup-ke-xlookup` dan `cse-ke-dynamic-array`. Kalau slug pelajaran diganti begitu saja, ID pelajaran ikut berubah dan progres pengguna yang ada tidak terbaca lagi.

## Keputusan

Pelajaran mengikuti pola yang sama dengan modul:

- `id` pelajaran (opsional, bawaannya sama dengan `slug`) menjadi bagian kunci progres dan tidak pernah diubah. Bila slug berganti, `id` lama ditulis eksplisit.
- `slug` pelajaran dipakai di URL dan boleh berganti. Slug lama dicatat di `alias`.
- URL dengan slug lama, atau dengan ID, dialihkan 301 ke URL kanonis. URL sebelum i18n (`/belajar/...`) dialihkan langsung ke slug terbaru dalam sekali pengalihan.

Slug yang diganti: `vlookup-ke-xlookup` menjadi `vlookup-to-xlookup`, dan `cse-ke-dynamic-array` menjadi `cse-to-dynamic-arrays`. Folder konten tidak diubah.

## Pilihan lain yang ditimbang

- **Ganti slug dan migrasikan data progres** (UPDATE di D1): kunci di `localStorage` browser pengguna tidak ikut berubah, dan setiap penggantian slug berikutnya butuh migrasi lagi. Ditolak.
- **Biarkan slug berbahasa Indonesia**: URL versi Inggris tetap memuat kata Indonesia. Ditolak, karena bertentangan dengan arah ADR 0011.
- **Slug per bahasa** (URL Indonesia memakai slug Indonesia): routing jadi dua kali lipat dan tautan ganti bahasa harus memetakan slug. Ditolak; spesifikasi i18n sudah memutuskan segmen jalur berbahasa Inggris di semua bahasa.

## Akibat

- Progres pengguna yang ada tetap terbaca karena ID pelajaran tidak berubah.
- ID pelajaran dan slug URL bisa berbeda. Kode yang butuh kunci progres harus memakai `p["id"]`, bukan `p["slug"]`.
- Slug lama tidak boleh dipakai ulang untuk pelajaran lain di modul yang sama, karena masih dialihkan.
