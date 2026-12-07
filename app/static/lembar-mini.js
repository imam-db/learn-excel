/* Lembar mini: tampilan spreadsheet kecil untuk kartu pelajaran (ADR 0005).
 * Bergantung pada mesin-rumus.js (window.MesinRumus).
 *
 * LembarMini.buat(host, {data, rumus, bisaUbah, status, labelTombol, onEnter, onRun})
 *   -> {jalankan(), set(rumus, isiTambahan), terapkanLangkah(langkah), hitungInput(), input, grid, target}
 */
(function(){
"use strict";
const M = window.MesinRumus;
const {fmt, colName, addr, explain} = M;
const reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

function lebarKolom(data, c){
  let n = 4;
  for(const row of data){ const v=row[c]; if(v!==undefined && v!==null) n=Math.max(n, fmt(v).length); }
  return Math.max(56, Math.min(150, Math.round(n*7.6+20)));
}

function buat(host, opts){
  const data = opts.data;
  const nc = data[0].length;
  const NROWS = M.ukuranLembar(data).baris;
  const NOUT = M.ukuranLembar(data).kolomHasil;
  // Rumus dasar (opsional): spill yang bisa dirujuk dengan operator #, diletakkan di baris 2 setelah data.
  const selDasar = {r:1, c:nc+1};
  const lebarDasar = Math.max(0, ...(opts.dasarSemua || [opts.dasar]).filter(Boolean).map(f=>{
    const h = M.hitung(f, M.gridPelajaran(data, NROWS, nc + 1, opts.tabel)); return h.res ? h.res.c : 1; }));
  const target = {r:1, c: lebarDasar ? nc + 2 + lebarDasar : nc + 1};
  const NCOLS = target.c + NOUT;
  let dasar = opts.dasar || "", areaDasar = null, tambah = null;  // tambah: baris baru di bawah data (Table memanjang)
  const lebar = [...Array(nc)].map((_,c)=>lebarKolom(data,c));
  const COLW = [...lebar, 28, ...(lebarDasar ? [...Array(lebarDasar)].map(()=>90).concat([28]) : []), ...[...Array(NOUT)].map((_,j)=>j<nc?lebar[j]:64)];
  let grid = M.gridDari(data, NROWS, NCOLS);
  const bisaUbah = opts.bisaUbah !== false;

  host.classList.add("sheet");
  host.innerHTML = `
    <div class="fbar">
      <span class="namebox">${addr(target.r,target.c)}</span><span class="fx">fx</span>
      <input class="finput" spellcheck="false" autocomplete="off" autocapitalize="off" aria-label="Rumus di sel ${addr(target.r,target.c)}" ${bisaUbah?"":"readonly"} placeholder="Ketik rumus, mis. =FILTER(…)">
      ${bisaUbah && opts.labelTombol!==null ? `<button type="button" class="btn primary run">${opts.labelTombol||"Jalankan"}</button>` : ""}
    </div>
    <div class="gridwrap"><table class="grid"></table></div>
    ${opts.status?'<div class="sstatus" aria-live="polite"></div>':""}`;
  const input = host.querySelector(".finput"), btn = host.querySelector(".run"), table = host.querySelector("table"), status = host.querySelector(".sstatus");
  let html = "<colgroup><col style='width:36px'>"+COLW.map(w=>`<col style="width:${w}px">`).join("")+"</colgroup><tr><th></th>"+COLW.map((_,c)=>`<th>${colName(c)}</th>`).join("")+"</tr>";
  for(let r=0;r<NROWS;r++) html += `<tr><td class="rh">${r+1}</td>`+COLW.map((_,c)=>`<td data-r="${r}" data-c="${c}"></td>`).join("")+"</tr>";
  table.innerHTML = html;
  const cells = [...Array(NROWS)].map((_,r)=>[...Array(NCOLS)].map((_,c)=>table.querySelector(`td[data-r="${r}"][data-c="${c}"]`)));
  const sel = (r,c) => cells[r] && cells[r][c];
  const tunda = (td, i) => { if(!reduce) td.style.animationDelay = Math.min(i*45, 600)+"ms"; };

  function garis(r0,c0,rr,cc,style){
    for(let i=0;i<rr;i++) for(let j=0;j<cc;j++){
      const td=sel(r0+i,c0+j); if(!td) continue;
      if(i===0) td.style.borderTop=style; if(i===rr-1) td.style.borderBottom=style;
      if(j===0) td.style.borderLeft=style; if(j===cc-1) td.style.borderRight=style;
    }
  }
  function bersihkan(){
    for(let r=0;r<NROWS;r++) for(let c=0;c<NCOLS;c++){
      const td=cells[r][c], v=grid[r][c];
      td.className=(r===0&&v!==null&&c<nc?"hdr ":"")+(typeof v==="number"?"num":"");
      td.textContent=fmt(v); td.removeAttribute("style"); td.title="";
    }
    const T = opts.tabel && grid.tabel && grid.tabel[opts.tabel.toLowerCase()];
    if(T){
      for(let r=T.hdr;r<=T.r2;r++) for(let c=T.c1;c<=T.c2;c++){
        const td=cells[r][c]; td.classList.add(r===T.hdr?"tbl-hdr":"tbl"); if(r>T.hdr&&(r-T.r1)%2===1) td.classList.add("tbl-b");
        if(r===T.hdr) td.title=`Table ${T.nama}, kolom ${T.kolom[c-T.c1]}: rujuk dengan ${T.nama}[${T.kolom[c-T.c1]}]`;
      }
      if(tambah) for(let r=T.r2-tambah.length+1;r<=T.r2;r++) for(let c=T.c1;c<=T.c2;c++) cells[r][c].classList.add("tbl-baru");
    }
    if(areaDasar){
      const {r1,c1,r2,c2}=areaDasar;
      for(let r=r1;r<=r2;r++) for(let c=c1;c<=c2;c++) cells[r][c].classList.add("spilled","dasar");
      garis(r1,c1,r2-r1+1,c2-c1+1,"2px solid var(--spill)");
      const a=sel(r1,c1); a.classList.add("anchor"); a.title=`${addr(r1,c1)} berisi rumus ${dasar}. Rujuk seluruh hasilnya dengan ${addr(r1,c1)}#`;
    }
    sel(target.r,target.c).classList.add("anchor");
  }
  function tampilHasil(res){
    let i=0;
    for(let a=0;a<res.r;a++) for(let b=0;b<res.c;b++){
      const td=sel(target.r+a,target.c+b); if(!td) continue; const v=res.d[a][b];
      td.className="spilled pop"+(typeof v==="number"?" num":"")+(v==="#N/A"?" nilai-error":""); tunda(td,i++); td.textContent=fmt(v);
    }
    if(res.r*res.c>1) garis(target.r,target.c,res.r,res.c,"2px solid var(--spill)");
    sel(target.r,target.c).classList.add("anchor");
  }
  function tampilError(err, ghost){
    const td=sel(target.r,target.c);
    td.className="errcell anchor"; td.textContent=err.code==="#ERR"?"⚠":err.code; td.title=explain(err);
    if(ghost) garis(target.r,target.c,ghost.r,ghost.c,"2px dashed var(--bad)");
  }

  /** Hitung rumus di sel hasil, termasuk deteksi #SPILL!. */
  function hitungRumus(f){
    if(!f) return {kosong:true};
    const h = M.hitung(f, grid);
    if(h.err) return {err:h.err, rumus:f};
    const res=h.res;
    for(let a=0;a<res.r;a++) for(let b=0;b<res.c;b++){
      if(a===0&&b===0) continue;
      const r=target.r+a, c=target.c+b;
      if(r>=NROWS||c>=NCOLS) return {err:new M.XErr("#SPILL!","Hasilnya melewati batas lembar."), ghost:res, rumus:f};
      if(grid[r][c]!==null) return {err:new M.XErr("#SPILL!",`Sel ${addr(r,c)} sudah berisi data.`), ghost:res, rumus:f};
    }
    return {res, rumus:f};
  }
  function tulisStatus(out){
    if(!status) return;
    status.className="sstatus"+(out.err?" err":"");
    if(out.kosong) status.textContent="Ketik rumus lalu tekan Enter.";
    else if(out.err) status.textContent=(out.err.code==="#ERR"?"Rumus belum benar: ":out.err.code+": ")+explain(out.err)+(out.err.code==="#SPILL!"?" ("+out.err.message+")":"");
    else { const r=out.res, a0=addr(target.r,target.c); status.innerHTML = r.r*r.c>1 ? `Hasil tumpah ke <b>${a0}:${addr(target.r+r.r-1,target.c+r.c-1)}</b> (${r.r} baris × ${r.c} kolom). Rujuk seluruh hasil dengan <code>${a0}#</code>.` : `Hasil: <b>${fmt(r.d[0][0])}</b>`; }
  }
  function jalankan(){
    const out = hitungRumus(input.value.trim());
    bersihkan();
    if(out.res) tampilHasil(out.res); else if(out.err) tampilError(out.err, out.ghost);
    tulisStatus(out);
    opts.onRun && opts.onRun(out);
    return out;
  }
  function setIsiTambahan(extra){
    grid = M.gridPelajaran(data, NROWS, NCOLS, opts.tabel, tambah);
    grid.barisRumus = target.r;  // untuk [@Kolom]: "baris ini" = baris sel rumus
    for(const k in (extra||{})){ const p=M.parseRef(k); grid[p.r1][p.c1]=extra[k]; }
    areaDasar = null;
    if(dasar){ const h = M.pasangSpill(grid, dasar, addr(selDasar.r, selDasar.c)); if(h.res) areaDasar = grid.spill[addr(selDasar.r, selDasar.c)]; }
  }

  /** Terapkan satu langkah animasi: {sorot, uji:{rumus,di}, pilih_baris:{rentang,syarat}, rumus}. */
  function terapkanLangkah(L){
    dasar = L.dasar !== undefined ? L.dasar : (opts.dasar || "");
    tambah = L.tambah_baris || null;
    setIsiTambahan(null);
    bersihkan();
    input.value = L.rumus || "";
    if(L.pilih_baris){
      const p=M.parseRef(L.pilih_baris.rentang), h=M.hitung("="+L.pilih_baris.syarat.replace(/^=/,""), grid);
      if(h.res) for(let r=p.r1;r<=p.r2;r++){
        const v=h.res.d[r-p.r1] ? h.res.d[r-p.r1][0] : false, ya = v===true || (typeof v==="number" && v!==0);
        for(let c=p.c1;c<=p.c2;c++){ const td=sel(r,c); td.classList.add(ya?"nyala":"redup"); tunda(td, r-p.r1); }
      }
    }
    if(L.sorot){
      for(const ref of [].concat(L.sorot)){
        const p=M.parseRef(ref); let i=0;
        for(let r=p.r1;r<=p.r2;r++) for(let c=p.c1;c<=p.c2;c++){ const td=sel(r,c); td.classList.add("sorot"); tunda(td,i++); }
        garis(p.r1,p.c1,p.r2-p.r1+1,p.c2-p.c1+1,"2px solid var(--amber)");
      }
    }
    if(L.uji){
      const p=M.parseRef(L.uji.di), h=M.hitung("="+L.uji.rumus.replace(/^=/,""), grid);
      if(h.res){ let i=0;
        for(let r=p.r1;r<=p.r2;r++) for(let c=p.c1;c<=p.c2;c++){
          const row=h.res.d[h.res.r===1?0:r-p.r1]; const v=row ? row[h.res.c===1?0:c-p.c1] : null;
          const ya = v===true || (typeof v==="number" && v!==0);
          const b=document.createElement("span"); b.className="lencana "+(ya?"t":"f"); b.textContent=typeof v==="boolean"?(v?"TRUE":"FALSE"):fmt(v);
          tunda(b,i++); sel(r,c).classList.add("uji"); sel(r,c).appendChild(b);
        }
      }
    }
    if(L.rumus){
      const out=hitungRumus(L.rumus);
      if(out.res) tampilHasil(out.res); else if(out.err) tampilError(out.err, out.ghost);
      tulisStatus(out);
    } else if(status){ status.className="sstatus"; status.textContent=""; }
  }

  input.addEventListener("keydown",e=>{ if(e.key==="Enter"){ e.preventDefault(); opts.onEnter ? opts.onEnter() : jalankan(); } });
  btn && btn.addEventListener("click", ()=> jalankan());  // tombol hanya menjalankan; Enter boleh diambil alih (mis. Periksa)
  input.value = opts.rumus || "";
  setIsiTambahan(null);
  bersihkan();

  return {
    jalankan, terapkanLangkah, hitungRumus, input, target,
    get grid(){ return grid; },
    set(f, extra){ input.value=f; setIsiTambahan(extra); return jalankan(); },
    hitungInput(){ return hitungRumus(input.value.trim()); },
  };
}

window.LembarMini = {buat};
})();
