"""Validasi kartu pelajaran dan mesin rumus browser (docs/specs/format-kartu.md).

Menjalankan tests/cek_kartu.cjs dengan Node: setiap rumus di kartu dihitung oleh mesin
yang sama dengan yang dipakai browser, dan hasil mesin dibandingkan dengan kunci proyek
(yang dihitung di Python oleh skrip pembuat soal).
"""
import json
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml
from openpyxl import load_workbook

from grader import muat_kunci
from grader.tanggal import seri_baris

AKAR = Path(__file__).resolve().parent.parent
KONTEN = AKAR / "content"
NODE = shutil.which("node")

# Rumus acuan proyek per soal, per bahasa konten (RUMUS_PROYEK[bahasa][folder pelajaran][lembar]), karena
# data contoh dan teks syarat berbeda antarbahasa. Di file soal data ada di lembar "Data"; di mesin data ada di A1.
# Pasangan (dasar, rumus): rumus dasar dipasang di sel setelah data (F2 untuk 4 kolom) dan
# dirujuk dengan F2#, meniru sel_bantu A5 + A5# di file soal.
RUMUS_ID = {
    "modul-fondasi-365/01-table": {
        "Soal1": "=SUM(Penjualan[Qty])",
        "Soal2": "=Penjualan[Qty]*Penjualan[Harga]",
        "Soal3": '=FILTER(Penjualan;Penjualan[Kota]="Jakarta")',
        "Soal4": "=SORT(UNIQUE(Penjualan[Kota]))",
    },
    "modul-fondasi-365/02-xlookup": {
        "Soal1": '=XLOOKUP("K-108";A2:A11;B2:D11)',
        "Soal2": '=XLOOKUP("Intan";B2:B11;A2:A11)',
        "Soal3": "=XLOOKUP(D2:D11;F2:F5;G2:G5;;-1)",
        "Soal4": '=XLOOKUP("K-120";A2:A11;C2:C11;"Belum terdaftar")',
    },
    "modul-fondasi-365/03-ifs-switch": {
        "Soal1": '=IFS(C2:C11>=90;"Sangat baik";C2:C11>=80;"Baik";C2:C11>=70;"Cukup";TRUE;"Perlu pembinaan")',
        "Soal2": '=SWITCH(B2:B11;"JKT";"Jakarta";"BDG";"Bandung";"SBY";"Surabaya";"Lainnya")',
        "Soal3": '=IFS((C2:C11>=80)*(D2:D11>=3);"Promosi";C2:C11>=80;"Pertahankan";TRUE;"Bina")',
        "Soal4": "=IFS(D2:D11>=8;1000000;D2:D11>=5;750000;D2:D11>=3;500000;TRUE;0)",
    },
    "modul-fondasi-365/04-textjoin": {
        "Soal1": '=TRIM(A2:A11&" "&B2:B11)',
        "Soal2": '=TEXTJOIN(", ";TRUE;FILTER(A2:A11;C2:C11="Bandung"))',
        "Soal3": '=TEXTJOIN(", ";TRUE;SORT(UNIQUE(C2:C11)))',
        "Soal4": '="Tim Keuangan: "&TEXTJOIN(", ";TRUE;FILTER(A2:A11;D2:D11="Keuangan"))',
    },
    "modul-migrasi-365/01-vlookup-ke-xlookup": {
        "Soal1": '=XLOOKUP("B-102";A2:A11;D2:D11)',
        "Soal2": '=XLOOKUP("Susu UHT";B2:B11;A2:A11)',
        "Soal3": '=XLOOKUP("M-299";A2:A11;B2:B11;"Tidak ada")',
        "Soal4": "=XLOOKUP(300000;F2:F5;G2:G5;;-1)",
    },
    "modul-migrasi-365/02-cse-ke-dynamic-array": {
        "Soal1": "=SUM(C2:C11*D2:D11)",
        "Soal2": '=MAX(FILTER(C2:C11*D2:D11;B2:B11="Jawa Timur"))',
        "Soal3": "=ROWS(UNIQUE(A2:A11))",
        "Soal4": '=FILTER(A2:D11;B2:B11="Bali")',
    },
    "modul-migrasi-365/03-sumifs-unique-pivot": {
        "Soal1": "=HSTACK(UNIQUE(A2:A13);SUMIFS(D2:D13;A2:A13;UNIQUE(A2:A13)))",
        "Soal2": "=SORT(HSTACK(UNIQUE(B2:B13);SUMIFS(D2:D13;B2:B13;UNIQUE(B2:B13)));2;-1)",
        "Soal3": '=HSTACK(UNIQUE(A2:A13);SUMIFS(D2:D13;A2:A13;UNIQUE(A2:A13);C2:C13;"Feb"))',
        "Soal4": "=SUMIFS(D2:D13;A2:A13;UNIQUE(A2:A13);C2:C13;TRANSPOSE(UNIQUE(C2:C13)))",
    },
    "modul-fondasi-365/05-textsplit": {
        "Soal1": '=TEXTBEFORE(A2:A11;" ")',
        "Soal2": '=TEXTAFTER(D2:D11;"-";-1)',
        "Soal3": '=TEXTSPLIT(XLOOKUP("Citra Wulandari";A2:A11;C2:C11);", ")',
        "Soal4": '=SORT(UNIQUE(TEXTSPLIT(TEXTJOIN(", ";TRUE;C2:C11);;", ")))',
    },
    "modul-dynamic-arrays/01-spill": {
        "Soal1": "=C2:C11*(1+11%)",
        "Soal2": "=C2:C11*D2:D11",
        "Soal3": ("=UNIQUE(B2:B11)", "=COUNTIF(B2:B11;F2#)"),
        "Soal4": ("=FILTER(A2:D11;D2:D11<10)", "=ROWS(F2#)"),
    },
    "modul-dynamic-arrays/02-filter": {
        "Soal1": '=FILTER(A2:D11;B2:B11="Jawa Barat")',
        "Soal2": '=FILTER(A2:D11;(B2:B11="Jawa Barat")*(C2:C11>5000000))',
        "Soal3": '=SORT(FILTER(A2:D11;B2:B11="Jawa Timur");3;-1)',
        "Soal4": '=FILTER(A2:D11;B2:B11="Sumatera Utara";"Tidak ada data")',
    },
    "modul-dynamic-arrays/03-sort": {
        "Soal1": "=SORT(A2:D11;4;-1)",
        "Soal2": "=SORTBY(A2:D11;B2:B11;1;D2:D11;-1)",
        "Soal3": "=SORTBY(A2:D11;D2:D11/C2:C11;-1)",
        "Soal4": "=TAKE(SORT(A2:D11;4;-1);3)",
    },
    "modul-dynamic-arrays/04-unique": {
        "Soal1": "=UNIQUE(B2:B13)",
        "Soal2": "=SORT(UNIQUE(C2:C13))",
        "Soal3": "=UNIQUE(A2:A13;;TRUE)",
        "Soal4": "=HSTACK(UNIQUE(B2:B13);COUNTIF(B2:B13;UNIQUE(B2:B13)))",
    },
    "modul-dynamic-arrays/05-sequence": {
        "Soal1": "=SEQUENCE(ROWS(A2:A11))",
        "Soal2": "=SEQUENCE(10;1;101;2)",
        "Soal3": "=HSTACK(SEQUENCE(10);SORT(A2:C11;3;-1))",
        "Soal4": "=HSTACK(SEQUENCE(12);SEQUENCE(12;1;750000;750000))",
    },
    "modul-dynamic-arrays/06-vstack": {
        "Soal1": "=VSTACK(A2:C6;CHOOSECOLS(E2:G6;2;1;3))",
        "Soal2": '=FILTER(VSTACK(A2:C6;CHOOSECOLS(E2:G6;2;1;3));VSTACK(B2:B6;E2:E6)="Kopi")',
        "Soal3": "=TAKE(SORT(VSTACK(A2:C6;CHOOSECOLS(E2:G6;2;1;3));3;-1);3)",
        "Soal4": "=HSTACK(VSTACK(A2:A6;F2:F6);VSTACK(C2:C6;G2:G6))",
    },
    "modul-rumus-lanjutan/01-let-lambda": {
        "Soal1": "=LET(kotor;C2:C11*D2:D11;IF(kotor>=500000;kotor*90%;kotor))",
        "Soal2": "=LET(kotor;C2:C11*D2:D11;bersih;IF(kotor>=500000;kotor*90%;kotor);FILTER(HSTACK(A2:A11;bersih);bersih>=480000))",
        "Soal3": '=LAMBDA(qty;IFS(qty>=40;"Grosir";qty>=20;"Besar";TRUE;"Standar"))(C2:C11)',
        "Soal4": '=MAP(C2:C11;D2:D11;LAMBDA(q;h;IF(AND(q>=20;h>=20000);"Prioritas";"Biasa")))',
    },
    "modul-rumus-lanjutan/02-groupby": {
        "Soal1": "=GROUPBY(A2:A13;D2:D13;SUM)",
        "Soal2": "=GROUPBY(A2:B13;D2:D13;SUM;;0)",
        "Soal3": "=GROUPBY(A2:A13;D2:D13;SUM;;0;-2)",
        "Soal4": "=PIVOTBY(A2:A13;C2:C13;D2:D13;SUM)",
    },
    "modul-rumus-lanjutan/03-byrow": {
        "Soal1": "=BYROW(B2:E9;LAMBDA(r;SUM(r)))",
        "Soal2": "=BYROW(B2:E9;LAMBDA(r;SUM(--(r>=40))))",
        "Soal3": "=BYCOL(B2:E9;LAMBDA(c;SUM(c)))",
        "Soal4": "=SCAN(0;BYCOL(B2:E9;LAMBDA(c;SUM(c)));LAMBDA(a;v;a+v))",
    },
    "modul-rumus-lanjutan/04-regex": {
        "Soal1": r'=REGEXTEST(C2:C9;"^[^@\s]+@[^@\s]+\.[a-z]+$")',
        "Soal2": r'=IFNA(REGEXEXTRACT(B2:B9;"INV-\d+";0;1);"")',
        "Soal3": r'=IFNA(REGEXREPLACE(REGEXEXTRACT(B2:B9;"08\d{2}[- ]?\d{4}[- ]?\d{4}");"[- ]";"");"")',
        "Soal4": r'=REGEXREPLACE(C2:C9;"^([^@])[^@]*";"$1***")',
    },
    "modul-tanggal-waktu/01-dasar": {
        "Soal1": "=C2:C9+D2:D9",
        "Soal2": "=DATE(E2:E9;F2:F9;G2:G9)",
        "Soal3": "=DATE(E2:E9;F2:F9;G2:G9)-(C2:C9+D2:D9)",
        "Soal4": "=HSTACK(YEAR(C2:C9);MONTH(C2:C9))",
    },
    "modul-tanggal-waktu/02-eomonth": {
        "Soal1": "=EDATE(C2:C9;D2:D9)-1",
        "Soal2": "=EOMONTH(C2:C9;0)+1",
        "Soal3": "=EDATE(C7;SEQUENCE(D7;;0))",
        "Soal4": "=FILTER(A2:A9;(EDATE(C2:C9;D2:D9)-1>=DATE(2026;4;1))*(EDATE(C2:C9;D2:D9)-1<=DATE(2026;6;30)))",
    },
    "modul-tanggal-waktu/03-workday": {
        "Soal1": "=WORKDAY(B2:B9;C2:C9;E2:E6)",
        "Soal2": "=NETWORKDAYS(B2:B9;D2:D9;E2:E6)",
        "Soal3": "=NETWORKDAYS.INTL(B2:B9;D2:D9;11;E2:E6)",
        "Soal4": "=FILTER(A2:A9;WEEKDAY(B2:B9;2)>5)",
    },
    "modul-tanggal-waktu/04-jam": {
        "Soal1": "=MOD(D2:D11-C2:C11;1)",
        "Soal2": "=MOD(D2:D11-C2:C11;1)*24",
        "Soal3": "=LET(h;MOD(D2:D11-C2:C11;1)*24;IF(h>8;h-8;0))",
        "Soal4": "=GROUPBY(A2:A11;MOD(D2:D11-C2:C11;1)*24;SUM)",
    },
    "modul-angka-keuangan/01-pembulatan": {
        "Soal1": "=ROUND(B2:B9*C2:C9*(1-D2:D9);0)",
        "Soal2": "=CEILING(C2:C9*(1-D2:D9);500)",
        "Soal3": "=ROUNDUP(B2:B9/E2:E9;0)",
        "Soal4": "=SUM(ROUND(B2:B9*C2:C9*(1-D2:D9);0))",
    },    "modul-angka-keuangan/02-persen": {
        "Soal1": '=IFERROR(C2:C9/B2:B9-1;"Baru")',
        "Soal2": "=C2:C9/SUM(C2:C9)",
        "Soal3": "=FILTER(HSTACK(A2:A9;C2:C9/D2:D9);C2:C9>=D2:D9)",
        "Soal4": "=ROUND(C2:C9-C2:C9/(1+11%);0)",
    },
}

