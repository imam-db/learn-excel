# Daftar uji proyek di Excel 365

> Dibuat oleh `scripts/buat_daftar_uji.py` dari `RUMUS_PROYEK` (tests/test_kartu.py) dan `kunci.yaml`. Jangan diedit manual; jalankan ulang skripnya.

Proyek di bawah ini sudah diperiksa mesin rumus situs, tetapi **belum pernah dikerjakan di Excel 365 sungguhan**. Penilai membaca nilai yang disimpan Excel, jadi perbedaan kecil (label, sel kosong, teks vs angka) baru terlihat di sini.

## Cara menguji satu pelajaran

1. Buka halaman pelajaran, unduh `soal.xlsx`, dan buka di Excel 365 (desktop atau web).
2. Di setiap lembar soal, klik sel kuning **A5** lalu tempel rumusnya.
3. Simpan (Ctrl+S) dan tutup filenya, supaya Excel menyimpan hasil hitungannya.
4. Unggah file itu di halaman pelajaran yang sama. Semua soal harus lulus.
5. Bila ada soal yang gagal, catat pesan dari situs dan apa yang tampil di Excel, lalu laporkan.

Pemisah argumen mengikuti pengaturan wilayah Windows, bukan bahasa Excel: pakai rumus versi Inggris (pemisah `,`) bila Excel Anda memakai koma, dan versi Indonesia (pemisah `;`) bila memakai titik koma. File soal versi Indonesia diunduh dari halaman `/id/`, versi Inggris dari `/en/`.

| Pelajaran | Halaman | Hasil uji |
| --- | --- | --- |
| LET & LAMBDA | `/id/learn/advanced-formulas/let-lambda`, `/en/learn/advanced-formulas/let-lambda` | Belum diuji |
| TEXTSPLIT, TEXTBEFORE & TEXTAFTER | `/id/learn/foundations-365/textsplit`, `/en/learn/foundations-365/textsplit` | Belum diuji |
| VSTACK, HSTACK & CHOOSECOLS | `/id/learn/dynamic-arrays/vstack`, `/en/learn/dynamic-arrays/vstack` | Belum diuji |
| GROUPBY & PIVOTBY | `/id/learn/advanced-formulas/groupby`, `/en/learn/advanced-formulas/groupby` | Belum diuji |
| BYROW, BYCOL, REDUCE & SCAN | `/id/learn/advanced-formulas/byrow`, `/en/learn/advanced-formulas/byrow` | Belum diuji |
| REGEXTEST, REGEXEXTRACT & REGEXREPLACE | `/id/learn/advanced-formulas/regex`, `/en/learn/advanced-formulas/regex` | Belum diuji |
| Tanggal adalah angka | `/id/learn/dates-times/date-basics`, `/en/learn/dates-times/date-basics` | Belum diuji |
| EDATE, EOMONTH & deret tanggal | `/id/learn/dates-times/eomonth`, `/en/learn/dates-times/eomonth` | Belum diuji |
| WORKDAY, NETWORKDAYS & WEEKDAY | `/id/learn/dates-times/workday`, `/en/learn/dates-times/workday` | Belum diuji |
| Jam & durasi | `/id/learn/dates-times/time`, `/en/learn/dates-times/time` | Belum diuji |
| Pembulatan & angka | `/id/learn/numbers-money/rounding`, `/en/learn/numbers-money/rounding` | Belum diuji |
| Persen & pertumbuhan | `/id/learn/numbers-money/percentages`, `/en/learn/numbers-money/percentages` | Belum diuji |

## LET & LAMBDA

- Perhatikan: Soal 3: coba juga cara kedua. Di Formulas > Name Manager > New, buat nama `Kelas` dengan Refers to berisi bagian `=LAMBDA(...)` dari rumus soal 3 (tanpa `(Data!C2:C11)` di ujungnya), lalu tulis `=Kelas(Data!C2:C11)` di A5. Penilai harus tetap meluluskannya.

