-- Skema awal (ADR 0004, 0009, 0010). Dijalankan oleh D1 migrations di produksi
-- dan oleh app/db.py untuk SQLite lokal. Perubahan skema berikutnya: berkas baru 0002_..., jangan ubah berkas ini.
create table if not exists pengguna(
  id integer primary key,
  email text unique,         -- null = pengguna anonim (ADR 0010)
  dibuat integer not null
);
create table if not exists token_terpakai(
  jti text primary key,
  waktu integer not null
);
create table if not exists percobaan(
  id integer primary key,
  pengguna_id integer references pengguna(id),
  pelajaran text not null,
  skor text not null,
  lulus_semua integer not null,
  detail text not null,
  waktu integer not null
);
create table if not exists soal_lulus(
  pengguna_id integer not null references pengguna(id),
  pelajaran text not null,
  lembar text not null,
  waktu integer not null,
  primary key (pengguna_id, pelajaran, lembar)
);
create table if not exists daftar_tunggu(
  email text primary key,
  waktu integer not null
);
create table if not exists peristiwa(
  id integer primary key,
  nama text not null,
  pengguna_id integer,
  data text,
  waktu integer not null
);
create index if not exists idx_peristiwa_nama on peristiwa(nama);
create table if not exists kartu_progres(
  pengguna_id integer not null references pengguna(id),
  pelajaran text not null,
  sampai integer not null,
  waktu integer not null,
  primary key (pengguna_id, pelajaran)
);
create table if not exists laporan(
  id integer primary key,
  pengguna_id integer references pengguna(id),
  email text,
  pelajaran text not null,
  komentar text not null,
  ringkasan text,
  hasil text,
  aplikasi text,
  file_kunci text,           -- kunci lampiran di R2 atau folder lokal (ADR 0009)
  waktu integer not null
);