RUMUS_EN = {
    "modul-fondasi-365/01-table": {
        "Task1": "=SUM(Sales[Qty])",
        "Task2": "=Sales[Qty]*Sales[Price]",
        "Task3": '=FILTER(Sales,Sales[City]="Chicago")',
        "Task4": "=SORT(UNIQUE(Sales[City]))",
    },
    "modul-fondasi-365/02-xlookup": {
        "Task1": '=XLOOKUP("E-108",A2:A11,B2:D11)',
        "Task2": '=XLOOKUP("Isla",B2:B11,A2:A11)',
        "Task3": "=XLOOKUP(D2:D11,F2:F5,G2:G5,,-1)",
        "Task4": '=XLOOKUP("E-120",A2:A11,C2:C11,"Not registered")',
    },
    "modul-fondasi-365/03-ifs-switch": {
        "Task1": '=IFS(C2:C11>=90,"Excellent",C2:C11>=80,"Good",C2:C11>=70,"Fair",TRUE,"Needs coaching")',
        "Task2": '=SWITCH(B2:B11,"NYC","New York","BOS","Boston","CHI","Chicago","Other")',
        "Task3": '=IFS((C2:C11>=80)*(D2:D11>=3),"Promote",C2:C11>=80,"Retain",TRUE,"Coach")',
        "Task4": "=IFS(D2:D11>=8,1000,D2:D11>=5,750,D2:D11>=3,500,TRUE,0)",
    },
    "modul-fondasi-365/04-textjoin": {
        "Task1": '=TRIM(A2:A11&" "&B2:B11)',
        "Task2": '=TEXTJOIN(", ",TRUE,FILTER(A2:A11,C2:C11="Boston"))',
        "Task3": '=TEXTJOIN(", ",TRUE,SORT(UNIQUE(C2:C11)))',
        "Task4": '="Finance team: "&TEXTJOIN(", ",TRUE,FILTER(A2:A11,D2:D11="Finance"))',
    },
    "modul-fondasi-365/05-textsplit": {
        "Task1": '=TEXTBEFORE(A2:A11," ")',
        "Task2": '=TEXTAFTER(D2:D11,"-",-1)',
        "Task3": '=TEXTSPLIT(XLOOKUP("Chloe Park",A2:A11,C2:C11),", ")',
        "Task4": '=SORT(UNIQUE(TEXTSPLIT(TEXTJOIN(", ",TRUE,C2:C11),,", ")))',
    },
    "modul-dynamic-arrays/01-spill": {
        "Task1": "=C2:C11*(1+10%)",
        "Task2": "=C2:C11*D2:D11",
        "Task3": ("=UNIQUE(B2:B11)", "=COUNTIF(B2:B11,F2#)"),
        "Task4": ("=FILTER(A2:D11,D2:D11<10)", "=ROWS(F2#)"),
    },
    "modul-dynamic-arrays/02-filter": {
        "Task1": '=FILTER(A2:D11,B2:B11="Northeast")',
        "Task2": '=FILTER(A2:D11,(B2:B11="Northeast")*(C2:C11>5000))',
        "Task3": '=SORT(FILTER(A2:D11,B2:B11="Midwest"),3,-1)',
        "Task4": '=FILTER(A2:D11,B2:B11="South","No data")',
    },
    "modul-dynamic-arrays/03-sort": {
        "Task1": "=SORT(A2:D11,4,-1)",
        "Task2": "=SORTBY(A2:D11,B2:B11,1,D2:D11,-1)",
        "Task3": "=SORTBY(A2:D11,D2:D11/C2:C11,-1)",
        "Task4": "=TAKE(SORT(A2:D11,4,-1),3)",
    },
    "modul-dynamic-arrays/04-unique": {
        "Task1": "=UNIQUE(B2:B13)",
        "Task2": "=SORT(UNIQUE(C2:C13))",
        "Task3": "=UNIQUE(A2:A13,,TRUE)",
        "Task4": "=HSTACK(UNIQUE(B2:B13),COUNTIF(B2:B13,UNIQUE(B2:B13)))",
    },
    "modul-dynamic-arrays/05-sequence": {
        "Task1": "=SEQUENCE(ROWS(A2:A11))",
        "Task2": "=SEQUENCE(10,1,101,2)",
        "Task3": "=HSTACK(SEQUENCE(10),SORT(A2:C11,3,-1))",
        "Task4": "=HSTACK(SEQUENCE(12),SEQUENCE(12,1,250,250))",
    },
    "modul-dynamic-arrays/06-vstack": {
        "Task1": "=VSTACK(A2:C6,CHOOSECOLS(E2:G6,2,1,3))",
        "Task2": '=FILTER(VSTACK(A2:C6,CHOOSECOLS(E2:G6,2,1,3)),VSTACK(B2:B6,E2:E6)="Coffee")',
        "Task3": "=TAKE(SORT(VSTACK(A2:C6,CHOOSECOLS(E2:G6,2,1,3)),3,-1),3)",
        "Task4": "=HSTACK(VSTACK(A2:A6,F2:F6),VSTACK(C2:C6,G2:G6))",
    },
    "modul-migrasi-365/01-vlookup-ke-xlookup": {
        "Task1": '=XLOOKUP("B-102",A2:A11,D2:D11)',
        "Task2": '=XLOOKUP("Whole milk",B2:B11,A2:A11)',
        "Task3": '=XLOOKUP("D-299",A2:A11,B2:B11,"Not found")',
        "Task4": "=XLOOKUP(60,F2:F5,G2:G5,,-1)",
    },
    "modul-migrasi-365/02-cse-ke-dynamic-array": {
        "Task1": "=SUM(C2:C11*D2:D11)",
        "Task2": '=MAX(FILTER(C2:C11*D2:D11,B2:B11="Midwest"))',
        "Task3": "=ROWS(UNIQUE(A2:A11))",
        "Task4": '=FILTER(A2:D11,B2:B11="West")',
    },
    "modul-migrasi-365/03-sumifs-unique-pivot": {
        "Task1": "=HSTACK(UNIQUE(A2:A13),SUMIFS(D2:D13,A2:A13,UNIQUE(A2:A13)))",
        "Task2": "=SORT(HSTACK(UNIQUE(B2:B13),SUMIFS(D2:D13,B2:B13,UNIQUE(B2:B13))),2,-1)",
        "Task3": '=HSTACK(UNIQUE(A2:A13),SUMIFS(D2:D13,A2:A13,UNIQUE(A2:A13),C2:C13,"Feb"))',
        "Task4": "=SUMIFS(D2:D13,A2:A13,UNIQUE(A2:A13),C2:C13,TRANSPOSE(UNIQUE(C2:C13)))",
    },
    "modul-rumus-lanjutan/01-let-lambda": {
        "Task1": "=LET(gross,C2:C11*D2:D11,IF(gross>=500,gross*90%,gross))",
        "Task2": "=LET(gross,C2:C11*D2:D11,net,IF(gross>=500,gross*90%,gross),FILTER(HSTACK(A2:A11,net),net>=480))",
        "Task3": '=LAMBDA(qty,IFS(qty>=40,"Bulk",qty>=20,"Large",TRUE,"Standard"))(C2:C11)',
        "Task4": '=MAP(C2:C11,D2:D11,LAMBDA(q,p,IF(AND(q>=20,p>=20),"Priority","Normal")))',
    },
    "modul-rumus-lanjutan/02-groupby": {
        "Task1": "=GROUPBY(A2:A13,D2:D13,SUM)",
        "Task2": "=GROUPBY(A2:B13,D2:D13,SUM,,0)",
        "Task3": "=GROUPBY(A2:A13,D2:D13,SUM,,0,-2)",
        "Task4": "=PIVOTBY(A2:A13,C2:C13,D2:D13,SUM)",
    },
    "modul-rumus-lanjutan/03-byrow": {
        "Task1": "=BYROW(B2:E9,LAMBDA(r,SUM(r)))",
        "Task2": "=BYROW(B2:E9,LAMBDA(r,SUM(--(r>=40))))",
        "Task3": "=BYCOL(B2:E9,LAMBDA(c,SUM(c)))",
        "Task4": "=SCAN(0,BYCOL(B2:E9,LAMBDA(c,SUM(c))),LAMBDA(a,v,a+v))",
    },
    "modul-rumus-lanjutan/04-regex": {
        "Task1": r'=REGEXTEST(C2:C9,"^[^@\s]+@[^@\s]+\.[a-z]+$")',
        "Task2": r'=IFNA(REGEXEXTRACT(B2:B9,"INV-\d+",0,1),"")',
        "Task3": r'=IFNA(REGEXREPLACE(REGEXEXTRACT(B2:B9,"08\d{2}[- ]?\d{4}[- ]?\d{4}"),"[- ]",""),"")',
        "Task4": r'=REGEXREPLACE(C2:C9,"^([^@])[^@]*","$1***")',
    },
    "modul-tanggal-waktu/01-dasar": {
        "Task1": "=C2:C9+D2:D9",
        "Task2": "=DATE(E2:E9,F2:F9,G2:G9)",
        "Task3": "=DATE(E2:E9,F2:F9,G2:G9)-(C2:C9+D2:D9)",
        "Task4": "=HSTACK(YEAR(C2:C9),MONTH(C2:C9))",
    },
    "modul-tanggal-waktu/02-eomonth": {
        "Task1": "=EDATE(C2:C9,D2:D9)-1",
        "Task2": "=EOMONTH(C2:C9,0)+1",
        "Task3": "=EDATE(C7,SEQUENCE(D7,,0))",
        "Task4": "=LET(ends,EDATE(C2:C9,D2:D9)-1,FILTER(A2:A9,(ends>=DATE(2026,4,1))*(ends<=DATE(2026,6,30))))",
    },
    "modul-tanggal-waktu/03-workday": {
        "Task1": "=WORKDAY(B2:B9,C2:C9,E2:E6)",
        "Task2": "=NETWORKDAYS(B2:B9,D2:D9,E2:E6)",
        "Task3": '=NETWORKDAYS.INTL(B2:B9,D2:D9,"0000001",E2:E6)',
        "Task4": "=FILTER(A2:A9,WEEKDAY(B2:B9,2)>5)",
    },
    "modul-tanggal-waktu/04-jam": {
        "Task1": "=MOD(D2:D11-C2:C11,1)",
        "Task2": "=MOD(D2:D11-C2:C11,1)*24",
        "Task3": "=LET(h,MOD(D2:D11-C2:C11,1)*24,IF(h>8,h-8,0))",
        "Task4": "=GROUPBY(A2:A11,MOD(D2:D11-C2:C11,1)*24,SUM)",
    },
    "modul-angka-keuangan/01-pembulatan": {
        "Task1": "=ROUND(B2:B9*C2:C9*(1-D2:D9),2)",
        "Task2": "=CEILING(C2:C9*(1-D2:D9),0.05)",
        "Task3": "=ROUNDUP(B2:B9/E2:E9,0)",
        "Task4": "=SUM(ROUND(B2:B9*C2:C9*(1-D2:D9),2))",
    },    "modul-angka-keuangan/02-persen": {
        "Task1": '=IFERROR(C2:C9/B2:B9-1,"New")',
        "Task2": "=C2:C9/SUM(C2:C9)",
        "Task3": "=FILTER(HSTACK(A2:A9,C2:C9/D2:D9),C2:C9>=D2:D9)",
        "Task4": "=ROUND(C2:C9-C2:C9/(1+10%),2)",
    },
}
RUMUS_PROYEK = {"en": RUMUS_EN, "id": RUMUS_ID}

