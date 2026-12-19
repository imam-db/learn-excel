# Rencana uji pengguna (tahap 1)

> Status: disetujui pemilik — 2026-12-12 (termasuk ambang lolos); uji belum mulai. Alat ukurnya sudah ada: [specs/uji-pengguna.md](specs/uji-pengguna.md) (umpan balik per pelajaran, laporan di `/admin/metrik`).

## Tujuan

Menguji tiga hipotesis MVP ([specs/mvp.md](specs/mvp.md)) dengan **≥ 20 pengguna sungguhan** sebelum membangun tahap 2 (jalur per peran, pembayaran, Add-in):

| # | Hipotesis | Yang diukur | Ambang lolos |
| --- | --- | --- | --- |
| H1 | Orang menyelesaikan latihan, bukan hanya membaca | Di antara peserta yang membuka pelajaran: % yang menyelesaikan semua kartu, % yang mengunggah proyek, % yang lulus semua soal | ≥ 60% selesai kartu; ≥ 30% mengunggah; ≥ 50% pengunggah lulus semua |
| H2 | Referensi fungsi mendatangkan trafik | Kunjungan ke `/reference/*` dari mesin pencari (Cloudflare Web Analytics) | Tidak diukur di uji ini: butuh 2–3 bulan setelah terindeks. Cukup dicatat angka awalnya |
| H3 | Sebagian pengguna mau membayar | Pendaftar daftar tunggu Pro dan jawaban wawancara | ≥ 20% peserta masuk daftar tunggu Pro, atau ≥ 5 dari 8 yang diwawancara menyebut harga yang mau dibayar |

Ambang di atas disetujui pemilik pada 2026-12-12, sebelum uji dimulai, supaya hasilnya tidak ditafsirkan belakangan. Mengubahnya setelah uji berjalan harus dicatat beserta alasannya.

Selain lolos/gagal, uji ini harus menghasilkan daftar perbaikan: kartu tempat orang berhenti, soal yang paling sering gagal, dan komentar "apa yang membingungkan".

## Peserta

- **Jumlah:** 20–30 orang. Undang ±40, karena biasanya separuh yang benar-benar mencoba.
- **Syarat:**
  - memakai Excel untuk bekerja atau kuliah, minimal seminggu sekali;
  - punya Excel 365 desktop atau bisa membuka Excel for the web (akun Microsoft gratis cukup);
  - bukan anggota tim dan belum pernah melihat situs ini.
- **Campuran persona** ([rencana-produk.md](rencana-produk.md) §3), kira-kira:
  - ≥ 5 staf admin/kantor;
  - ≥ 5 keuangan/akuntansi;
  - ≥ 3 HR;
  - ≥ 3 analis data pemula;
  - ≥ 3 mahasiswa atau pencari kerja.
- **Bahasa:** sebagian besar memakai versi Indonesia (`/id/`). Bila memungkinkan, 3–5 orang mencoba versi Inggris untuk menguji terjemahannya.
- **Saluran:** jaringan pribadi pemilik, grup WhatsApp/Telegram kantor atau alumni, dan LinkedIn. Perekrutan dilakukan pemilik sendiri; Claude tidak mengirim pesan.

## Tugas untuk peserta