### Versi Indonesia (`/id/learn/advanced-formulas/let-lambda`)

- **Soal1**, sel A5. Hasil: 10 × 1; baris pertama: 300000

  ```
  =LET(kotor;Data!C2:C11*Data!D2:D11;IF(kotor>=500000;kotor*90%;kotor))
  ```
- **Soal2**, sel A5. Hasil: 4 × 2; baris pertama: ORD-102, 486000

  ```
  =LET(kotor;Data!C2:C11*Data!D2:D11;bersih;IF(kotor>=500000;kotor*90%;kotor);FILTER(HSTACK(Data!A2:A11;bersih);bersih>=480000))
  ```
- **Soal3**, sel A5. Hasil: 10 × 1; baris pertama: Standar

  ```
  =LAMBDA(qty;IFS(qty>=40;"Grosir";qty>=20;"Besar";TRUE;"Standar"))(Data!C2:C11)
  ```
- **Soal4**, sel A5. Hasil: 10 × 1; baris pertama: Biasa

  ```
  =MAP(Data!C2:C11;Data!D2:D11;LAMBDA(q;h;IF(AND(q>=20;h>=20000);"Prioritas";"Biasa")))
  ```

### Versi Inggris (`/en/learn/advanced-formulas/let-lambda`)

- **Task1**, sel A5. Hasil: 10 × 1; baris pertama: 300

  ```
  =LET(gross,Data!C2:C11*Data!D2:D11,IF(gross>=500,gross*90%,gross))
  ```
- **Task2**, sel A5. Hasil: 4 × 2; baris pertama: ORD-102, 486

  ```
  =LET(gross,Data!C2:C11*Data!D2:D11,net,IF(gross>=500,gross*90%,gross),FILTER(HSTACK(Data!A2:A11,net),net>=480))
  ```
- **Task3**, sel A5. Hasil: 10 × 1; baris pertama: Standard

  ```
  =LAMBDA(qty,IFS(qty>=40,"Bulk",qty>=20,"Large",TRUE,"Standard"))(Data!C2:C11)
  ```
- **Task4**, sel A5. Hasil: 10 × 1; baris pertama: Normal

  ```
  =MAP(Data!C2:C11,Data!D2:D11,LAMBDA(q,p,IF(AND(q>=20,p>=20),"Priority","Normal")))
  ```


## TEXTSPLIT, TEXTBEFORE & TEXTAFTER

- Perhatikan: Soal 2: nomor kartu harus tetap teks dengan nol di depan (mis. `0153`), bukan angka 153.

### Versi Indonesia (`/id/learn/foundations-365/textsplit`)

- **Soal1**, sel A5. Hasil: 10 × 1; baris pertama: Andi

  ```
  =TEXTBEFORE(Data!A2:A11;" ")
  ```
- **Soal2**, sel A5. Hasil: 10 × 1; baris pertama: 0042

  ```
  =TEXTAFTER(Data!D2:D11;"-";-1)
  ```
- **Soal3**, sel A5. Hasil: 1 × 3; baris pertama: Excel, Power BI, SQL

  ```
  =TEXTSPLIT(XLOOKUP("Citra Wulandari";Data!A2:A11;Data!C2:C11);", ")
  ```
- **Soal4**, sel A5. Hasil: 4 × 1; baris pertama: Excel

  ```
  =SORT(UNIQUE(TEXTSPLIT(TEXTJOIN(", ";TRUE;Data!C2:C11);;", ")))
  ```

### Versi Inggris (`/en/learn/foundations-365/textsplit`)

- **Task1**, sel A5. Hasil: 10 × 1; baris pertama: Alex

  ```
  =TEXTBEFORE(Data!A2:A11," ")
  ```
- **Task2**, sel A5. Hasil: 10 × 1; baris pertama: 0042

  ```
  =TEXTAFTER(Data!D2:D11,"-",-1)
  ```