# VLOOKUP tanpa argumen keempat (pencocokan perkiraan) pada kode yang TIDAK urut, data pelajaran
# VLOOKUP → XLOOKUP. Hasil dicatat dari Excel desktop 365 (build 20729), 2026-12-07; mesin harus sama
# karena kartu memperagakan harga yang salah ini.
VLOOKUP_PERKIRAAN_EXCEL = {
    "B-104": 38000, "B-101": 38000, "M-203": 12000, "B-102": 38000, "M-201": 9000, "K-301": 38000,
    "M-202": 12000, "K-302": 38000, "B-103": 38000, "K-303": 38000, "A-000": "#N/A", "B-100": "#N/A",
    "C-500": 38000, "L-999": 38000, "Z-999": 12000,
}


def folder_pelajaran():
    """Folder konten per bahasa: content/<modul>/<pelajaran>/<bahasa>/."""
    return sorted(p.parent for p in KONTEN.glob("*/*/*/kartu.yaml"))


def nama_folder(f: Path) -> str:
    return f"{f.parent.name}/{f.name}"


def data_soal(folder: Path):
    ws = load_workbook(folder / "soal.xlsx")["Data"]
    return [[c for c in row] for row in ws.iter_rows(values_only=True) if any(v is not None for v in row[:4])]


