# 0011. Bahasa Inggris jadi bahasa sumber, bahasa Indonesia jadi terjemahan (menggantikan 0001)

- Status: Diterima
- Tanggal: 2026-12-08

## Konteks

ADR 0001 menetapkan tiga hal: fokus Excel 365, bahasa utama Indonesia dengan kasus kerja Indonesia, dan belajar lewat latihan yang dinilai otomatis. Setelah 12 pelajaran ditulis langsung dalam bahasa Indonesia, pemilik proyek menilai kualitas bahasanya masih kurang. Pemilik ingin menulis materi dalam bahasa Inggris dulu, lalu menerjemahkannya sendiri ke bahasa Indonesia (dan mungkin ke bahasa lain nanti).

Kode saat ini mengasumsikan satu bahasa:
- teks tampilan ditulis langsung di template;
- pesan galat ditulis langsung di `mesin-rumus.js` dan `grader/`;
- satu `kartu.yaml`, satu `soal.xlsx`, dan satu `kunci.yaml` per pelajaran;
- URL berbahasa Indonesia (`/belajar/...`).

## Keputusan

1. **Fokus Excel 365 dan penilaian otomatis tetap**, sama seperti poin 1 dan 3 ADR 0001. Cara lama hanya muncul di modul migrasi.
2. **Bahasa Inggris menjadi bahasa sumber.** Teks tampilan dan konten pelajaran ditulis dulu dalam bahasa Inggris. Bahasa Indonesia menjadi terjemahan pertama dan tetap diperlakukan setara, bukan sekadar tambahan.
3. **Satu situs, bahasa ditentukan dari awalan URL:** `/en/...` dan `/id/...`. URL lama `/belajar/...` dialihkan permanen (301) ke `/id/...`.
4. **Teks tampilan memakai gettext (Babel).** String bahasa Inggris berada di kode, terjemahannya di `locales/<bahasa>/LC_MESSAGES/messages.po`.
5. **Konten disimpan per bahasa.** Tiap pelajaran punya `kartu.yaml`, `soal.xlsx`, dan `kunci.yaml` sendiri untuk setiap bahasa. Ketiganya dibuat dari skrip yang sama dengan pilihan bahasa. Kasus kerja boleh berbeda per bahasa: kasus global di versi Inggris, kasus Indonesia (rupiah, NIK, nama Indonesia) di versi Indonesia.
6. **ID pelajaran tidak bergantung bahasa**, supaya progres pengguna tetap tersimpan saat mereka berganti bahasa.
7. **Dokumen proyek dan komentar kode tetap berbahasa Indonesia** (aturan di CLAUDE.md tidak berubah).

Rincian teknis ada di [docs/specs/i18n.md](../specs/i18n.md).

## Pilihan lain yang ditimbang

- **Tetap hanya berbahasa Indonesia.**
  - Kelebihan: tidak ada pekerjaan migrasi, dan pembeda di pasar Indonesia tetap tajam.
  - Kekurangan: pemilik tidak puas dengan kualitas tulisannya, dan pasarnya terbatas.
- **Pindah penuh ke bahasa Inggris, bahasa Indonesia dihapus.**
  - Kelebihan: paling sederhana.
  - Kekurangan: kehilangan pengguna Indonesia, dan langsung bersaing dengan pemain global besar.
- **Bahasa Indonesia tetap sumber, bahasa Inggris jadi terjemahan.**
  - Kelebihan: konten yang ada langsung menjadi sumber.
  - Kekurangan: bertentangan dengan cara kerja yang dipilih pemilik, yaitu menulis dalam bahasa Inggris lalu menerjemahkan.
- **Bahasa disimpan di cookie, bukan di URL.**
  - Kelebihan: URL tidak berubah.
  - Kekurangan: mesin pencari hanya melihat satu bahasa, dan tautan yang dibagikan bisa terbuka dalam bahasa yang salah.
- **Kamus terjemahan YAML/JSON buatan sendiri, bukan gettext.**
  - Kelebihan: tidak perlu langkah kompilasi.
  - Kekurangan: tidak ada aturan bentuk jamak, tidak bisa disunting dengan alat penerjemah standar (Poedit, Weblate), dan tidak ada pemeriksaan string yang hilang.

## Akibat

- ADR 0001 ditandai "Digantikan oleh 0011". Prinsip konten di CLAUDE.md perlu disesuaikan: kasus kerja mengikuti bahasa.
- Pekerjaan migrasi bertahap (fase di spesifikasi):
  - infrastruktur i18n;
  - pemindahan konten ke folder per bahasa;
  - penulisan versi Inggris untuk 12 pelajaran dan referensi fungsi;
  - bahasa Inggris menjadi bawaan;
  - perbaikan terjemahan Indonesia oleh pemilik.
- Teks Indonesia yang sudah ada tidak dibuang. Teks itu menjadi draf terjemahan Indonesia pertama.
- Setiap pelajaran baru harus ditulis dalam bahasa Inggris, dan terjemahan Indonesianya menyusul. Selama terjemahan belum ada, versi Indonesia menampilkan konten Inggris dengan pemberitahuan.
- Excel dengan setelan wilayah Indonesia memakai `;` sebagai pemisah argumen, sedangkan versi Inggris memakai `,`. Contoh rumus mengikuti bahasa halaman. Mesin rumus di browser sudah menerima keduanya.
- Pesan galat di `mesin-rumus.js` dan pesan dari penilai harus ikut diterjemahkan.
- Ada langkah kompilasi `.po` ke `.mo` di Dockerfile dan di tes.