- **Task3**, sel A5. Hasil: 1 × 3; baris pertama: Excel, Power BI, SQL

  ```
  =TEXTSPLIT(XLOOKUP("Chloe Park",Data!A2:A11,Data!C2:C11),", ")
  ```
- **Task4**, sel A5. Hasil: 4 × 1; baris pertama: Excel

  ```
  =SORT(UNIQUE(TEXTSPLIT(TEXTJOIN(", ",TRUE,Data!C2:C11),,", ")))
  ```


## VSTACK, HSTACK & CHOOSECOLS

### Versi Indonesia (`/id/learn/dynamic-arrays/vstack`)

- **Soal1**, sel A5. Hasil: 10 × 3; baris pertama: Andi, Kopi, 40

  ```
  =VSTACK(Data!A2:C6;CHOOSECOLS(Data!E2:G6;2;1;3))
  ```
- **Soal2**, sel A5. Hasil: 4 × 3; baris pertama: Andi, Kopi, 40

  ```
  =FILTER(VSTACK(Data!A2:C6;CHOOSECOLS(Data!E2:G6;2;1;3));VSTACK(Data!B2:B6;Data!E2:E6)="Kopi")
  ```
- **Soal3**, sel A5. Hasil: 3 × 3; baris pertama: Gita, Kopi, 45

  ```
  =TAKE(SORT(VSTACK(Data!A2:C6;CHOOSECOLS(Data!E2:G6;2;1;3));3;-1);3)
  ```
- **Soal4**, sel A5. Hasil: 10 × 2; baris pertama: Andi, 40

  ```
  =HSTACK(VSTACK(Data!A2:A6;Data!F2:F6);VSTACK(Data!C2:C6;Data!G2:G6))
  ```

### Versi Inggris (`/en/learn/dynamic-arrays/vstack`)

- **Task1**, sel A5. Hasil: 10 × 3; baris pertama: Alex, Coffee, 40

  ```
  =VSTACK(Data!A2:C6,CHOOSECOLS(Data!E2:G6,2,1,3))
  ```
- **Task2**, sel A5. Hasil: 4 × 3; baris pertama: Alex, Coffee, 40

  ```
  =FILTER(VSTACK(Data!A2:C6,CHOOSECOLS(Data!E2:G6,2,1,3)),VSTACK(Data!B2:B6,Data!E2:E6)="Coffee")
  ```
- **Task3**, sel A5. Hasil: 3 × 3; baris pertama: Grace, Coffee, 45

  ```
  =TAKE(SORT(VSTACK(Data!A2:C6,CHOOSECOLS(Data!E2:G6,2,1,3)),3,-1),3)
  ```
- **Task4**, sel A5. Hasil: 10 × 2; baris pertama: Alex, 40

  ```
  =HSTACK(VSTACK(Data!A2:A6,Data!F2:F6),VSTACK(Data!C2:C6,Data!G2:G6))
  ```


## GROUPBY & PIVOTBY

- Perhatikan: Label baris dan kolom total harus `Total`. Di Excel berbahasa Indonesia, cek apakah labelnya tetap `Total`.
- Perhatikan: Soal 4: sel kiri atas hasil PIVOTBY (A5) harus kosong.
- Perhatikan: Di file yang tersimpan, `SUM` tanpa kurung menjadi `_xleta.SUM`. Penilai sudah membuangnya; cek tidak ada pesan fungsi wajib yang hilang.

### Versi Indonesia (`/id/learn/advanced-formulas/groupby`)

- **Soal1**, sel A5. Hasil: 4 × 2; baris pertama: Bandung, 360

  ```
  =GROUPBY(Data!A2:A13;Data!D2:D13;SUM)
  ```
- **Soal2**, sel A5. Hasil: 6 × 3; baris pertama: Bandung, Kopi, 210

  ```
  =GROUPBY(Data!A2:B13;Data!D2:D13;SUM;;0)
  ```
- **Soal3**, sel A5. Hasil: 3 × 2; baris pertama: Surabaya, 465

  ```
  =GROUPBY(Data!A2:A13;Data!D2:D13;SUM;;0;-2)
  ```