def test_ada_pelajaran_kartu():
    nama = {f.parent.relative_to(KONTEN).as_posix() for f in folder_pelajaran()}
    assert {"modul-dynamic-arrays/01-spill", "modul-dynamic-arrays/02-filter", "modul-dynamic-arrays/03-sort", "modul-dynamic-arrays/04-unique", "modul-dynamic-arrays/05-sequence", "modul-dynamic-arrays/06-vstack", "modul-fondasi-365/01-table", "modul-fondasi-365/02-xlookup", "modul-fondasi-365/03-ifs-switch", "modul-fondasi-365/04-textjoin", "modul-fondasi-365/05-textsplit", "modul-migrasi-365/01-vlookup-ke-xlookup", "modul-migrasi-365/02-cse-ke-dynamic-array", "modul-migrasi-365/03-sumifs-unique-pivot", "modul-rumus-lanjutan/01-let-lambda", "modul-rumus-lanjutan/02-groupby", "modul-rumus-lanjutan/03-byrow", "modul-rumus-lanjutan/04-regex", "modul-tanggal-waktu/01-dasar", "modul-tanggal-waktu/02-eomonth", "modul-tanggal-waktu/03-workday", "modul-tanggal-waktu/04-jam"} <= nama


@pytest.mark.parametrize("folder", folder_pelajaran(), ids=nama_folder)
def test_data_kartu_sama_dengan_file_soal(folder):
    kartu = yaml.safe_load((folder / "kartu.yaml").read_text(encoding="utf-8"))
    soal = [row[: len(kartu["data"][0])] for row in data_soal(folder)]
    # tanggal/jam dibandingkan sebagai nomor seri: YAML memberi date/"08:30", openpyxl memberi datetime/time (ADR 0015)
    assert seri_baris(kartu["data"], kartu.get("format"), lewati_judul=True) == seri_baris(soal, None),         "data di kartu.yaml harus sama dengan lembar Data di soal.xlsx"


@pytest.mark.skipif(not NODE, reason="Node.js tidak tersedia")
def test_kartu_dan_mesin_lewat_node():
    pelajaran, kasus = [], []
    for folder in folder_pelajaran():
        rel, bahasa = folder.parent.relative_to(KONTEN).as_posix(), folder.name
        k = yaml.safe_load((folder / "kartu.yaml").read_text(encoding="utf-8"))
        k["data"] = seri_baris(k["data"], k.get("format"), lewati_judul=True)  # seperti app/konten.py (ADR 0015)
        pelajaran.append({"id": f"{rel}/{bahasa}", "data": k["data"], "format": k.get("format"), "tabel": k.get("tabel"), "kartu": k["kartu"]})
        kunci = muat_kunci(folder / "kunci.yaml")
        for s in kunci["soal"]:
            rumus = RUMUS_PROYEK[bahasa].get(rel, {}).get(s["lembar"])
            assert rumus, f"rumus acuan proyek {rel} ({bahasa}) {s['lembar']} belum didaftarkan di test_kartu.py"
            dasar, rumus = rumus if isinstance(rumus, tuple) else (None, rumus)
            kasus.append({"nama": f"{rel}/{bahasa} {s['lembar']}", "data": k["data"], "format": k.get("format"), "rumus": rumus, "dasar": dasar, "tabel": k.get("tabel"),
                          "harap": s["hasil_diharapkan"]})
    data_vlookup = next(p["data"] for p in pelajaran if p["id"].endswith("01-vlookup-ke-xlookup/id"))
    for kode, harap in VLOOKUP_PERKIRAAN_EXCEL.items():
        kasus.append({"nama": f"VLOOKUP perkiraan {kode} (Excel 365)", "data": data_vlookup,
                      "rumus": f'=IFERROR(VLOOKUP("{kode}";A2:D11;4);"#N/A")', "dasar": None, "tabel": None, "harap": [[harap]]})
    out = subprocess.run([NODE, str(AKAR / "tests" / "cek_kartu.cjs")], input=json.dumps({"pelajaran": pelajaran, "kasus_mesin": kasus}),
                         capture_output=True, text=True, encoding="utf-8", timeout=60)
    assert out.returncode == 0, out.stderr
    hasil = json.loads(out.stdout)
    assert hasil["jumlah_cek"] > 30
    assert hasil["galat"] == [], "\n".join(hasil["galat"])


def _pelajaran_banyak_bahasa():
    """Folder pelajaran yang kontennya ada di lebih dari satu bahasa."""
    induk: dict[Path, list[Path]] = {}
    for f in folder_pelajaran():
        induk.setdefault(f.parent, []).append(f)
    return [v for v in induk.values() if len(v) > 1]


def _ringkas_struktur(folder: Path) -> dict:
    kartu = yaml.safe_load((folder / "kartu.yaml").read_text(encoding="utf-8"))
    kunci = yaml.safe_load((folder / "kunci.yaml").read_text(encoding="utf-8"))
    return {
        "kartu": [(k["jenis"], bool(k.get("lembar")), sorted(k.get("wajib_fungsi", []))) for k in kartu["kartu"]],
        "ukuran_data": (len(kartu["data"]), len(kartu["data"][0])),
        # nama lembar boleh berbeda (Soal1/Task1); progres memakai urutan soal (ADR 0012)
        "soal": [(s.get("sel", "A5"), s.get("sel_bantu"), s["wajib_fungsi"], bool(s.get("urutan_penting")),
                  len(s["hasil_diharapkan"]), len(s["hasil_diharapkan"][0]))
                 for s in kunci["soal"]],
    }


@pytest.mark.parametrize("folder", _pelajaran_banyak_bahasa(), ids=lambda v: v[0].parent.name)
def test_struktur_sama_antarbahasa(folder):
    """Versi bahasa sebuah pelajaran boleh berbeda teks dan data, tapi tidak struktur (docs/specs/i18n.md)."""
    acuan, *lain = folder
    for f in lain:
        assert _ringkas_struktur(f) == _ringkas_struktur(acuan), f"{f.name} berbeda struktur dengan {acuan.name}"


def test_setiap_pelajaran_kurikulum_punya_konten_lengkap():
    """Folder bahasa yang ada harus berisi ketiga berkas; folder setengah jadi tidak boleh diam-diam diabaikan."""
    for d in KONTEN.glob("*/*/*/"):
        if d.name in ("en", "id"):
            hilang = [b for b in ("kartu.yaml", "soal.xlsx", "kunci.yaml") if not (d / b).is_file()]
            assert not hilang, f"{d.relative_to(KONTEN).as_posix()} belum lengkap: {hilang}"


# ---------- mesin: LET, LAMBDA, MAP, AND/OR (docs/specs/pelajaran-let-lambda.md) ----------
KASUS_LET_LAMBDA = [
    ("=LET(x,5,x*2)", [[10]]),
    ("=LET(x,2,y,x*3,x+y)", [[8]]),                            # nama berikutnya memakai nama sebelumnya
    ("=LET(f,LAMBDA(x,x*2),f(C2))", [[24]]),                   # LAMBDA disimpan di LET lalu dipanggil
    ("=LET(k,3,f,LAMBDA(x,x*k),k,100,f(2))", [[6]]),           # closure: k saat LAMBDA dibuat
    ("=LAMBDA(a,b,a+b)(1,2)", [[3]]),
    ("=MAP(C2:C3,D2:D3,LAMBDA(q,p,q*p))", [[300], [540]]),
    ("=AND(C2:C11>=20,D2:D11>=20)", [[False]]),                # AND merangkum semua nilai
    ("=OR(C2:C11>=50)", [[True]]),
    ("=LET(sum,5,SUM(sum,1))", [[6]]),                         # nama tidak menutupi fungsi bawaan
    ("=LAMBDA(x,x*2)", "#CALC!"),
    ("=LAMBDA(x,y,x+y)(1)", "#VALUE!"),
    ("=LET(tax1,5,tax1)", "#NAME?"),
    ("=LET(gros,1,gross)", "#NAME?"),
    ("=LET(x,5)", "#ERR"),
    ("=MAP(C2:C3,LAMBDA(q,C2:C3))", "#CALC!"),
    ("=MAP(C2:C3,LAMBDA(a,b,a))", "#VALUE!"),
]


