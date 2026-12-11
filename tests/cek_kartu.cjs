// Validasi kartu pelajaran dengan mesin rumus asli (dipanggil dari tests/test_kartu.py).
// Masukan (stdin, JSON): {pelajaran: [{id, data, kartu}], kasus_mesin: [{nama, data, rumus, harap}]}
// Keluaran (stdout, JSON): {galat: [pesan, ...], jumlah_cek: n}
const path = require("path");
const M = require(path.join(__dirname, "..", "app", "static", "mesin-rumus.js"));

const JENIS = new Set(["teks", "langkah", "pilihan", "ketik", "susun"]);
const masukan = JSON.parse(require("fs").readFileSync(0, "utf8"));
const galat = [];
let jumlah = 0;

function grid(data, tabel, tambah, format){ const g = M.gridPelajaran(data, data.length + 30, 30, tabel, tambah, format); g.barisRumus = 1; return g; }
function hitung(rumus, g){ jumlah++; return M.hitung(rumus.startsWith("=") ? rumus : "=" + rumus, g); }
function bisaDisusun(potongan, jawaban){
  const target = jawaban.replace(/\s+/g, ""), pakai = potongan.map(() => false);
  return (function cari(pos){
    if(pos === target.length) return true;
    return potongan.some((p, j) => {
      const t = p.replace(/\s+/g, "");
      if(pakai[j] || !t || !target.startsWith(t, pos)) return false;
      pakai[j] = true; const ok = cari(pos + t.length); pakai[j] = false; return ok;
    });
  })(0);
}