- **Soal4**, sel A5. Hasil: 5 × 4; baris pertama: (kosong), Q1, Q2, Total

  ```
  =PIVOTBY(Data!A2:A13;Data!C2:C13;Data!D2:D13;SUM)
  ```

### Versi Inggris (`/en/learn/advanced-formulas/groupby`)

- **Task1**, sel A5. Hasil: 4 × 2; baris pertama: North, 370

  ```
  =GROUPBY(Data!A2:A13,Data!D2:D13,SUM)
  ```
- **Task2**, sel A5. Hasil: 6 × 3; baris pertama: North, Coffee, 260

  ```
  =GROUPBY(Data!A2:B13,Data!D2:D13,SUM,,0)
  ```
- **Task3**, sel A5. Hasil: 3 × 2; baris pertama: West, 465

  ```
  =GROUPBY(Data!A2:A13,Data!D2:D13,SUM,,0,-2)
  ```
- **Task4**, sel A5. Hasil: 5 × 4; baris pertama: (kosong), Q1, Q2, Total

  ```
  =PIVOTBY(Data!A2:A13,Data!C2:C13,Data!D2:D13,SUM)
  ```


## BYROW, BYCOL, REDUCE & SCAN

- Perhatikan: Soal 2: `--` mengubah TRUE/FALSE menjadi 1/0. Cek hasilnya angka 0–4, bukan #VALUE!.

### Versi Indonesia (`/id/learn/advanced-formulas/byrow`)

- **Soal1**, sel A5. Hasil: 8 × 1; baris pertama: 178

  ```
  =BYROW(Data!B2:E9;LAMBDA(r;SUM(r)))
  ```
- **Soal2**, sel A5. Hasil: 8 × 1; baris pertama: 3

  ```
  =BYROW(Data!B2:E9;LAMBDA(r;SUM(--(r>=40))))
  ```
- **Soal3**, sel A5. Hasil: 1 × 4; baris pertama: 315, 319, 335, 366

  ```
  =BYCOL(Data!B2:E9;LAMBDA(c;SUM(c)))
  ```
- **Soal4**, sel A5. Hasil: 1 × 4; baris pertama: 315, 634, 969, 1335

  ```
  =SCAN(0;BYCOL(Data!B2:E9;LAMBDA(c;SUM(c)));LAMBDA(a;v;a+v))
  ```

### Versi Inggris (`/en/learn/advanced-formulas/byrow`)

- **Task1**, sel A5. Hasil: 8 × 1; baris pertama: 178

  ```
  =BYROW(Data!B2:E9,LAMBDA(r,SUM(r)))
  ```
- **Task2**, sel A5. Hasil: 8 × 1; baris pertama: 3

  ```
  =BYROW(Data!B2:E9,LAMBDA(r,SUM(--(r>=40))))
  ```
- **Task3**, sel A5. Hasil: 1 × 4; baris pertama: 315, 319, 335, 366

  ```
  =BYCOL(Data!B2:E9,LAMBDA(c,SUM(c)))
  ```
- **Task4**, sel A5. Hasil: 1 × 4; baris pertama: 315, 634, 969, 1335

  ```
  =SCAN(0,BYCOL(Data!B2:E9,LAMBDA(c,SUM(c))),LAMBDA(a,v,a+v))
  ```


## REGEXTEST, REGEXEXTRACT & REGEXREPLACE

- Perhatikan: Soal 3: hasilnya teks, nol di depan harus tetap ada (081234567890), bukan angka.
- Perhatikan: Di luar soal (untuk mesin rumus): catat arah tumpahan `=REGEXEXTRACT(Data!B6;"INV-\d+";1)` (ke bawah atau ke samping) dan `=REGEXEXTRACT(Data!B2;"(\d{4})-(\d{4})";2)`; mesin saat ini: mode 1 ke bawah, mode 2 ke samping.