@pytest.mark.skipif(not NODE, reason="Node.js tidak tersedia")
def test_mesin_let_lambda():
    data = yaml.safe_load((KONTEN / "modul-rumus-lanjutan" / "01-let-lambda" / "en" / "kartu.yaml").read_text(encoding="utf-8"))["data"]
    js = ("const M=require(process.argv[1]);const k=JSON.parse(require('fs').readFileSync(0,'utf8'));"
          "const g=M.gridPelajaran(k.data,20,10);"
          "process.stdout.write(JSON.stringify(k.rumus.map(r=>{const h=M.hitung(r,g);return h.err?h.err.code:h.res.d;})));")
    out = subprocess.run([NODE, "-e", js, str(AKAR / "app" / "static" / "mesin-rumus.js")],
                         input=json.dumps({"data": data, "rumus": [r for r, _ in KASUS_LET_LAMBDA]}),
                         capture_output=True, text=True, encoding="utf-8", timeout=30)
    assert out.returncode == 0, out.stderr
    for (rumus, harap), hasil in zip(KASUS_LET_LAMBDA, json.loads(out.stdout)):
        assert hasil == harap, rumus


# ---------- mesin: TEXTBEFORE, TEXTAFTER, TEXTSPLIT (docs/specs/pelajaran-textsplit.md) ----------
KASUS_TEKS = [
    ('=TEXTBEFORE(A10," ")', [["Isla"]]),
    ('=TEXTAFTER(A10," ")', [["Mae Novak"]]),
    ('=TEXTAFTER(A10," ",-1)', [["Novak"]]),                   # dari belakang
    ('=TEXTBEFORE(D2,"-",-1)', [["NYC-2019"]]),
    ('=TEXTAFTER(D2,"-",2)', [["0042"]]),                      # tetap teks, nol di depan tidak hilang
    ('=TEXTBEFORE(D2:D3,"_")', [["#N/A"], ["#N/A"]]),          # pemisah tidak ada
    ('=TEXTBEFORE(D2,"_",,,,"none")', [["none"]]),             # if_not_found
    ('=TEXTAFTER("ABCabc","b")', [["c"]]),                     # peka huruf besar/kecil
    ('=TEXTAFTER("ABCabc","b",1,1)', [["Cabc"]]),              # match_mode 1
    ('=TEXTBEFORE("a-b","-",2,,1)', [["a-b"]]),                # match_end: akhir teks dianggap pemisah
    ('=TEXTBEFORE(A2,"")', [[""]]),
    ('=TEXTAFTER(A2,"")', [["Alex Morgan"]]),
    ('=TEXTBEFORE(A2," ",0)', "#VALUE!"),
    ('=TEXTSPLIT(C3,", ")', [["Python", "Excel", "Power BI"]]),
    ('=TEXTSPLIT(C3,,", ")', [["Python"], ["Excel"], ["Power BI"]]),
    ('=TEXTSPLIT("a,b;c",",",";")', [["a", "b"], ["c", "#N/A"]]),
    ('=TEXTSPLIT("a,b;c",",",";",,,"-")', [["a", "b"], ["c", "-"]]),
    ('=TEXTSPLIT("a,,b",",")', [["a", "", "b"]]),
    ('=TEXTSPLIT("a,,b",",",,TRUE)', [["a", "b"]]),
    ('=TEXTSPLIT("aXbxc","x",,,1)', [["a", "b", "c"]]),
    ('=TEXTSPLIT(C2:C4,", ")', [["Excel"], ["Python"], ["Excel"]]),  # rentang: bagian pertama tiap sel
    ('=TEXTSPLIT("a")', "#ERR"),
]


@pytest.mark.skipif(not NODE, reason="Node.js tidak tersedia")
def test_mesin_textsplit():
    data = yaml.safe_load((KONTEN / "modul-fondasi-365" / "05-textsplit" / "en" / "kartu.yaml").read_text(encoding="utf-8"))["data"]
    js = ("const M=require(process.argv[1]);const k=JSON.parse(require('fs').readFileSync(0,'utf8'));"
          "const g=M.gridPelajaran(k.data,20,10);"
          "process.stdout.write(JSON.stringify(k.rumus.map(r=>{const h=M.hitung(r,g);return h.err?h.err.code:h.res.d;})));")
    out = subprocess.run([NODE, "-e", js, str(AKAR / "app" / "static" / "mesin-rumus.js")],
                         input=json.dumps({"data": data, "rumus": [r for r, _ in KASUS_TEKS]}),
                         capture_output=True, text=True, encoding="utf-8", timeout=30)
    assert out.returncode == 0, out.stderr
    for (rumus, harap), hasil in zip(KASUS_TEKS, json.loads(out.stdout)):
        assert hasil == harap, rumus


KASUS_GROUPBY = [
    ("=GROUPBY(A2:A13,D2:D13,SUM)", [["North", 370], ["South", 360], ["West", 465], ["Total", 1195]]),
    ("=GROUPBY(A1:A13,D1:D13,MAX)", [["Region", "Units"], ["North", 140], ["South", 110], ["West", 150], ["Total", 150]]),  # judul terdeteksi
    ("=GROUPBY(A2:A13,D2:D13,SUM,3,0)", [["North", 120], ["North", 250], ["South", 360], ["West", 465]]),  # baris pertama dipakai sebagai judul
    ("=GROUPBY(B2:B13,D2:D13,AVERAGE,,-1)", [["Total", 1195 / 12], ["Coffee", 125], ["Tea", 445 / 6]]),  # total dari semua baris
    ("=GROUPBY(A2:B13,D2:D13,SUM,,0,-3)", [["West", "Coffee", 280], ["North", "Coffee", 260], ["South", "Coffee", 210],
                                           ["West", "Tea", 185], ["South", "Tea", 150], ["North", "Tea", 110]]),
    ('=GROUPBY(A2:A13,D2:D13,COUNT,,0,,B2:B13="Tea")', [["North", 2], ["South", 2], ["West", 2]]),
    ("=GROUPBY(A2:A13,D2:D13,LAMBDA(x,MAX(x)-MIN(x)),,0)", [["North", 90], ["South", 40], ["West", 60]]),
    ("=GROUPBY(A2:A13,C2:D13,COUNTA,,0)", [["North", 4, 4], ["South", 4, 4], ["West", 4, 4]]),  # beberapa kolom nilai
    ("=GROUPBY(A2:A13,D2:D12,SUM)", "#VALUE!"),
    ("=GROUPBY(A2:A13,D2:D13,SUM(D2:D13))", "#VALUE!"),
    ("=GROUPBY(A2:B13,D2:D13,SUM,,2)", "#VALUE!"),                      # subtotal belum didukung
    ("=SUM", "#CALC!"),
    ("=PIVOTBY(A2:A13,C2:C13,D2:D13,SUM)", [["", "Q1", "Q2", "Total"], ["North", 170, 200, 370], ["South", 180, 180, 360],
                                            ["West", 220, 245, 465], ["Total", 570, 625, 1195]]),
    ("=PIVOTBY(A2:A13,C2:C13,D2:D13,SUM,,0,-4,-1)", [["", "Total", "Q1", "Q2"], ["West", 465, 220, 245], ["North", 370, 170, 200],
                                                    ["South", 360, 180, 180]]),
    ('=PIVOTBY(A2:A13,B2:B13,D2:D13,SUM,,0,,0,,C2:C13="Q1")', [["", "Coffee", "Tea"], ["North", 120, 50], ["South", 100, 80],
                                                              ["West", 130, 90]]),
    ("=PIVOTBY(A1:A13,C1:C13,D1:D13,SUM)", "#VALUE!"),                  # judul di hasil PIVOTBY belum didukung
]


@pytest.mark.skipif(not NODE, reason="Node.js tidak tersedia")
def test_mesin_groupby():
    data = yaml.safe_load((KONTEN / "modul-rumus-lanjutan" / "02-groupby" / "en" / "kartu.yaml").read_text(encoding="utf-8"))["data"]
    js = ("const M=require(process.argv[1]);const k=JSON.parse(require('fs').readFileSync(0,'utf8'));"
          "const g=M.gridPelajaran(k.data,20,10);"
          "process.stdout.write(JSON.stringify(k.rumus.map(r=>{const h=M.hitung(r,g);return h.err?h.err.code:h.res.d;})));")
    out = subprocess.run([NODE, "-e", js, str(AKAR / "app" / "static" / "mesin-rumus.js")],
                         input=json.dumps({"data": data, "rumus": [r for r, _ in KASUS_GROUPBY]}),
                         capture_output=True, text=True, encoding="utf-8", timeout=30)
    assert out.returncode == 0, out.stderr
    for (rumus, harap), hasil in zip(KASUS_GROUPBY, json.loads(out.stdout)):
        if isinstance(harap, list):
            assert len(hasil) == len(harap), rumus
            for a, b in zip(hasil, harap):
                assert a == pytest.approx(b), rumus
        else:
            assert hasil == harap, rumus


