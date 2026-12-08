# Menyunting terjemahan

Teks situs ditulis dalam bahasa Inggris di kode, lalu diterjemahkan ke bahasa Indonesia ([ADR 0011](adr/0011-bahasa-sumber-inggris-terjemahan-indonesia.md), [spesifikasi](specs/i18n.md)). Dokumen ini menjelaskan cara memperbaiki terjemahan tanpa menyentuh kode.

## Berkas

| Berkas | Isi | Disunting? |
| --- | --- | --- |
| `locales/id/LC_MESSAGES/messages.po` | Terjemahan Indonesia untuk semua teks tampilan: template, pesan penilai, dan pesan di lembar latihan (JavaScript) | **Ya**, ini berkas utama |
| `locales/messages.pot` | Daftar semua teks bahasa Inggris yang diambil dari kode | Tidak, dibuat ulang dengan perintah di bawah |
| `content/<modul>/<pelajaran>/id/kartu.yaml`, `content/referensi/id/fungsi.yaml` | Isi pelajaran dan referensi versi Indonesia (versi Inggris di folder `en/`) | Ya |

## Menyunting `messages.po`

Setiap entri berbentuk:

```
#: app/templates/beranda.html:6
msgid "Master Excel 365, one station at a time."
msgstr "Kuasai Excel 365, satu stasiun demi satu stasiun."
```

- **Ubah hanya baris `msgstr`.** `msgid` adalah teks sumber; kalau diubah, terjemahannya tidak akan ditemukan.
- **Placeholder** seperti `%(judul)s`, `%(n)s`, atau `%(num)d` harus tetap ada di terjemahan, dengan nama yang persis sama. Urutannya boleh berubah.
- **Tag HTML** di dalam teks (`<b>`, `<code>`, `<a href="%(url)s">`) dipertahankan.
- **Bentuk jamak** (`msgid_plural`): bahasa Indonesia cukup memakai satu bentuk, yaitu `msgstr[0]`.
- **Entri bertanda `#, fuzzy`** diabaikan situs. Hapus tanda itu setelah terjemahannya diperiksa.

**Alat:**
- [Poedit](https://poedit.net) (gratis): buka berkasnya, pilih entri, lalu ketik terjemahan. Poedit memperingatkan bila ada placeholder yang hilang.
- Editor teks biasa juga bisa, asal disimpan sebagai UTF-8.

## Setelah kode berubah (teks baru atau berubah)

Jalankan dari akar proyek:

```powershell
pybabel extract -F babel.cfg -k tr -k trN -o locales/messages.pot --no-wrap --sort-by-file --project "Learn Excel 365" .
```

```powershell
pybabel update -i locales/messages.pot -d locales --no-wrap --previous
```

Perintah kedua menambahkan teks baru ke `messages.po` dengan `msgstr` kosong. Teks yang hanya sedikit berubah diberi tanda `fuzzy`, lengkap dengan teks lamanya (`#| msgid`). Isi `msgstr` yang kosong, periksa entri `fuzzy`, lalu jalankan:

```powershell
python -m pytest tests/test_i18n.py
```

Tes ini gagal bila masih ada teks tanpa terjemahan atau ada placeholder yang tidak cocok. Situs membaca `.po` langsung, tanpa kompilasi. Di server dev, muat ulang server setelah menyunting `.po`.

## Aturan menulis teks di kode

- **Template Jinja:** `{{ _("Text") }}`, dan untuk variabel `{{ _("Hello %(nama)s", nama=x) }}`. Jangan menyambung potongan kalimat, karena urutan kata bisa berbeda antarbahasa. Tanda `%` harfiah ditulis `%%`.
- **Python:** `from .i18n import _`, lalu `_("Text %(x)s") % {"x": ...}`. Di `grader/` dipakai `_()` milik `penilai.py`.
- **JavaScript:** `tr("Text %(x)s", {x})`, dan `trN("...")` untuk string yang baru diterjemahkan saat dipakai. Ada dua batasan ekstraktor Babel:
  - jangan menulis `tr()` di dalam template literal atau di dalam argumen `tr()` lain; simpan dulu di variabel;
  - tulis perbandingan dengan spasi (`a < b`), bukan `a<b`.