### Versi Indonesia (`/id/learn/advanced-formulas/regex`)

- **Soal1**, sel A5. Hasil: 8 × 1; baris pertama: True

  ```
  =REGEXTEST(Data!C2:C9;"^[^@\s]+@[^@\s]+\.[a-z]+$")
  ```
- **Soal2**, sel A5. Hasil: 8 × 1; baris pertama: INV-1023

  ```
  =IFNA(REGEXEXTRACT(Data!B2:B9;"INV-\d+";0;1);"")
  ```
- **Soal3**, sel A5. Hasil: 8 × 1; baris pertama: 081234567890

  ```
  =IFNA(REGEXREPLACE(REGEXEXTRACT(Data!B2:B9;"08\d{2}[- ]?\d{4}[- ]?\d{4}");"[- ]";"");"")
  ```
- **Soal4**, sel A5. Hasil: 8 × 1; baris pertama: a***@mail.com

  ```
  =REGEXREPLACE(Data!C2:C9;"^([^@])[^@]*";"$1***")
  ```

### Versi Inggris (`/en/learn/advanced-formulas/regex`)

- **Task1**, sel A5. Hasil: 8 × 1; baris pertama: True

  ```
  =REGEXTEST(Data!C2:C9,"^[^@\s]+@[^@\s]+\.[a-z]+$")
  ```
- **Task2**, sel A5. Hasil: 8 × 1; baris pertama: INV-1023

  ```
  =IFNA(REGEXEXTRACT(Data!B2:B9,"INV-\d+",0,1),"")
  ```
- **Task3**, sel A5. Hasil: 8 × 1; baris pertama: 081234567890

  ```
  =IFNA(REGEXREPLACE(REGEXEXTRACT(Data!B2:B9,"08\d{2}[- ]?\d{4}[- ]?\d{4}"),"[- ]",""),"")
  ```
- **Task4**, sel A5. Hasil: 8 × 1; baris pertama: a***@mail.com

  ```
  =REGEXREPLACE(Data!C2:C9,"^([^@])[^@]*","$1***")
  ```


## Tanggal adalah angka

- Perhatikan: Lembar Data: kolom C harus tampil sebagai tanggal (id `18/12/2025`, en `18-Dec-2025`), rata kanan.
- Perhatikan: Soal 1 dan 2: hasil tampil sebagai tanggal di sel jawaban yang sudah diformat. Coba juga ubah format sel jawaban ke General/Umum (tampil angka 46039 dst.); penilai harus tetap meluluskannya.
- Perhatikan: Soal 3: hasil harus tampil sebagai angka (3, -3, 0, …), bukan tanggal, karena sel jawaban sudah berformat angka.

### Versi Indonesia (`/id/learn/dates-times/date-basics`)

- **Soal1**, sel A5. Hasil: 8 × 1; baris pertama: 2026-01-17

  ```
  =Data!C2:C9+Data!D2:D9
  ```
- **Soal2**, sel A5. Hasil: 8 × 1; baris pertama: 2026-01-20

  ```
  =DATE(Data!E2:E9;Data!F2:F9;Data!G2:G9)
  ```
- **Soal3**, sel A5. Hasil: 8 × 1; baris pertama: 3

  ```
  =DATE(Data!E2:E9;Data!F2:F9;Data!G2:G9)-(Data!C2:C9+Data!D2:D9)
  ```
- **Soal4**, sel A5. Hasil: 8 × 2; baris pertama: 2025, 12

  ```
  =HSTACK(YEAR(Data!C2:C9);MONTH(Data!C2:C9))
  ```

### Versi Inggris (`/en/learn/dates-times/date-basics`)

- **Task1**, sel A5. Hasil: 8 × 1; baris pertama: 2026-01-17

  ```
  =Data!C2:C9+Data!D2:D9
  ```
- **Task2**, sel A5. Hasil: 8 × 1; baris pertama: 2026-01-20

  ```
  =DATE(Data!E2:E9,Data!F2:F9,Data!G2:G9)
  ```