def test_daftar_uji_excel_mutakhir():
    """docs/uji-excel.md dibuat dari RUMUS_PROYEK; harus ikut diperbarui bila rumus atau kunci berubah."""
    import sys
    out = subprocess.run([sys.executable, str(AKAR / "scripts" / "buat_daftar_uji.py"), "--cek"],
                         capture_output=True, text=True, encoding="utf-8", timeout=60, cwd=AKAR)
    assert out.returncode == 0, out.stderr or out.stdout


KASUS_BYROW = [
    ("=BYROW(B2:E9,LAMBDA(r,SUM(r)))", [[178], [153], [213], [125], [176], [155], [217], [118]]),
    ("=BYROW(B2:E9,MAX)", [[51], [45], [60], [36], [52], [45], [58], [35]]),           # nama fungsi sebagai LAMBDA
    ("=BYROW(B2:E9,LAMBDA(r,SUM(--(r>=40))))", [[3], [2], [4], [0], [3], [2], [4], [0]]),
    ("=BYCOL(B2:E9,LAMBDA(c,MIN(c)))", [[25, 30, 28, 30]]),
    ("=BYROW(B2:E9,LAMBDA(r,r*2))", "#CALC!"),                                         # bukan satu nilai per baris
    ("=BYCOL(B2:E9,LAMBDA(c,c))", "#CALC!"),
    ("=BYROW(B2:E9,LAMBDA(a,b,a))", "#VALUE!"),                                        # parameter harus satu
    ("=BYROW(B2:E9)", "#ERR"),
    ("=SCAN(0,B2:E2,LAMBDA(a,v,a+v))", [[42, 80, 131, 178]]),
    ("=SCAN(,B2:B4,LAMBDA(a,v,a+v))", [[42], [77], [127]]),                           # initial_value kosong
    ('=SCAN("",A2:A3,LAMBDA(a,v,a&v))', [["Alex"], ["AlexBella"]]),
    ("=SCAN(0,B2:E2,LAMBDA(a,v,HSTACK(a,v)))", "#CALC!"),                             # langkah SCAN harus satu nilai
    ("=SCAN(0,B2:E2,LAMBDA(a,a))", "#VALUE!"),
    ("=REDUCE(0,B2:E2,LAMBDA(a,v,a+v))", [[178]]),
    ("=REDUCE(,B2:E9,LAMBDA(a,v,a+v))", [[1335]]),
    ("=REDUCE(0,B2:E9,LAMBDA(a,v,IF(v>=50,a+1,a)))", [[8]]),
    ("=REDUCE(A2,A3:A4,LAMBDA(a,v,VSTACK(a,v)))", [["Alex"], ["Bella"], ["Chloe"]]),  # akumulator array
    ("=SCAN(0,BYCOL(B2:E9,LAMBDA(c,SUM(c))),LAMBDA(a,v,a+v))", [[315, 634, 969, 1335]]),
]


@pytest.mark.skipif(not NODE, reason="Node.js tidak tersedia")
def test_mesin_byrow_scan_reduce():
    data = yaml.safe_load((KONTEN / "modul-rumus-lanjutan" / "03-byrow" / "en" / "kartu.yaml").read_text(encoding="utf-8"))["data"]
    js = ("const M=require(process.argv[1]);const k=JSON.parse(require('fs').readFileSync(0,'utf8'));"
          "const g=M.gridPelajaran(k.data,20,10);"
          "process.stdout.write(JSON.stringify(k.rumus.map(r=>{const h=M.hitung(r,g);return h.err?h.err.code:h.res.d;})));")
    out = subprocess.run([NODE, "-e", js, str(AKAR / "app" / "static" / "mesin-rumus.js")],
                         input=json.dumps({"data": data, "rumus": [r for r, _ in KASUS_BYROW]}),
                         capture_output=True, text=True, encoding="utf-8", timeout=30)
    assert out.returncode == 0, out.stderr
    for (rumus, harap), hasil in zip(KASUS_BYROW, json.loads(out.stdout)):
        assert hasil == harap, rumus


KASUS_FUNGSI_TAMBAHAN = [
    ('=XMATCH("Chloe",A2:A9)', [[3]]),
    ('=XMATCH("chl*",A2:A9,2)', [[3]]),                    # wildcard
    ("=XMATCH(40,B2:B9,1)", [[1]]),                        # persis atau berikutnya yang lebih besar (42)
    ("=XMATCH(40,B2:B9,-1)", [[2]]),                       # persis atau berikutnya yang lebih kecil (35)
    ('=XMATCH("Apr",A1:E1)', [[5]]),                       # baris
    ("=XMATCH(A3:A4,A2:A9)", [[2], [3]]),                  # beberapa nilai sekaligus
    ('=XMATCH("Zed",A2:A9)', "#N/A"),
    ("=CHOOSEROWS(A2:E9,1,-1)", [["Alex", 42, 38, 51, 47], ["Henry", 25, 30, 28, 35]]),
    ("=CHOOSEROWS(A2:B9,SEQUENCE(2))", [["Alex", 42], ["Bella", 35]]),
    ("=CHOOSEROWS(A2:E9,9)", "#VALUE!"),
    ("=MAKEARRAY(2,3,LAMBDA(r,c,r*c))", [[1, 2, 3], [2, 4, 6]]),
    ("=MAKEARRAY(2,2,LAMBDA(r,c,SEQUENCE(2)))", "#CALC!"),
    ("=MAKEARRAY(2,2,LAMBDA(r,r))", "#VALUE!"),
    ("=MAKEARRAY(0,2,LAMBDA(r,c,1))", "#VALUE!"),
    ("=PERCENTOF(B2:B3,B2:B3)", [[1]]),
    ("=PERCENTOF(B2,0)", "#DIV/0!"),
    ("={1,2;3,4}*10", [[10, 20], [30, 40]]),               # konstanta array: , kolom, ; baris
    (r"={1\2;3\4}", [[1, 2], [3, 4]]),                    # \ juga pemisah kolom
    ('={"a",TRUE;-1.5,FALSE}', [["a", True], [-1.5, False]]),
    ("={1,2;3}", "#ERR"),
    ("={1,,2}", "#ERR"),
    ("={A1}", "#ERR"),
    ("=CHOOSEROWS(A2:B9,{1,3})", [["Alex", 42], ["Chloe", 50]]),
    ("=CHOOSECOLS(A2:E3,{1,5})", [["Alex", 47], ["Bella", 45]]),
    ("=INDEX(A2:A9,XMATCH(MAX(B2:B9),B2:B9))", [["Grace"]]),
    ("=INDEX(A2:E9,3,5)", [[60]]),
    ("=INDEX(A2:C3,0,2)", [[42], [35]]),
    ("=INDEX(A2:E9,2,0)", [["Bella", 35, 40, 33, 45]]),
    ("=INDEX(A1:E1,3)", [["Feb"]]),                         # satu baris: angka kedua = kolom
    ("=INDEX(A2:E9,10,1)", "#REF!"),
    ('=TEXTSPLIT("a,b;c",{",",";"})', [["a", "b", "c"]]),   # beberapa pemisah
    ('=XLOOKUP(2,{1,2,3},{"x","y","z"})', [["y"]]),
]


@pytest.mark.skipif(not NODE, reason="Node.js tidak tersedia")
def test_mesin_xmatch_chooserows_makearray_percentof():
    data = yaml.safe_load((KONTEN / "modul-rumus-lanjutan" / "03-byrow" / "en" / "kartu.yaml").read_text(encoding="utf-8"))["data"]
    js = ("const M=require(process.argv[1]);const k=JSON.parse(require('fs').readFileSync(0,'utf8'));"
          "const g=M.gridPelajaran(k.data,20,10);"
          "process.stdout.write(JSON.stringify(k.rumus.map(r=>{const h=M.hitung(r,g);return h.err?h.err.code:h.res.d;})));")
    out = subprocess.run([NODE, "-e", js, str(AKAR / "app" / "static" / "mesin-rumus.js")],
                         input=json.dumps({"data": data, "rumus": [r for r, _ in KASUS_FUNGSI_TAMBAHAN]}),
                         capture_output=True, text=True, encoding="utf-8", timeout=30)
    assert out.returncode == 0, out.stderr
    for (rumus, harap), hasil in zip(KASUS_FUNGSI_TAMBAHAN, json.loads(out.stdout)):
        assert hasil == harap, rumus