for(const p of masukan.pelajaran){
  const ukuran = M.ukuranLembar(p.data), selDasar = M.addr(1, p.data[0].length + 1);
  p.kartu.forEach((k, i) => {
    const di = `${p.id} kartu ${i + 1} (${k.judul || "tanpa judul"})`;
    const salah = (pesan) => galat.push(`${di}: ${pesan}`);
    // grid dengan rumus dasar (spill yang dirujuk lewat #), sama seperti di browser
    const gridDengan = (dasar, tambah) => {
      for(const b of tambah || []) if(b.length !== p.data[0].length) salah(`tambah_baris harus ${p.data[0].length} kolom`);
      if(tambah && !p.tabel) salah("tambah_baris hanya berarti bila pelajaran punya tabel");
      const gg = grid(p.data, p.tabel, tambah, p.format);
      if(dasar){
        const h = M.pasangSpill(gg, dasar, selDasar); jumlah++;
        if(h.err) salah(`rumus dasar "${dasar}" error ${h.err.code}: ${h.err.message}`);
        else if(h.res.r > ukuran.baris - 1) salah(`rumus dasar "${dasar}" terlalu tinggi untuk lembar mini`);
      }
      return gg;
    };
    let g = gridDengan(k.dasar);
    const harusJalan = (rumus, apa, tampil = true) => {
      const h = hitung(rumus, g);
      if(h.err) salah(`${apa} "${rumus}" error ${h.err.code}: ${h.err.message}`);
      else if(tampil && (h.res.r > ukuran.baris - 1 || h.res.c > ukuran.kolomHasil))
        salah(`${apa} "${rumus}" hasilnya ${h.res.r}×${h.res.c}, tidak muat di lembar mini (maks. ${ukuran.baris - 1}×${ukuran.kolomHasil})`);
      return h;
    };
    if(!JENIS.has(k.jenis)) return salah(`jenis tidak dikenal: ${k.jenis}`);
    if(!k.judul) salah("judul kosong");

    if(k.lembar && k.lembar.rumus){
      if(k.lembar.harap_error){
        const h = hitung(k.lembar.rumus, g);
        if(!h.err || h.err.code !== k.lembar.harap_error) salah(`lembar.rumus seharusnya menghasilkan ${k.lembar.harap_error}`);
      } else harusJalan(k.lembar.rumus, "lembar.rumus");
    }
    for(const c of (k.lembar && k.lembar.contoh) || []){
      if(!c.label || !c.rumus) salah("contoh lembar butuh label dan rumus");
      else harusJalan(c.rumus, `contoh "${c.label}"`);
    }

    if(k.jenis === "teks" && !k.isi) salah("kartu teks butuh isi");

    if(k.jenis === "langkah"){
      if(!(k.langkah || []).length) salah("kartu langkah butuh minimal satu langkah");
      const gKartu = g;
      (k.langkah || []).forEach((L, j) => {
        g = (L.dasar !== undefined || L.tambah_baris) ? gridDengan(L.dasar !== undefined ? L.dasar : k.dasar, L.tambah_baris) : gKartu;
        if(!L.teks) salah(`langkah ${j + 1} tanpa teks`);
        for(const ref of [].concat(L.sorot || [])){ try { M.parseRef(ref); } catch(e){ salah(`langkah ${j + 1}: sorot tidak valid ${ref}`); } }
        if(L.uji){ harusJalan(L.uji.rumus, `langkah ${j + 1} uji`, false); try { M.parseRef(L.uji.di); } catch(e){ salah(`langkah ${j + 1}: uji.di tidak valid`); } }
        if(L.pilih_baris){ harusJalan(L.pilih_baris.syarat, `langkah ${j + 1} syarat`, false); try { M.parseRef(L.pilih_baris.rentang); } catch(e){ salah(`langkah ${j + 1}: rentang tidak valid`); } }
        if(L.rumus && L.harap_error){
          const h = hitung(L.rumus, g);
          if(!h.err || h.err.code !== L.harap_error) salah(`langkah ${j + 1}: rumus seharusnya menghasilkan ${L.harap_error}`);
        } else if(L.rumus) harusJalan(L.rumus, `langkah ${j + 1} rumus`);
        if(!L.sorot && !L.uji && !L.pilih_baris && !L.rumus && L.dasar === undefined) salah(`langkah ${j + 1} tidak menampilkan apa-apa`);
      });
      g = gKartu;
    }

    if(k.jenis === "pilihan"){
      const opsi = k.pilihan || [];
      if(opsi.length < 2) salah("pilihan butuh minimal 2 opsi");
      if(opsi.filter(o => o.benar).length !== 1) salah("harus tepat satu opsi benar");
      opsi.forEach((o, j) => { if(!o.teks) salah(`opsi ${j + 1} tanpa teks`); if(!o.alasan) salah(`opsi ${j + 1} tanpa alasan`); });
      if(!k.tanya) salah("pilihan butuh tanya");
    }

    if(k.jenis === "ketik" || k.jenis === "susun"){
      if(!k.tanya) salah("butuh tanya");
      if(!k.jawaban) return salah("butuh jawaban");
      const h = harusJalan(k.jawaban, "jawaban");
      for(const f of M.wajibKurang(k.jawaban, k.wajib_fungsi)) salah(`jawaban tidak memakai fungsi wajib ${f}`);
      if(k.awal && h.res){
        const a = hitung(k.awal, g);
        if(a.res && M.samaHasil(a.res, h.res, !!k.urutan_bebas)) salah("rumus awal sudah benar; kartu perbaiki tidak menantang");
      }
      if(k.jenis === "susun" && !bisaDisusun(k.potongan || [], k.jawaban)) salah("jawaban tidak bisa disusun dari potongan");
    }
  });
}

for(const kasus of masukan.kasus_mesin){
  const gk = grid(kasus.data, kasus.tabel, null, kasus.format);
  if(kasus.dasar){ const d = M.pasangSpill(gk, kasus.dasar, M.addr(1, kasus.data[0].length + 1)); if(d.err) galat.push(`mesin ${kasus.nama}: dasar ${d.err.code}`); }
  const h = hitung(kasus.rumus, gk);
  const harap = {r: kasus.harap.length, c: kasus.harap[0].length, d: kasus.harap};
  if(h.err) galat.push(`mesin ${kasus.nama}: ${h.err.code} ${h.err.message}`);
  else if(!M.samaHasil(h.res, harap, false)) galat.push(`mesin ${kasus.nama}: hasil ${JSON.stringify(h.res.d)} ≠ kunci ${JSON.stringify(kasus.harap)}`);
}

process.stdout.write(JSON.stringify({galat, jumlah_cek: jumlah}));