- **Task3**, sel A5. Hasil: 8 × 1; baris pertama: 3

  ```
  =DATE(Data!E2:E9,Data!F2:F9,Data!G2:G9)-(Data!C2:C9+Data!D2:D9)
  ```
- **Task4**, sel A5. Hasil: 8 × 2; baris pertama: 2025, 12

  ```
  =HSTACK(YEAR(Data!C2:C9),MONTH(Data!C2:C9))
  ```


## EDATE, EOMONTH & deret tanggal

- Perhatikan: Soal 1: L-03 (mulai 31/10/2025, 6 bulan) harus berakhir 29/04/2026, dan L-05 (31/01/2026, 2 bulan) 30/03/2026.
- Perhatikan: Soal 3: hasil tumpah 12 baris, tampil sebagai tanggal (bukan angka 46054 dst.).
- Perhatikan: Soal 4: coba juga versi LET; penilai harus meluluskannya (FILTER dan EDATE tetap ada di rumus).

### Versi Indonesia (`/id/learn/dates-times/eomonth`)

- **Soal1**, sel A5. Hasil: 8 × 1; baris pertama: 2026-04-14

  ```
  =EDATE(Data!C2:C9;Data!D2:D9)-1
  ```
- **Soal2**, sel A5. Hasil: 8 × 1; baris pertama: 2025-05-01

  ```
  =EOMONTH(Data!C2:C9;0)+1
  ```
- **Soal3**, sel A5. Hasil: 12 × 1; baris pertama: 2026-02-01

  ```
  =EDATE(Data!C7;SEQUENCE(Data!D7;;0))
  ```
- **Soal4**, sel A5. Hasil: 3 × 1; baris pertama: L-01

  ```
  =FILTER(Data!A2:A9;(EDATE(Data!C2:C9;Data!D2:D9)-1>=DATE(2026;4;1))*(EDATE(Data!C2:C9;Data!D2:D9)-1<=DATE(2026;6;30)))
  ```

### Versi Inggris (`/en/learn/dates-times/eomonth`)

- **Task1**, sel A5. Hasil: 8 × 1; baris pertama: 2026-04-14

  ```
  =EDATE(Data!C2:C9,Data!D2:D9)-1
  ```
- **Task2**, sel A5. Hasil: 8 × 1; baris pertama: 2025-05-01

  ```
  =EOMONTH(Data!C2:C9,0)+1
  ```
- **Task3**, sel A5. Hasil: 12 × 1; baris pertama: 2026-02-01

  ```
  =EDATE(Data!C7,SEQUENCE(Data!D7,,0))
  ```
- **Task4**, sel A5. Hasil: 3 × 1; baris pertama: L-01

  ```
  =LET(ends,EDATE(Data!C2:C9,Data!D2:D9)-1,FILTER(Data!A2:A9,(ends>=DATE(2026,4,1))*(ends<=DATE(2026,6,30))))
  ```


## WORKDAY, NETWORKDAYS & WEEKDAY

- Perhatikan: Lembar Data: kolom E (daftar libur) hanya terisi E2:E6; E7:E9 kosong.
- Perhatikan: Soal 3: cek file tersimpan dengan NETWORKDAYS.INTL (mungkin berawalan `_xlfn.`); penilai harus tetap mengenali fungsi wajibnya.
- Perhatikan: Soal 4: hasil tumpah 2 baris (T-02, T-06).

### Versi Indonesia (`/id/learn/dates-times/workday`)

- **Soal1**, sel A5. Hasil: 8 × 1; baris pertama: 2026-02-18

  ```
  =WORKDAY(Data!B2:B9;Data!C2:C9;Data!E2:E6)
  ```
- **Soal2**, sel A5. Hasil: 8 × 1; baris pertama: 4

  ```
  =NETWORKDAYS(Data!B2:B9;Data!D2:D9;Data!E2:E6)
  ```