KASUS_REGEX = [
    (r'=REGEXTEST(B2:B4,"INV-\d+")', [[True], [False], [True]]),                 # bawaan peka huruf besar/kecil
    (r'=REGEXTEST(B2:B4,"INV-\d+",1)', [[True], [True], [True]]),
    (r'=REGEXTEST(B3,"(?i)inv-\d+")', [[True]]),
    (r'=REGEXTEST(B2,"(")', "#VALUE!"),                                          # pola tidak sah
    (r'=REGEXTEST(B2,"x",2)', "#VALUE!"),
    (r'=REGEXEXTRACT(B2,"\d+")', [["1023"]]),                                    # selalu teks
    (r'=REGEXEXTRACT(B6,"INV-\d+",1)', [["INV-1150"], ["INV-1151"]]),           # semua kecocokan
    (r'=REGEXEXTRACT(B2,"(\d{4})-(\d{4})",2)', [["0812", "3456"]]),             # grup tangkap
    (r'=REGEXEXTRACT(B5,"\d+")', "#N/A"),
    (r'=REGEXEXTRACT(B4:B5,"INV-\d+")', [["INV-1102"], ["#N/A"]]),
    (r'=REGEXEXTRACT(B2,"x",3)', "#VALUE!"),
    (r'=REGEXREPLACE(B6,"INV","X")', [["X-1150 and X-1151 paid"]]),
    (r'=REGEXREPLACE(B6,"INV","X",1)', [["X-1150 and INV-1151 paid"]]),
    (r'=REGEXREPLACE(B6,"INV","X",-1)', [["INV-1150 and X-1151 paid"]]),
    (r'=REGEXREPLACE(B6,"INV","X",5)', [["INV-1150 and INV-1151 paid"]]),       # kecocokan ke-5 tidak ada
    (r'=REGEXREPLACE(B3,"inv-(\d+)","#$1",0,1)', [["#1047 pending; phone 0813 2222 1111"]]),
    (r'=REGEXREPLACE("ab","b","[$0]")', [["a[b]"]]),
    (r'=IFNA(REGEXEXTRACT(B5,"\d+"),"-")', [["-"]]),
    (r'=IFNA(1/0,"-")', "#DIV/0!"),                                              # IFNA hanya menangkap #N/A
    (r'=IFNA(XLOOKUP("Zed",A2:A9,C2:C9),"-")', [["-"]]),
]


@pytest.mark.skipif(not NODE, reason="Node.js tidak tersedia")
def test_mesin_regex_dan_ifna():
    data = yaml.safe_load((KONTEN / "modul-rumus-lanjutan" / "04-regex" / "en" / "kartu.yaml").read_text(encoding="utf-8"))["data"]
    js = ("const M=require(process.argv[1]);const k=JSON.parse(require('fs').readFileSync(0,'utf8'));"
          "const g=M.gridPelajaran(k.data,20,10);"
          "process.stdout.write(JSON.stringify(k.rumus.map(r=>{const h=M.hitung(r,g);return h.err?h.err.code:h.res.d;})));")
    out = subprocess.run([NODE, "-e", js, str(AKAR / "app" / "static" / "mesin-rumus.js")],
                         input=json.dumps({"data": data, "rumus": [r for r, _ in KASUS_REGEX]}),
                         capture_output=True, text=True, encoding="utf-8", timeout=30)
    assert out.returncode == 0, out.stderr
    for (rumus, harap), hasil in zip(KASUS_REGEX, json.loads(out.stdout)):
        assert hasil == harap, rumus


# Tanggal & jam (ADR 0015, docs/specs/modul-tanggal.md). Data: faktur 15-1-2026 (Kamis), 31-1-2026 (Sabtu), 29-2-2024;
# jam masuk/keluar termasuk shift malam. Hasil = nomor seri Excel; "fmt" = format tampilan yang ditebak mesin.
DATA_TANGGAL = [["Invoice", "Date", "Terms", "In", "Out"],
                ["A1", "2026-01-15", 30, "08:30", "17:15"],
                ["A2", "2026-01-31", 14, "22:00", "06:00"],
                ["A3", "2024-02-29", 45, "09:00", "18:00"]]
FORMAT_TANGGAL = {"B": "tanggal", "D": "jam", "E": "jam"}
J = 1 / 24
KASUS_TANGGAL = [
    ("=DATE(2026,1,15)", [[46037]], "tanggal"),
    ("=DATE(1900,1,1)", [[1]], "tanggal"),
    ("=DATE(1900,2,29)", [[60]], "tanggal"),                 # 29-2-1900 fiktif, seperti Excel
    ("=DATE(1900,3,1)", [[61]], "tanggal"),
    ("=DATE(26,1,1)", [[9498]], "tanggal"),                  # tahun 0–1899 ditambah 1900
    ("=DATE(2026,13,1)", [[46388]], "tanggal"),              # bulan lewat 12 pindah tahun
    ("=DATE(2026,1,0)", [[46022]], "tanggal"),               # hari 0 = akhir bulan sebelumnya
    ("=DATE(10000,1,1)", "#NUM!", None),
    ("=B2:B4+C2:C4", [[46067], [46067], [45396]], "tanggal"),
    ("=B3-B2", [[16]], None),                                # tanggal - tanggal = jumlah hari
    ("=YEAR(B2:B4)", [[2026], [2026], [2024]], "polos"),
    ("=MONTH(B4)", [[2]], None),
    ("=DAY(B4)", [[29]], None),
    ("=YEAR(A2)", "#VALUE!", None),
    ("=EDATE(B3,1)", [[46081]], "tanggal"),                  # 31 Jan + 1 bulan = 28 Feb
    ("=EDATE(B4,12)", [[45716]], "tanggal"),                 # 29 Feb 2024 + 12 bulan = 28 Feb 2025
    ("=EOMONTH(B2,0)", [[46053]], "tanggal"),
    ("=EOMONTH(B2,-1)+1", [[46023]], "tanggal"),             # awal bulan
    ("=EDATE(B2,SEQUENCE(3,,0))", [[46037], [46068], [46096]], "tanggal"),
    ("=SEQUENCE(2,,B2)", [[46037], [46038]], "tanggal"),
    ("=WEEKDAY(B2)", [[5]], None),                           # Kamis
    ("=WEEKDAY(B2,2)", [[4]], None),
    ("=WEEKDAY(B2,3)", [[3]], None),
    ("=WEEKDAY(B2,16)", [[6]], None),                        # Sabtu = 1
    ("=WEEKDAY(B2,4)", "#NUM!", None),
    ("=WORKDAY(B2,10)", [[46051]], "tanggal"),
    ("=WORKDAY(B2,-3)", [[46034]], "tanggal"),
    ("=WORKDAY(B2,5,DATE(2026,1,20))", [[46045]], "tanggal"),  # hari libur di hari kerja
    ("=WORKDAY(B2,5,B3)", [[46044]], "tanggal"),             # hari libur di akhir pekan tidak berpengaruh
    ("=NETWORKDAYS(B2,B3)", [[12]], None),
    ("=NETWORKDAYS(B3,B2)", [[-12]], None),
    ("=NETWORKDAYS.INTL(B2,B3,11)", [[15]], None),           # hanya Minggu libur
    ('=NETWORKDAYS.INTL(B2,B3,"0000001")', [[15]], None),
    ("=WORKDAY.INTL(B2,5,7)", [[46044]], "tanggal"),         # Jumat+Sabtu libur
    ("=NETWORKDAYS.INTL(B2,B3,99)", "#NUM!", None),
    ('=NETWORKDAYS.INTL(B2,B3,"1111111")', "#VALUE!", None),
    ("=E2-D2", [[0.36458333333333337]], "jam"),
    ("=MOD(E2:E4-D2:D4,1)*24", [[8.75], [8], [9]], None),    # shift malam
    ("=(E2-D2)*24", [[8.75]], None),
    ("=TIME(8,30,0)", [[8.5 * J]], "jam"),
    ("=TIME(25,0,0)", [[J]], "jam"),                         # lewat 24 jam berputar
    ("=HOUR(D2)", [[8]], None),
    ("=MINUTE(E2)", [[15]], None),
    ("=MROUND(D2,TIME(0,15,0))", [[8.5 * J]], "jam"),
    ("=FLOOR(E2,TIME(0,30,0))", [[17 * J]], "jam"),
    ("=B2+D2", [[46037 + 8.5 * J]], "tanggal_jam"),
    ("=SORT(B2:B4,,-1)", [[46053], [46037], [45351]], "tanggal"),
    ("=MAX(B2:B4)", [[46053]], "tanggal"),
    ("=SUM(B2:B3)", [[92090]], None),
    ("=FILTER(A2:B4,B2:B4>=DATE(2026,1,1))", [["A1", 46037], ["A2", 46053]], "tanggal"),
    ('=DATEVALUE("2026-03-01")', [[46082]], "tanggal"),
    ('=DATEVALUE("1/15/2026")', [[46037]], "tanggal"),       # en: bulan/hari/tahun
    ('=DATEVALUE("15-Jan-2026")', [[46037]], "tanggal"),
    ('=DATEVALUE("besok")', "#VALUE!", None),
    ('="2026-01-31"-B2', [[16]], None),                      # teks ISO ikut dihitung, seperti Excel
    ('=TEXT(B2,"dddd, d mmmm yyyy")', [["Thursday, 15 January 2026"]], None),
    ('=TEXT(B2,"yyyy-mm")', [["2026-01"]], None),
    ('=TEXT(D2,"h:mm AM/PM")', [["8:30 AM"]], None),
    ('=TEXT(E2,"hh:mm")', [["17:15"]], None),
    ("=ISNUMBER(B2:B3)", [[True], [True]], None),
    ("=INT(B2+D2)", [[46037]], None),
    ("=ROUND(2.345,2)", [[2.35]], None),
    ("=ROUND(-2.5,0)", [[-3]], None),                         # menjauhi nol
    ("=ROUND(1234.567,-2)", [[1200]], None),
    ("=ROUNDUP(2.1,0)", [[3]], None),
    ("=ROUNDUP(-2.1,0)", [[-3]], None),
    ("=ROUNDUP(0.1+0.2,1)", [[0.3]], None),                   # galat biner tidak jadi 0,4
    ("=ROUNDDOWN(-2.9,0)", [[-2]], None),
    ("=ROUNDDOWN(1234.567,-2)", [[1200]], None),
    ("=TRUNC(-2.5)", [[-2]], None),
    ("=TRUNC(2.567,2)", [[2.56]], None),
    ("=INT(-2.5)", [[-3]], None),
    ("=CEILING(17,5)", [[20]], None),
    ("=CEILING(12.01,0.05)", [[12.05]], None),
    ("=CEILING(-2.5,2)", [[-2]], None),                       # negatif, kelipatan positif: mendekati nol
    ("=CEILING(2.5,-2)", "#NUM!", None),
    ("=1/(B2:B3-B2)", [["#DIV/0!"], [1 / 16]], None),        # galat per sel, seperti Excel
    ('=IFERROR(1/(B2:B3-B2),"x")', [["x"], [1 / 16]], None),  # IFERROR hanya mengganti sel yang galat
    ("=SUM(1/(B2:B3-B2))", "#DIV/0!", None),                 # SUM atas sel galat ikut galat
    ("=1/(B2-B2)", "#DIV/0!", None),                         # satu sel: rumus galat
    ("=ROUND(B2:B3,0)", [[46037], [46053]], "tanggal"),       # pembulatan meneruskan format kolom
    ("=MOD(10,0)", "#DIV/0!", None),
]