Peserta mengerjakan sendiri, tanpa didampingi, dalam waktu ±30–45 menit, **di laptop atau PC dari awal sampai akhir**. Progres disimpan per browser, jadi pindah perangkat di tengah jalan membuat satu peserta tercatat sebagai dua orang (lihat [Membaca hasil](#membaca-hasil)).

1. Buka https://learnexcel.vvizh.com/id/ dan pilih **satu** pelajaran yang paling berguna untuk pekerjaanmu. Kalau bingung memilih, mulai dari **XLOOKUP** atau **FILTER**.
2. Selesaikan semua kartu interaktifnya.
3. Unduh file proyek, kerjakan di Excel, lalu unggah dan lihat nilainya.
4. Isi bagian **"Seberapa jelas pelajaran ini?"** di bawah halaman pelajaran. Komentar sangat membantu.
5. (Opsional) Coba pelajaran kedua, atau cari satu fungsi di halaman **Referensi**.

Peserta tidak diberi petunjuk tambahan di luar pesan undangan. Bagian yang membingungkan justru temuan yang dicari.

## Pesan undangan (salin-tempel)

> Halo! Aku sedang menguji situs belajar Excel 365 berbahasa Indonesia: latihannya dikerjakan di Excel-mu sendiri lalu dinilai otomatis. Boleh minta tolong coba ±30 menit minggu ini?
>
> Buka di laptop/PC ya, dari awal sampai akhir, karena latihannya dikerjakan di Excel.
>
> 1. Buka https://learnexcel.vvizh.com/id/
> 2. Pilih satu pelajaran yang berguna buat kerjaanmu (kalau bingung: XLOOKUP atau FILTER)
> 3. Selesaikan kartunya, kerjakan proyek Excel-nya, lalu unggah
> 4. Di bawah halaman pelajaran ada kolom "Seberapa jelas pelajaran ini?". Tolong isi, kritik pedas juga boleh
>
> Tidak perlu daftar atau login. Gratis. Terima kasih banyak!

Versi Inggris (untuk 3–5 peserta pengecek terjemahan): sama, dengan tautan https://learnexcel.vvizh.com/en/.

## Wawancara singkat (8 peserta)

Pilih 8 peserta dengan persona berbeda. Lakukan panggilan atau voice note 10–15 menit, 1–3 hari setelah mereka mencoba:

1. Ceritakan apa yang kamu lakukan di situs itu, dan di perangkat apa (HP atau laptop). Di mana kamu berhenti, dan kenapa?
2. Bagian mana yang paling berguna? Mana yang membingungkan?
3. Apakah proyek Excel-nya terasa seperti pekerjaanmu sehari-hari? Contoh apa yang lebih mirip?
4. Kalau semua modul (termasuk yang akan datang: Power Query, jalur per profesi, sertifikat) berbayar, berapa yang wajar menurutmu per bulan? Apakah kamu atau kantormu akan membayar?
5. Kepada siapa kamu akan merekomendasikan situs ini?

Catat jawabannya singkat di `docs/hasil-uji-pengguna.md` (dibuat saat uji berjalan). Jangan menulis nama, nomor telepon, atau data pribadi lain: cukup persona dan nomor peserta (P01, P02, …).

## Jadwal (usulan)

| Hari | Kegiatan |
| --- | --- |
| 0 | Pemilik menyetujui ambang dan daftar undangan; catat angka awal `/admin/metrik` (garis dasar) |
| 1–2 | Kirim undangan gelombang 1 (±20 orang) |
| 5 | Lihat `/admin/metrik`; perbaiki masalah besar (mis. soal yang gagal > 70%) sebelum gelombang 2 |
| 6–7 | Kirim gelombang 2 (±20 orang), atur wawancara |
| 14 | Tutup uji: rekap angka, komentar, dan wawancara; putuskan lanjut ke tahap 2 atau perbaiki dulu |

## Membaca hasil

- **H1:** tabel "Per pelajaran" di `/admin/metrik` (mulai kartu, selesai kartu, mengunggah, lulus semua). Kurangi angkanya dengan garis dasar hari 0, karena progres dicatat anonim dan tidak bisa dipisahkan dari pengunjung lain. Selama situs belum dipromosikan, hampir semua aktivitas berasal dari peserta.
- **Pindah perangkat:** peserta yang membuka kartu di HP lalu mengunggah dari laptop tercatat sebagai dua pengguna anonim. Akibatnya "selesai kartu → mengunggah" tampak lebih rendah, dan ada pengunggah yang seolah tidak pernah membuka kartu. Bila "Mengunggah" mendekati atau melebihi "Selesai kartu", anggap itu tanda pindah perangkat. Untuk H1, angka paling bersih adalah "Lulus semua ÷ Mengunggah". Tanyakan juga perangkatnya di wawancara. Sejak 2026-12-19, peserta yang terlanjur mulai di HP bisa memindahkan progresnya lewat **Progres → Lanjutkan di perangkat lain** ([spek](specs/pindah-perangkat.md)); progres kedua perangkat digabung menjadi satu pengguna. Sarankan ini bila ada peserta yang bertanya, dan hitung peristiwa `pindah_perangkat` untuk tahu seberapa sering terjadi.
- **Perbaikan:** kolom "Paling sering berhenti" dan "Soal paling sering gagal", serta "Komentar terbaru".
- **Excel for the web:** tabel per aplikasi pembuat file. Bila unggahan dari Excel for the web jauh lebih sering gagal, jalankan uji web di [specs/mvp.md](specs/mvp.md).
- **H3:** jumlah daftar tunggu Pro dan pertanyaan 4 wawancara.

## Keputusan setelah uji

| Hasil | Langkah |
| --- | --- |
| H1 lolos, H3 lolos | Mulai tahap 2 (jalur per peran, lalu pembayaran) |
| H1 lolos, H3 gagal | Perbaiki penawaran Pro (isi, harga, B2B) sebelum membangun pembayaran |
| H1 gagal | Perbaiki pelajaran sesuai temuan, lalu uji ulang dengan peserta baru; jangan menambah konten dulu |

Keputusan dan alasannya dicatat sebagai ADR.

## Yang bukan bagian uji ini

- Pengujian file Excel 365 sungguhan per pelajaran ([uji-excel.md](uji-excel.md)): itu dikerjakan pemilik dan berjalan terpisah. Kedua pelajaran yang disarankan di undangan (XLOOKUP, FILTER) termasuk 12 pelajaran MVP yang sudah lolos uji itu; pelajaran yang masih ada di `uji-excel.md` boleh dipilih peserta, tetapi temuan penilaian di sana perlu dicek ulang di Excel sungguhan.
- Login email (masih mati, ADR 0010): tidak dibutuhkan peserta.