- **Soal3**, sel A5. Hasil: 8 × 1; baris pertama: 5

  ```
  =NETWORKDAYS.INTL(Data!B2:B9;Data!D2:D9;11;Data!E2:E6)
  ```
- **Soal4**, sel A5. Hasil: 2 × 1; baris pertama: T-02

  ```
  =FILTER(Data!A2:A9;WEEKDAY(Data!B2:B9;2)>5)
  ```

### Versi Inggris (`/en/learn/dates-times/workday`)

- **Task1**, sel A5. Hasil: 8 × 1; baris pertama: 2026-02-18

  ```
  =WORKDAY(Data!B2:B9,Data!C2:C9,Data!E2:E6)
  ```
- **Task2**, sel A5. Hasil: 8 × 1; baris pertama: 4

  ```
  =NETWORKDAYS(Data!B2:B9,Data!D2:D9,Data!E2:E6)
  ```
- **Task3**, sel A5. Hasil: 8 × 1; baris pertama: 5

  ```
  =NETWORKDAYS.INTL(Data!B2:B9,Data!D2:D9,"0000001",Data!E2:E6)
  ```
- **Task4**, sel A5. Hasil: 2 × 1; baris pertama: T-02

  ```
  =FILTER(Data!A2:A9,WEEKDAY(Data!B2:B9,2)>5)
  ```


## Jam & durasi

- Perhatikan: Lembar Data: kolom Masuk/Keluar tampil sebagai jam (hh:mm), bukan pecahan.
- Perhatikan: Soal 2-4: sel jawaban berformat 0.00; pastikan Excel tidak menampilkan hasil ×24 sebagai jam.
- Perhatikan: Soal 4: GROUPBY menumpahkan 3 nama + baris Total.

### Versi Indonesia (`/id/learn/dates-times/time`)

- **Soal1**, sel A5. Hasil: 10 × 1; baris pertama: 09:15

  ```
  =MOD(Data!D2:D11-Data!C2:C11;1)
  ```
- **Soal2**, sel A5. Hasil: 10 × 1; baris pertama: 9.25

  ```
  =MOD(Data!D2:D11-Data!C2:C11;1)*24
  ```
- **Soal3**, sel A5. Hasil: 10 × 1; baris pertama: 1.25

  ```
  =LET(h;MOD(Data!D2:D11-Data!C2:C11;1)*24;IF(h>8;h-8;0))
  ```
- **Soal4**, sel A5. Hasil: 4 × 2; baris pertama: Ayu, 37.67

  ```
  =GROUPBY(Data!A2:A11;MOD(Data!D2:D11-Data!C2:C11;1)*24;SUM)
  ```

### Versi Inggris (`/en/learn/dates-times/time`)

- **Task1**, sel A5. Hasil: 10 × 1; baris pertama: 09:15

  ```
  =MOD(Data!D2:D11-Data!C2:C11,1)
  ```
- **Task2**, sel A5. Hasil: 10 × 1; baris pertama: 9.25

  ```
  =MOD(Data!D2:D11-Data!C2:C11,1)*24
  ```
- **Task3**, sel A5. Hasil: 10 × 1; baris pertama: 1.25

  ```
  =LET(h,MOD(Data!D2:D11-Data!C2:C11,1)*24,IF(h>8,h-8,0))
  ```
- **Task4**, sel A5. Hasil: 4 × 2; baris pertama: Ava, 37.67

  ```
  =GROUPBY(Data!A2:A11,MOD(Data!D2:D11-Data!C2:C11,1)*24,SUM)
  ```


## Pembulatan & angka

- Perhatikan: Lembar Data: kolom Diskon tampil sebagai persen (7,5%), bukan 0,075.
- Perhatikan: Soal 1 dan 4 (en): hasil harus tepat sampai sen; Soal 4 harus 2526.99 (bukan 2526.98) dan versi id 10.882.099.
- Perhatikan: Soal 2: coba juga CEILING.MATH; penilai harus tetap meluluskannya.