@pytest.mark.skipif(not NODE, reason="Node.js tidak tersedia")
def test_mesin_tanggal_dan_jam():
    data = seri_baris(DATA_TANGGAL, FORMAT_TANGGAL, lewati_judul=True)
    assert data[1][1] == 46037 and abs(data[1][3] - 8.5 / 24) < 1e-12
    js = ("const M=require(process.argv[1]);const k=JSON.parse(require('fs').readFileSync(0,'utf8'));"
          "const g=M.gridPelajaran(k.data,20,10,null,null,k.format);"
          "process.stdout.write(JSON.stringify(k.rumus.map(r=>{const h=M.hitung(r,g);return h.err?[h.err.code,null]:[h.res.d,h.res.fmt||null];})));")
    out = subprocess.run([NODE, "-e", js, str(AKAR / "app" / "static" / "mesin-rumus.js")],
                         input=json.dumps({"data": data, "format": FORMAT_TANGGAL, "rumus": [r for r, _, _ in KASUS_TANGGAL]}),
                         capture_output=True, text=True, encoding="utf-8", timeout=30)
    assert out.returncode == 0, out.stderr
    for (rumus, harap, fmt), (hasil, fmt_hasil) in zip(KASUS_TANGGAL, json.loads(out.stdout)):
        if isinstance(harap, str):
            assert hasil == harap, rumus
            continue
        assert len(hasil) == len(harap) and all(len(a) == len(b) for a, b in zip(hasil, harap)), rumus
        for a, b in zip(sum(hasil, []), sum(harap, [])):
            assert (abs(a - b) < 1e-9) if isinstance(b, (int, float)) and not isinstance(b, bool) else a == b, rumus
        assert fmt_hasil == fmt, f"{rumus}: format {fmt_hasil} ≠ {fmt}"


@pytest.mark.skipif(not NODE, reason="Node.js tidak tersedia")
def test_tampilan_tanggal_per_bahasa():
    """Tampilan nomor seri di lembar latihan: id 15/01/2026, en 15-Jan-2026, jam hh:mm."""
    js = ("globalThis.document={getElementById:()=>({textContent:JSON.stringify({bahasa:process.argv[2],angka:'id-ID',pesan:{}})})};"
          "const M=require(process.argv[1]);"
          "process.stdout.write(JSON.stringify([M.fmt(46037,'tanggal'),M.fmt(0.3541666666666667,'jam'),M.fmt(46037.75,'tanggal_jam'),M.fmt(2026,'polos'),M.fmt(46037)]));")
    hasil = {}
    for b in ("id", "en"):
        out = subprocess.run([NODE, "-e", js, str(AKAR / "app" / "static" / "mesin-rumus.js"), b],
                             capture_output=True, text=True, encoding="utf-8", timeout=30)
        assert out.returncode == 0, out.stderr
        hasil[b] = json.loads(out.stdout)
    assert hasil["id"][:4] == ["15/01/2026", "08:30", "15/01/2026 18:00", "2026"]
    assert hasil["en"][:4] == ["15-Jan-2026", "08:30", "15-Jan-2026 18:00", "2026"]


def test_pembuat_soal_menulis_tanggal(tmp_path):
    """scripts/soal_umum.py: kolom tanggal/jam ditulis sebagai sel bertanggal berformat bahasa; kunci memakai ISO."""
    import sys
    from datetime import date, time
    sys.path.insert(0, str(AKAR / "scripts"))
    from soal_umum import buat_pelajaran

    soal = [{"lembar": "Task1", "judul": "Task 1", "tugas": "Due date", "petunjuk": "EDATE", "header": ["Due"],
             "kolom_angka": [], "hasil": [[date(2026, 2, 15)], [date(2026, 2, 28)]], "format": {1: "tanggal"},
             "urutan_penting": True, "wajib_fungsi": ["EDATE"], "pesan_lulus": "OK"}]
    out = buat_pelajaran("uji", id_pelajaran="uji", skrip="tes", bahasa="en", akar=tmp_path, judul="Uji", modul_label="Uji",
                         header=["Invoice", "Date", "In"], data=[["A1", date(2026, 1, 15), time(8, 30)], ["A2", date(2026, 1, 31), time(22, 0)]],
                         kolom_angka=[], lebar_kolom=[10, 12, 8], soal=soal, contoh="-", format={"B": "tanggal", "C": "jam"})
    ws = load_workbook(out / "soal.xlsx")["Data"]
    assert ws["B2"].number_format == "dd-mmm-yyyy" and ws["C2"].number_format == "hh:mm"
    assert seri_baris([[ws["B2"].value, ws["C2"].value]], None) == [[46037, 8.5 / 24]]
    assert load_workbook(out / "soal.xlsx")["Task1"]["A5"].number_format == "dd-mmm-yyyy"
    teks = (out / "kunci.yaml").read_text(encoding="utf-8")
    assert '- ["2026-02-15"]' in teks and 'format: {"1": "tanggal"}' in teks
    assert muat_kunci(out / "kunci.yaml")["soal"][0]["hasil_diharapkan"] == [[46068], [46081]]
