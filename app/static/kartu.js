/* Pemutar kartu pelajaran (docs/specs/format-kartu.md).
 * Butuh mesin-rumus.js dan lembar-mini.js. Kartu dirender server; skrip ini
 * menampilkan satu kartu per layar, menilai jawaban, dan menyimpan progres. */
(function(){
"use strict";
const root = document.getElementById("pemutar");
if(!root) return;
const M = window.MesinRumus, LM = window.LembarMini, tr = M.tr;
const NAMA_TABEL = tr("Table");
const DATA = JSON.parse(document.getElementById("data-kartu").textContent);
const kartuEl = [...root.querySelectorAll(".kartu")];   // termasuk kartu selesai di akhir
const N = DATA.kartu.length;
const barEl = [...root.querySelectorAll(".pm-bar i")];
const hitungEl = root.querySelector(".pm-hitung");
const reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const KEY = "bx365-kartu-" + root.dataset.pelajaran;
const gridPenilai = M.gridPelajaran(DATA.data, Math.max(DATA.data.length + 30, 40), 30, DATA.tabel, null, DATA.format);
gridPenilai.barisRumus = 1;  // sama dengan sel rumus lembar mini (baris 2)
const SEL_DASAR = M.addr(1, DATA.data[0].length + 1);  // rumus dasar selalu di baris 2, satu kolom setelah data

/** Grid untuk menilai kartu: dengan rumus dasar (spill yang dirujuk lewat operator #) bila ada. */
const gridKartu = new Map();
function gridUntuk(k){
  if(!k.dasar) return gridPenilai;
  if(!gridKartu.has(k)){ const g = M.gridPelajaran(DATA.data, Math.max(DATA.data.length + 30, 40), 30, DATA.tabel, null, DATA.format); g.barisRumus = 1; M.pasangSpill(g, k.dasar, SEL_DASAR); gridKartu.set(k, g); }
  return gridKartu.get(k);
}
/** Lembar mini untuk kartu k, membawa rumus dasarnya. */
function buatLembar(host, k, opts){
  const semua = [k.dasar, ...(k.langkah || []).map(L => L.dasar)].filter(Boolean);
  return LM.buat(host, {...opts, data: DATA.data, format: DATA.format || {}, tabel: DATA.tabel || null, dasar: k.dasar || "", dasarSemua: semua});
}

let st = {cur: 0, sampai: 0};
try { const s = JSON.parse(localStorage.getItem(KEY)); if(s) st = {cur: s.cur|0, sampai: s.sampai|0}; } catch(e){}
st.sampai = Math.min(N, Math.max(st.sampai, parseInt(root.dataset.sampai||"0", 10)));
st.cur = Math.min(st.sampai, N);

function simpan(){ try { localStorage.setItem(KEY, JSON.stringify(st)); } catch(e){} }
function kirim(){
  if(root.dataset.login !== "1") return;
  fetch("/api/progres-kartu", {method:"POST", headers:{"Content-Type":"application/json", "X-CSRF": root.dataset.csrf},
    body: JSON.stringify({pelajaran: root.dataset.pelajaran, sampai: st.sampai})}).catch(()=>{});
}

/* ---------- utilitas umpan balik ---------- */
function ulangAnim(el, cls){ if(reduce) return; el.classList.remove(cls); void el.offsetWidth; el.classList.add(cls); }
function fb(el, jenis, html){ const f = el.querySelector(".fb"); f.className = "fb show " + jenis; f.innerHTML = html; ulangAnim(f, "muncul"); }
function fbHapus(el){ const f = el.querySelector(".fb"); f.className = "fb"; f.innerHTML = ""; }
function tampilPenjelasan(el){ const p = el.querySelector(".penjelasan"); if(p){ p.hidden = false; ulangAnim(p, "muncul"); } }
function utama(el, label, aktif){ const b = el.querySelector(".k-utama"); b.textContent = label; b.disabled = !aktif; return b; }

function nilaiHasil(out, k){
  const exp = M.hitung(k.jawaban, gridUntuk(k)).res;
  if(out.kosong) return {ok:false, jenis:"hint", pesan:tr("Write the formula first, starting with <code>=</code>.")};
  if(out.err){
    const e = out.err;
    return {ok:false, jenis:"bad", pesan: e.code==="#ERR" ? tr("The formula can't be read yet: %(alasan)s", {alasan: M.explain(e)}) : `<b>${e.code}</b>: ${M.explain(e)}${e.code==="#SPILL!"?" "+e.message:""}`};
  }
  const r = out.res;
  if(!M.samaHasil(r, exp, k.urutan_bebas)){
    if(M.samaHasil(r, exp, true)) return {ok:false, jenis:"bad", pesan:tr("The values are right, but the <b>order</b> isn't.")};
    if(r.c !== exp.c) return {ok:false, jenis:"bad", pesan:tr("Your result has %(a)s columns; it should have %(b)s.", {a: r.c, b: exp.c})};
    if(r.r !== exp.r) return {ok:false, jenis:"bad", pesan:tr("Your result has %(a)s rows; it should have %(b)s.", {a: r.r, b: exp.r})};
    return {ok:false, jenis:"bad", pesan:tr("The size is right, but the values don't match yet. Check the values you compare.")};
  }
  const kurang = M.wajibKurang(out.rumus, k.wajib_fungsi);
  if(kurang.includes("[]")) return {ok:false, jenis:"hint", pesan:tr("The result is right, but this card asks you to use a <b>table reference</b>, e.g. <code>%(tabel)s[Column]</code>, not cell addresses.", {tabel: DATA.tabel || NAMA_TABEL})};
  if(kurang.includes("#")) return {ok:false, jenis:"hint", pesan:tr("The result is right, but this card asks you to use the <b># operator</b> to refer to the spilled result, e.g. <code>%(sel)s#</code>.", {sel: SEL_DASAR})};
  if(kurang.length) return {ok:false, jenis:"hint", pesan:tr("The result is right, but this card asks you to use <code>%(fungsi)s</code>.", {fungsi: kurang.join(", ")})};
  return {ok:true};
}

/** Cari urutan potongan yang membentuk jawaban (untuk tombol "Lihat jawaban" di kartu susun). */
function susunJawaban(potongan, jawaban){
  const target = jawaban.replace(/\s+/g,"");
  const pakai = new Array(potongan.length).fill(false), jalur = [];
  (function cari(pos){
    if(pos === target.length) return true;
    for(let j=0;j < potongan.length;j++){
      const t = potongan[j].replace(/\s+/g,"");
      if(!pakai[j] && t && target.startsWith(t, pos)){
        pakai[j]=true; jalur.push(j);
        if(cari(pos + t.length)) return true;
        pakai[j]=false; jalur.pop();
      }
    }
    return false;
  })(0);
  return jalur.length ? jalur : null;
}

/* ---------- kontroler per jenis kartu ---------- */
const kontroler = [];
function ctrl(i){ return kontroler[i] || (kontroler[i] = buat(i)); }

function buat(i){
  const el = kartuEl[i], k = DATA.kartu[i];
  const c = {sudah: i < st.sampai, masuk(){}, aksi(){ selesai(i); }};
  const host = el.querySelector(".k-lembar:not(.susun-lembar)");
  let sheet = null, coba = 0, petunjukKe = 0;

  const btnPetunjuk = el.querySelector(".k-petunjuk"), btnJawaban = el.querySelector(".k-jawaban");
  if(btnPetunjuk) btnPetunjuk.onclick = () => {
    const h = k.petunjuk_html; if(!h.length) return;
    fb(el, "hint", `<b>Petunjuk ${Math.min(petunjukKe+1, h.length)}:</b> ${h[Math.min(petunjukKe, h.length-1)]}`);
    petunjukKe++; if(petunjukKe >= h.length) btnPetunjuk.disabled = true;
  };
  function gagal(hasil){
    coba++; fb(el, hasil.jenis, hasil.pesan);
    if(hasil.jenis === "bad") ulangAnim(el, "goyang");
    if(coba >= 2 && btnJawaban) btnJawaban.hidden = false;
  }
  function berhasil(pesan){
    c.sudah = true;
    const benar = tr("Correct.");
    fb(el, "ok", `<span class="cek" aria-hidden="true"></span><b>${benar}</b> ${pesan||""}`);
    ulangAnim(el, "benar"); tampilPenjelasan(el);
    if(btnJawaban) btnJawaban.hidden = true;
    utama(el, tr("Continue"), true);
  }

  if(k.jenis === "teks"){
    utama(el, tr("Continue"), true);
    if(host && k.lembar){
      c.masuk = () => {
        if(sheet) return;
        sheet = buatLembar(host, k, {rumus: k.lembar.rumus || "", bisaUbah: !!k.lembar.bisa_ubah, status: !!k.lembar.rumus || !!k.lembar.bisa_ubah});
        if(k.lembar.rumus) sheet.jalankan();
        el.querySelectorAll(".tries button").forEach(b => b.onclick = () => {
          const ct = k.lembar.contoh[+b.dataset.j]; sheet.set(ct.rumus, ct.isi_tambahan || null);
        });
      };
    }
  }

  else if(k.jenis === "langkah"){
    const items = [...el.querySelectorAll(".langkah-list li")], n = k.langkah.length;
    const prev = el.querySelector(".l-prev"), next = el.querySelector(".l-next"), putar = el.querySelector(".l-putar"), hit = el.querySelector(".l-hitung");
    let j = -1, timer = null;
    utama(el, tr("Continue"), c.sudah);
    function tampil(x){
      j = Math.max(0, Math.min(n-1, x));
      sheet.terapkanLangkah(k.langkah[j]);
      items.forEach((li, q) => { li.classList.toggle("kini", q===j); li.classList.toggle("lewat", q < j); });
      if(items[j]) ulangAnim(items[j], "muncul");
      hit.textContent = tr("Step %(a)s of %(b)s", {a: j+1, b: n});
      prev.disabled = j === 0; next.disabled = j === n-1;
      if(j === n-1){ c.sudah = true; utama(el, tr("Continue"), true); berhenti(); }
    }
    function berhenti(){ if(timer){ clearInterval(timer); timer = null; } putar.textContent = tr("Autoplay"); }
    prev.onclick = () => { berhenti(); tampil(j-1); };
    next.onclick = () => { berhenti(); tampil(j+1); };
    putar.onclick = () => {
      if(timer){ berhenti(); return; }
      if(j >= n-1) tampil(0);
      putar.textContent = tr("Pause");
      timer = setInterval(() => { if(j >= n-1) berhenti(); else tampil(j+1); }, 2600);
    };
    c.masuk = () => {
      if(!sheet){ sheet = buatLembar(host, k, {bisaUbah: false, status: true, labelTombol: null}); tampil(0); }
    };
    c.keluar = berhenti;
  }

  else if(k.jenis === "pilihan"){
    const opsi = [...el.querySelectorAll(".opsi-btn")];
    let dipilih = -1;
    utama(el, c.sudah ? tr("Continue") : tr("Check"), c.sudah);
    opsi.forEach((b, q) => b.onclick = () => {
      if(el.classList.contains("terkunci")) return;
      dipilih = q;
      opsi.forEach((o, z) => { o.classList.toggle("dipilih", z===q); o.classList.remove("salah"); o.setAttribute("aria-checked", z===q ? "true" : "false"); });
      utama(el, tr("Check"), true); c.sudah = false;
    });
    c.aksi = () => {
      if(c.sudah) return selesai(i);
      const o = k.pilihan[dipilih]; if(!o) return;
      if(o.benar){
        opsi[dipilih].classList.add("benar"); el.classList.add("terkunci");
        berhasil(o.alasan_html);
      } else {
        opsi[dipilih].classList.add("salah"); coba++;
        fb(el, "bad", o.alasan_html || tr("Not quite. Try another option.")); ulangAnim(el, "goyang");
        utama(el, tr("Check"), false);
      }
    };
    if(host && k.lembar) c.masuk = () => {
      if(sheet) return;
      sheet = buatLembar(host, k, {rumus: k.lembar.rumus || "", bisaUbah: !!k.lembar.bisa_ubah, status: !!k.lembar.rumus, labelTombol: k.lembar.bisa_ubah ? undefined : null});
      if(k.lembar.rumus) sheet.jalankan();
    };
  }

  else if(k.jenis === "ketik"){
    utama(el, c.sudah ? tr("Continue") : tr("Check"), true);
    c.aksi = () => {
      if(c.sudah && (el.dataset.terakhir === undefined || el.dataset.terakhir === sheet.input.value)) return selesai(i);
      const out = sheet.jalankan(); el.dataset.terakhir = sheet.input.value;
      const h = nilaiHasil(out, k);
      if(h.ok) berhasil(); else { c.sudah = false; utama(el, tr("Check"), true); gagal(h); }
    };
    if(btnJawaban) btnJawaban.onclick = () => { sheet.input.value = k.jawaban; sheet.input.focus(); fb(el, "hint", tr("The answer has been filled in. Make sense of it first, then press <b>Check</b>.")); };
    c.masuk = () => {
      if(sheet) return;
      sheet = buatLembar(host, k, {rumus: k.awal || "=", bisaUbah: true, status: true, labelTombol: tr("Run"),
                             onEnter: () => c.aksi()});
      if(k.awal) sheet.jalankan();
      if(c.sudah) el.dataset.terakhir = sheet.input.value;  // kartu selesai: rumus yang diubah tetap diperiksa
      setTimeout(() => { if(!("ontouchstart" in window)) { sheet.input.focus(); const v = sheet.input.value; sheet.input.setSelectionRange(v.length, v.length); } }, reduce ? 0 : 320);
    };
  }

  else if(k.jenis === "susun"){
    const tray = el.querySelector(".susun-tray"), kosong = tray.querySelector(".susun-kosong");
    const pool = [...el.querySelectorAll(".susun-potongan .token")];
    const lembarHost = el.querySelector(".susun-lembar");
    let urut = [], sheetHasil = null;
    utama(el, c.sudah ? tr("Continue") : tr("Check"), c.sudah);
    function gambar(){
      tray.querySelectorAll(".token").forEach(t => t.remove());
      kosong.hidden = urut.length > 0;
      urut.forEach((j, pos) => {
        const t = document.createElement("button"); t.type = "button"; t.className = "token di-tray masuk"; t.textContent = k.potongan[j];
        t.setAttribute("aria-label", tr("Remove %(x)s", {x: k.potongan[j]}));
        t.onclick = () => { urut.splice(pos, 1); pool[j].classList.remove("dipakai"); gambar(); ubah(); };
        tray.appendChild(t);
      });
    }
    function ubah(){ c.sudah = false; utama(el, tr("Check"), urut.length > 0); fbHapus(el); }
    pool.forEach((b, j) => b.onclick = () => { if(b.classList.contains("dipakai")) return; b.classList.add("dipakai"); urut.push(j); gambar(); ubah(); });
    c.aksi = () => {
      if(c.sudah) return selesai(i);
      const f = urut.map(j => k.potongan[j]).join("");
      lembarHost.hidden = false;
      if(!sheetHasil) sheetHasil = buatLembar(lembarHost, k, {bisaUbah: false, status: true, labelTombol: null});
      const out = sheetHasil.set(f);
      const h = nilaiHasil(out, k);
      if(h.ok) berhasil(); else gagal(h);
    };
    if(btnJawaban) btnJawaban.onclick = () => {
      const jalur = susunJawaban(k.potongan, k.jawaban); if(!jalur) return;
      pool.forEach(p => p.classList.remove("dipakai")); urut = jalur.slice(); jalur.forEach(j => pool[j].classList.add("dipakai"));
      gambar(); utama(el, tr("Check"), true); fb(el, "hint", tr("The pieces have been placed. Look at the order, then press <b>Check</b>."));
    };
  }

  return c;
}

/* ---------- navigasi ---------- */
function perbaruiBar(){
  barEl.forEach((b, q) => { b.classList.toggle("isi", q < st.sampai); b.classList.toggle("kini", q === st.cur); });
  hitungEl.textContent = st.cur < N ? `${st.cur+1} / ${N}` : tr("Done");
}
function tampil(i, arah){
  const lama = kartuEl.find(e => e.classList.contains("aktif"));
  if(lama){ const li = +lama.dataset.i; if(kontroler[li] && kontroler[li].keluar) kontroler[li].keluar(); lama.classList.remove("aktif", "masuk-kanan", "masuk-kiri"); }
  st.cur = i; simpan();
  const el = kartuEl[i];
  el.classList.add("aktif"); if(arah) ulangAnim(el, arah === "mundur" ? "masuk-kiri" : "masuk-kanan");
  const kembali = el.querySelector(".k-kembali"); if(kembali) kembali.hidden = i === 0;
  if(i < N) ctrl(i).masuk();
  else if(!reduce) ulangAnim(el, "rayakan");
  perbaruiBar();
  const h = el.querySelector("h2"); if(h){ h.setAttribute("tabindex", "-1"); if(arah) h.focus({preventScroll: true}); }
  const atas = root.getBoundingClientRect().top;
  if(arah && (atas < 0 || atas > window.innerHeight * 0.4)) root.scrollIntoView({behavior: reduce ? "auto" : "smooth", block: "start"});
}
function selesai(i){
  if(i + 1 > st.sampai){ st.sampai = i + 1; kirim(); }
  tampil(i + 1, "maju");
}

kartuEl.forEach((el, i) => {
  const u = el.querySelector(".k-utama"); if(u) u.onclick = () => ctrl(i).aksi();
  const kb = el.querySelector(".k-kembali"); if(kb) kb.onclick = () => tampil(i - 1, "mundur");
});
const ulang = root.querySelector(".k-ulang"); if(ulang) ulang.onclick = () => tampil(0, "mundur");

document.addEventListener("keydown", e => {
  if(e.key !== "Enter" || e.target.closest("input, textarea, button, a, select")) return;
  const el = kartuEl[st.cur]; const u = el && el.querySelector(".k-utama");
  if(u && !u.disabled){ e.preventDefault(); u.click(); }
});

root.classList.add("siap");
tampil(st.cur, null);
})();
