---
judul: "FILTER: ambil data yang memenuhi syarat, cukup satu rumus"
modul_label: "Modul 2 · Dynamic arrays · Pelajaran 2 dari 5"
ringkas: "Belajar fungsi FILTER di Excel 365: sintaks, beberapa syarat sekaligus, mengurutkan hasil, dan menangani #CALC! serta #SPILL!. Dilengkapi latihan yang dinilai otomatis."
durasi: "± 15 menit"
---

## Kenapa FILTER?

Atasanmu minta daftar penjualan wilayah Jawa Barat. Dulu kamu pakai AutoFilter, salin, lalu tempel ke lembar baru, dan semuanya harus diulang setiap kali data berubah.

| Cara lama | Cara Excel 365 |
| --- | --- |
| AutoFilter → salin → tempel | Satu rumus `FILTER` di satu sel |
| Hasil tidak ikut berubah saat data berubah | Data berubah, hasil langsung ikut berubah |
| Rumus alternatif rumit (INDEX + SMALL + IF, Ctrl+Shift+Enter) | Hasil **tumpah** (spill) otomatis ke sel di sekitarnya |

## Cara menulisnya

```
=FILTER(array; include; [if_empty])
```

| Argumen | Arti |
| --- | --- |
| `array` | Data yang ingin diambil, mis. seluruh tabel tanpa judul `A2:D11`. |
| `include` | Syaratnya, berupa perbandingan setinggi `array`, mis. `B2:B11="Jawa Barat"`. Baris yang bernilai TRUE akan diambil. |
| `[if_empty]` | *Opsional.* Yang ditampilkan bila tidak ada data cocok. Tanpa ini, hasilnya error `#CALC!`. |

> **Pemisah argumen.** Excel dengan pengaturan wilayah Indonesia biasanya memakai titik koma (`;`), sedangkan pengaturan Inggris memakai koma (`,`). Lembar mini di bawah menerima keduanya.

## Coba langsung

Rumus ditulis **hanya di sel F2**, tetapi hasilnya tumpah ke kanan dan ke bawah. Area bergaris biru itulah **area spill**. Ubah rumusnya lalu tekan <kbd>Enter</kbd>, atau klik contoh di bawah lembar.

<div class="lembar-mini" data-rumus='=FILTER(A2:D11;B2:B11="Jawa Barat")'></div>
<div class="tries">
<button type="button" data-f='=FILTER(A2:D11;B2:B11="Bali")'>Wilayah Bali</button>
<button type="button" data-f='=FILTER(A2:D11;C2:C11>6000000)'>Penjualan &gt; 6 juta</button>
<button type="button" data-f='=FILTER(A2:D11;D2:D11="Mar")'>Bulan Maret</button>
<button type="button" data-f='=FILTER(A2:D11;B2:B11="Papua")'>Tanpa hasil → #CALC!</button>
<button type="button" data-f='=FILTER(A2:D11;B2:B11="Jawa Barat")' data-extra='{"G4":"Catatan"}'>Ada isi di G4 → #SPILL!</button>
</div>

Seluruh hasil spill bisa dirujuk dengan operator `#`. Misalnya `=ROWS(F2#)` menghitung jumlah baris hasil, dan nilainya ikut berubah bila hasil bertambah atau berkurang.

## Lebih dari satu syarat

Setiap syarat menghasilkan deretan TRUE/FALSE. Gabungkan dengan operator, dan bungkus tiap syarat dengan kurung:

| Operator | Arti | Contoh |
| --- | --- | --- |
| `*` | **DAN**: kedua syarat harus terpenuhi | `(B2:B11="Bali")*(C2:C11>5000000)` |
| `+` | **ATAU**: salah satu syarat cukup | `(B2:B11="Bali")+(B2:B11="Jawa Timur")` |

## Mengurutkan hasil

FILTER mempertahankan urutan data asli. Untuk mengurutkan, bungkus dengan `SORT`:

```
=SORT(FILTER(A2:D11; B2:B11="Jawa Timur"); 3; -1)
```

Angka `3` berarti urutkan menurut kolom ke-3 hasil (Penjualan), dan `-1` berarti dari terbesar.

## Dua error yang sering muncul

| Error | Artinya | Solusi |
| --- | --- | --- |
| `#CALC!` | Tidak ada data yang cocok dan `if_empty` kosong | Tambahkan argumen ketiga, mis. `;"Tidak ada data"` |
| `#SPILL!` | Area tumpahan terhalang sel yang berisi sesuatu | Kosongkan area di kanan-bawah sel rumus, atau pindahkan rumusnya |

## Ringkasan

- `=FILTER(array; include; [if_empty])` mengambil baris yang syaratnya TRUE.
- Hasil tumpah otomatis. Rujuk seluruh hasil dengan `F2#`.
- `*` berarti DAN, `+` berarti ATAU. Bungkus tiap syarat dengan kurung.
- Bungkus dengan `SORT` untuk mengurutkan hasil.
- Isi `if_empty` supaya hasil kosong tidak menjadi `#CALC!`.

Sekarang giliranmu: kerjakan 4 soal di Excel sungguhan.
