# Spesifikasi: progres anonim per browser (tanpa akun email)

> Keputusan: [ADR 0010](../adr/0010-akun-email-ditunda-progres-anonim.md). Status: dikerjakan 2026-12-07.

## Tujuan

Pengunjung bisa belajar dan progresnya tersimpan tanpa login dan tanpa email. Login email bisa dinyalakan lagi nanti tanpa kehilangan progres anonim.

## Perilaku

| Situasi | Yang terjadi |
| --- | --- |
| Pengunjung baru membuka halaman | Tidak ada baris di database, tidak ada cookie `sesi` |
| Unggahan jawaban berhasil dinilai, atau maju di kartu (`/api/progres-kartu`) | Bila belum ada sesi: buat `pengguna(email=null)`, setel cookie `sesi` (HttpOnly, SameSite=Lax, Secure di produksi, 365 hari), lalu simpan progres |
| Pembuatan pengguna anonim dari satu IP lebih dari 20 kali per jam | Progres kali itu tidak disimpan (hasil penilaian tetap tampil) |
| `/progres` tanpa sesi | Halaman progres kosong dengan penjelasan, bukan redirect ke `/masuk` |
| `/masuk`, `/masuk/verifikasi`, `/keluar` saat `AKUN_EMAIL` mati | 404 |
| Navigasi saat `AKUN_EMAIL` mati | Tautan Progres selalu tampil; tidak ada tombol Masuk/Keluar |
| Login email (bila `AKUN_EMAIL=1`) dari browser dengan sesi anonim | Bila email itu belum punya akun, email ditempelkan ke baris anonim. Bila sudah punya akun, sesi pindah ke akun itu dan progres anonim tidak digabung (penggabungan: pekerjaan nanti) |

Teks di halaman:
- di bawah tombol "Nilai jawaban": "Progres tersimpan di browser ini."
- di halaman Progres: "Progres tersimpan di browser ini. Bila cookie dihapus atau kamu pindah perangkat, progres tidak ikut."

Pindah perangkat tanpa email: [pindah-perangkat.md](pindah-perangkat.md) (ADR 0016).

## Admin

- `ADMIN_TOKEN` (minimal 24 karakter) diperiksa lewat HTTP Basic; nama pengguna bebas.
- Tanpa kredensial yang benar: 401 dengan `WWW-Authenticate` bila `ADMIN_TOKEN` diisi, atau 404 bila tidak diisi.
- Bila `AKUN_EMAIL=1`, email di `ADMIN_EMAILS` yang sedang login juga diterima.

## Konfigurasi produksi (`masalah_konfigurasi`)

- `ADMIN_TOKEN` wajib, minimal 24 karakter.
- `SMTP_HOST` dan `SMTP_FROM` hanya wajib bila `AKUN_EMAIL=1`.

## Skema

`pengguna.email` menjadi `text unique` (boleh null). Di SQLite lokal yang masih memakai `not null`, tabel dibangun ulang saat `init()` dengan data tetap utuh.

## Tes

- Unggahan dan progres kartu tanpa login membuat satu pengguna anonim dan cookie; unggahan kedua memakai pengguna yang sama.
- Batas 20 pengguna anonim per IP per jam.
- `/masuk` 404 saat akun mati; alur login lama tetap lulus dengan `AKUN_EMAIL=1`.
- Login dari sesi anonim menempelkan email ke baris yang sama.
- Admin: 401/404 tanpa token, 200 dengan token, `ADMIN_EMAILS` tetap jalan saat akun aktif.
- Database lama dengan `email not null` dibangun ulang tanpa kehilangan data.