### Versi Indonesia (`/id/learn/numbers-money/rounding`)

- **Soal1**, sel A5. Hasil: 8 × 1; baris pertama: 2433906

  ```
  =ROUND(Data!B2:B9*Data!C2:C9*(1-Data!D2:D9);0)
  ```
- **Soal2**, sel A5. Hasil: 8 × 1; baris pertama: 49000

  ```
  =CEILING(Data!C2:C9*(1-Data!D2:D9);500)
  ```
- **Soal3**, sel A5. Hasil: 8 × 1; baris pertama: 5

  ```
  =ROUNDUP(Data!B2:B9/Data!E2:E9;0)
  ```
- **Soal4**, sel A5. Hasil: 1 × 1; baris pertama: 10882099

  ```
  =SUM(ROUND(Data!B2:B9*Data!C2:C9*(1-Data!D2:D9);0))
  ```

### Versi Inggris (`/en/learn/numbers-money/rounding`)

- **Task1**, sel A5. Hasil: 8 × 1; baris pertama: 452.8

  ```
  =ROUND(Data!B2:B9*Data!C2:C9*(1-Data!D2:D9),2)
  ```
- **Task2**, sel A5. Hasil: 8 × 1; baris pertama: 9.1

  ```
  =CEILING(Data!C2:C9*(1-Data!D2:D9),0.05)
  ```
- **Task3**, sel A5. Hasil: 8 × 1; baris pertama: 5

  ```
  =ROUNDUP(Data!B2:B9/Data!E2:E9,0)
  ```
- **Task4**, sel A5. Hasil: 1 × 1; baris pertama: 2527

  ```
  =SUM(ROUND(Data!B2:B9*Data!C2:C9*(1-Data!D2:D9),2))
  ```


## Persen & pertumbuhan

- Perhatikan: Soal 1: baris cabang baru harus menampilkan teks Baru/New, baris lain tetap persen (bukan semuanya Baru).
- Perhatikan: Soal 1-3: sel jawaban berformat persen (0.0%).
- Perhatikan: Soal 3: FILTER menumpahkan 4 cabang x 2 kolom.

### Versi Indonesia (`/id/learn/numbers-money/percentages`)

- **Soal1**, sel A5. Hasil: 8 × 1; baris pertama: 0.06773

  ```
  =IFERROR(Data!C2:C9/Data!B2:B9-1;"Baru")
  ```
- **Soal2**, sel A5. Hasil: 8 × 1; baris pertama: 0.137

  ```
  =Data!C2:C9/SUM(Data!C2:C9)
  ```
- **Soal3**, sel A5. Hasil: 4 × 2; baris pertama: Bandung, 1.035

  ```
  =FILTER(HSTACK(Data!A2:A9;Data!C2:C9/Data!D2:D9);Data!C2:C9>=Data!D2:D9)
  ```
- **Soal4**, sel A5. Hasil: 8 × 1; baris pertama: 19495766

  ```
  =ROUND(Data!C2:C9-Data!C2:C9/(1+11%);0)
  ```

### Versi Inggris (`/en/learn/numbers-money/percentages`)

- **Task1**, sel A5. Hasil: 8 × 1; baris pertama: 0.07212

  ```
  =IFERROR(Data!C2:C9/Data!B2:B9-1,"New")
  ```
- **Task2**, sel A5. Hasil: 8 × 1; baris pertama: 0.1431

  ```
  =Data!C2:C9/SUM(Data!C2:C9)
  ```
- **Task3**, sel A5. Hasil: 4 × 2; baris pertama: Austin, 1.035

  ```
  =FILTER(HSTACK(Data!A2:A9,Data!C2:C9/Data!D2:D9),Data!C2:C9>=Data!D2:D9)
  ```
- **Task4**, sel A5. Hasil: 8 × 1; baris pertama: 4703

  ```
  =ROUND(Data!C2:C9-Data!C2:C9/(1+10%),2)
  ```
