/* Lembar mini interaktif: mesin rumus kecil + tampilan spill.
 * Disalin dari prototype/pelajaran-filter.html (bagian Data s.d. Mini sheet).
 * Hanya untuk "coba langsung"; penilaian resmi tetap lewat unggah .xlsx (ADR 0002). */
(function(){
"use strict";
/* ================== Data ================== */
const DATA = [
  ["Produk","Wilayah","Penjualan","Bulan"],
  ["Kopi Arabika","Jawa Barat",7250000,"Jan"],
  ["Teh Melati","Jawa Timur",3100000,"Jan"],
  ["Gula Aren","Jawa Barat",4800000,"Jan"],
  ["Kopi Robusta","Bali",6400000,"Feb"],
  ["Kopi Arabika","Jawa Timur",5900000,"Feb"],
  ["Teh Melati","Jawa Barat",8150000,"Feb"],
  ["Madu Hutan","Bali",2750000,"Mar"],
  ["Gula Aren","Jawa Timur",4200000,"Mar"],
  ["Kopi Robusta","Jawa Barat",3600000,"Mar"],
  ["Madu Hutan","Jawa Barat",5300000,"Mar"],
];
const NROWS = 14, NCOLS = 9;
const COLW = [122,96,98,58,30,122,96,98,58];
const base = Array.from({length:NROWS},(_,r)=>Array.from({length:NCOLS},(_,c)=> (DATA[r] && DATA[r][c]!==undefined) ? DATA[r][c] : null));

const colName = i => { let s=""; i++; while(i>0){ const m=(i-1)%26; s=String.fromCharCode(65+m)+s; i=Math.floor((i-1)/26);} return s; };
const colIndex = s => { let n=0; for(const ch of s.toUpperCase()) n=n*26+(ch.charCodeAt(0)-64); return n-1; };
const addr = (r,c) => colName(c)+(r+1);
const fmt = v => v===null||v===undefined ? "" : typeof v==="number" ? v.toLocaleString("id-ID") : typeof v==="boolean" ? (v?"TRUE":"FALSE") : String(v);

/* ================== Formula engine (mini) ================== */
class XErr extends Error { constructor(code,msg){ super(msg||code); this.code=code; } }
const S = v => ({r:1,c:1,d:[[v]]});

function tokenize(src){
  let s = src.trim();
  if(!s.startsWith("=")) throw new XErr("#ERR","Rumus di Excel selalu diawali tanda sama dengan (=).");
  s = s.slice(1);
  if(/\d\.\d{3}\.\d{3}/.test(s.replace(/"[^"]*"/g,""))) throw new XErr("#ERR","Tulis angka tanpa pemisah ribuan, mis. 5000000 (bukan 5.000.000).");
  const toks=[]; let i=0;
  while(i<s.length){
    const ch=s[i], rest=s.slice(i); let m;
    if(/\s/.test(ch)){ i++; continue; }
    if(ch==='"'){
      let j=i+1, v="";
      while(j<s.length){ if(s[j]==='"'){ if(s[j+1]==='"'){ v+='"'; j+=2; continue; } break; } v+=s[j++]; }
      if(j>=s.length) throw new XErr("#ERR","Tanda kutip belum ditutup.");
      toks.push({t:"str",v}); i=j+1; continue;
    }
    if(ch==="“"||ch==="”") throw new XErr("#ERR","Pakai tanda kutip biasa (\") bukan tanda kutip miring (“ ”).");
    if((m=/^\$?([A-Za-z]{1,3})\$?(\d+)(?::\$?([A-Za-z]{1,3})\$?(\d+))?(?![A-Za-z0-9_(.])/.exec(rest))){
      const c1=colIndex(m[1]), r1=+m[2]-1, c2=m[3]?colIndex(m[3]):c1, r2=m[4]?+m[4]-1:r1;
      toks.push({t:"ref",c1:Math.min(c1,c2),r1:Math.min(r1,r2),c2:Math.max(c1,c2),r2:Math.max(r1,r2),txt:m[0]}); i+=m[0].length; continue;
    }
    if((m=/^\d+(\.\d+)?/.exec(rest))){ toks.push({t:"num",v:parseFloat(m[0])}); i+=m[0].length; continue; }
    if((m=/^[A-Za-z_][A-Za-z0-9_.]*/.exec(rest))){ toks.push({t:"name",v:m[0].toUpperCase()}); i+=m[0].length; continue; }
    if((m=/^(<>|<=|>=|[=<>+\-*\/&])/.exec(rest))){ toks.push({t:"op",v:m[0]}); i+=m[0].length; continue; }
    if(ch==="("||ch===")"){ toks.push({t:ch}); i++; continue; }
    if(ch===","||ch===";"){ toks.push({t:","}); i++; continue; }
    throw new XErr("#ERR",`Karakter "${ch}" tidak dikenali.`);
  }
  return toks;
}

function num(x){
  if(x===null) return 0;
  if(typeof x==="boolean") return x?1:0;
  if(typeof x==="number") return x;
  const n=Number(String(x).trim()); if(String(x).trim()!=="" && !isNaN(n)) return n;
  throw new XErr("#VALUE!",`Teks "${x}" tidak bisa dihitung sebagai angka.`);
}
const txt = x => x===null ? "" : typeof x==="boolean" ? (x?"TRUE":"FALSE") : String(x);
const rank = x => typeof x==="number" ? 0 : typeof x==="string" ? 1 : 2;
function compare(x,y){
  if(x===null) x = typeof y==="number" ? 0 : "";
  if(y===null) y = typeof x==="number" ? 0 : "";
  if(rank(x)!==rank(y)) return rank(x)-rank(y);
  if(typeof x==="string") return x.toLowerCase().localeCompare(y.toLowerCase(),"id");
  return Number(x)-Number(y);
}
function cmp(op,x,y){ const k=compare(x,y); return op==="="?k===0: op==="<>"?k!==0: op==="<"?k<0: op===">"?k>0: op==="<="?k<=0: k>=0; }
function dimPick(a,b,what){
  if(a===b) return a; if(a===1) return b; if(b===1) return a;
  throw new XErr("#VALUE!",`Ukuran rentang tidak sama (${what} ${a} vs ${b}). Pastikan semua rentang sama tingginya, mis. sama-sama baris 2 sampai 11.`);
}
function bc(a,b,fn){
  const r=dimPick(a.r,b.r,"baris"), c=dimPick(a.c,b.c,"kolom"), d=[];
  for(let i=0;i<r;i++){ const row=[]; for(let j=0;j<c;j++) row.push(fn(a.d[a.r===1?0:i][a.c===1?0:j], b.d[b.r===1?0:i][b.c===1?0:j])); d.push(row); }
  return {r,c,d};
}
const mapA = (a,fn) => ({r:a.r,c:a.c,d:a.d.map(row=>row.map(fn))});
function scalar(a,name){ if(a.r!==1||a.c!==1) throw new XErr("#VALUE!",`Argumen ${name} harus satu nilai, bukan rentang.`); return a.d[0][0]; }
function truthy(x){
  if(typeof x==="boolean") return x; if(typeof x==="number") return x!==0; if(x===null) return false;
  throw new XErr("#VALUE!","Syarat FILTER harus menghasilkan TRUE/FALSE. Apakah kamu lupa tanda perbandingan, mis. B2:B11=\"Bali\"?");
}
function nargs(name,args,min,max){
  if(args.length<min||args.length>max) throw new XErr("#ERR",`${name} butuh ${min===max?min:min+"–"+max} argumen, kamu memberi ${args.length}.`);
}
const FN = {
  FILTER(args){
    nargs("FILTER",args,2,3);
    const [a,inc]=args; let d;
    if(inc.c===1 && inc.r===a.r) d=a.d.filter((_,i)=>truthy(inc.d[i][0]));
    else if(inc.r===1 && inc.c===a.c && a.c>1){ const keep=inc.d[0].map(truthy); d=a.d.map(row=>row.filter((_,j)=>keep[j])); if(!keep.some(Boolean)) d=[]; }
    else throw new XErr("#VALUE!",`Rentang syarat (${inc.r} baris) harus setinggi array (${a.r} baris).`);
    if(!d.length||!d[0].length){ if(args[2]) return args[2]; throw new XErr("#CALC!","Tidak ada data yang cocok."); }
    return {r:d.length,c:d[0].length,d};
  },
  SORT(args){
    nargs("SORT",args,1,4);
    const a=args[0], idx=args[1]?num(scalar(args[1],"sort_index")):1, ord=args[2]?num(scalar(args[2],"sort_order")):1;
    if(idx<1||idx>a.c) throw new XErr("#VALUE!",`sort_index ${idx} di luar jumlah kolom (${a.c}).`);
    if(ord!==1&&ord!==-1) throw new XErr("#VALUE!","sort_order harus 1 (naik) atau -1 (turun).");
    const d=a.d.map(r=>r.slice()).sort((x,y)=>compare(x[idx-1],y[idx-1])*ord);
    return {r:a.r,c:a.c,d};
  },
  SORTBY(args){
    if(args.length<2) throw new XErr("#ERR","SORTBY butuh minimal 2 argumen.");
    const a=args[0], by=args[1], ord=args[2]?num(scalar(args[2],"sort_order")):1;
    if(by.r!==a.r) throw new XErr("#VALUE!","by_array harus setinggi array.");
    const idx=a.d.map((_,i)=>i).sort((i,j)=>compare(by.d[i][0],by.d[j][0])*ord);
    return {r:a.r,c:a.c,d:idx.map(i=>a.d[i].slice())};
  },
  UNIQUE(args){
    nargs("UNIQUE",args,1,3);
    const seen=new Set(), d=[];
    for(const row of args[0].d){ const k=JSON.stringify(row.map(v=>typeof v==="string"?v.toLowerCase():v)); if(!seen.has(k)){ seen.add(k); d.push(row.slice()); } }
    return {r:d.length,c:args[0].c,d};
  },
  SUM(args){ let s=0; for(const a of args) for(const row of a.d) for(const v of row) if(typeof v==="number") s+=v; else if(a.r===1&&a.c===1&&v!==null) s+=num(v); return S(s); },
  COUNTA(args){ let n=0; for(const a of args) for(const row of a.d) for(const v of row) if(v!==null&&v!=="") n++; return S(n); },
  COUNT(args){ let n=0; for(const a of args) for(const row of a.d) for(const v of row) if(typeof v==="number") n++; return S(n); },
  ROWS(args){ nargs("ROWS",args,1,1); return S(args[0].r); },
  COLUMNS(args){ nargs("COLUMNS",args,1,1); return S(args[0].c); },
};

function evaluate(src){
  const toks=tokenize(src); let p=0;
  const peek=()=>toks[p], next=()=>toks[p++];
  const isOp=v=>peek()&&peek().t==="op"&&peek().v===v;
  const expect=t=>{ const k=next(); if(!k||k.t!==t) throw new XErr("#ERR", t===")"?"Tanda kurung tutup ) kurang.":`Diharapkan "${t}".`); };
  const CMP=["=","<>","<",">","<=",">="];
  function expr(){ return comparison(); }
  function comparison(){ let a=concat(); while(peek()&&peek().t==="op"&&CMP.includes(peek().v)){ const op=next().v, b=concat(); a=bc(a,b,(x,y)=>cmp(op,x,y)); } return a; }
  function concat(){ let a=add(); while(isOp("&")){ next(); const b=add(); a=bc(a,b,(x,y)=>txt(x)+txt(y)); } return a; }
  function add(){ let a=mul(); while(isOp("+")||isOp("-")){ const op=next().v, b=mul(); a=bc(a,b,(x,y)=>op==="+"?num(x)+num(y):num(x)-num(y)); } return a; }
  function mul(){ let a=unary(); while(isOp("*")||isOp("/")){ const op=next().v, b=unary(); a=bc(a,b,(x,y)=>{ if(op==="/"){ if(num(y)===0) throw new XErr("#DIV/0!","Pembagian dengan nol."); return num(x)/num(y);} return num(x)*num(y); }); } return a; }
  function unary(){ if(isOp("-")){ next(); return mapA(unary(),x=>-num(x)); } if(isOp("+")){ next(); return unary(); } return primary(); }
  function primary(){
    const t=next();
    if(!t) throw new XErr("#ERR","Rumus belum lengkap.");
    if(t.t==="num"||t.t==="str") return S(t.v);
    if(t.t==="ref"){ const d=[]; for(let r=t.r1;r<=t.r2;r++){ const row=[]; for(let c=t.c1;c<=t.c2;c++) row.push(base[r]&&base[r][c]!==undefined?base[r][c]:null); d.push(row);} return {r:t.r2-t.r1+1,c:t.c2-t.c1+1,d}; }
    if(t.t==="("){ const v=expr(); expect(")"); return v; }
    if(t.t==="name"){
      if(peek()&&peek().t==="("){
        next(); const args=[];
        if(!(peek()&&peek().t===")")){ args.push(expr()); while(peek()&&peek().t===","){ next(); args.push(expr()); } }
        expect(")");
        if(!FN[t.v]) throw new XErr("#NAME?",`Fungsi "${t.v}" tidak dikenal${["XLOOKUP","TAKE","CHOOSECOLS","LET","VSTACK","HSTACK","SEQUENCE"].includes(t.v)?" di prototipe ini (di Excel 365 fungsi ini ada)":". Cek ejaannya"}.`);
        return FN[t.v](args);
      }
      if(t.v==="TRUE") return S(true); if(t.v==="FALSE") return S(false);
      throw new XErr("#NAME?",`"${t.v}" tidak dikenal. Teks harus diapit tanda kutip, mis. "Bali".`);
    }
    throw new XErr("#ERR",`Ada "${t.v||t.t}" di posisi yang tidak terduga.`);
  }
  const v=expr();
  if(p<toks.length) throw new XErr("#ERR", toks[p].t===")"?"Kelebihan tanda kurung tutup ).":"Ada sisa di akhir rumus. Cek tanda kurung dan pemisah argumen.");
  return v;
}

const EXPLAIN = {
  "#CALC!": "FILTER tidak menemukan data yang cocok, dan argumen ketiga (if_empty) kosong. Tambahkan teks, mis. ;\"Tidak ada data\".",
  "#SPILL!": "Area tumpahan terhalang sel yang sudah berisi data. Pindahkan rumus ke sel yang area di kanan-bawahnya kosong.",
};
const explain = e => (EXPLAIN[e.code] ? EXPLAIN[e.code] : e.message) + (e.code==="#CALC!"||e.code==="#SPILL!" ? "" : "");

/* ================== Mini sheet ================== */
function makeSheet(host, opts){
  let target = {...opts.target};
  let grid = base;
  host.innerHTML = `
    <div class="sheet">
      <div class="fbar">
        <span class="namebox"></span><span class="fx">fx</span>
        <input class="finput" spellcheck="false" autocomplete="off" placeholder="Ketik rumus, mis. =FILTER(…)">
        <button class="btn primary">${opts.runLabel||"Jalankan"}</button>
      </div>
      <div class="gridwrap"><table class="grid"></table></div>
      ${opts.status?'<div class="sstatus"></div>':""}
    </div>`;
  const nameBox=host.querySelector(".namebox"), input=host.querySelector(".finput"), btn=host.querySelector(".btn"), table=host.querySelector("table"), status=host.querySelector(".sstatus");
  input.setAttribute("aria-label","Rumus");
  let html="<colgroup><col style='width:38px'>"+COLW.map(w=>`<col style="width:${w}px">`).join("")+"</colgroup><tr><th></th>"+COLW.map((_,c)=>`<th>${colName(c)}</th>`).join("")+"</tr>";
  for(let r=0;r<NROWS;r++){ html+=`<tr><td class="rh">${r+1}</td>`+COLW.map((_,c)=>`<td data-r="${r}" data-c="${c}"></td>`).join("")+"</tr>"; }
  table.innerHTML=html;
  const cells=[...Array(NROWS)].map((_,r)=>[...Array(NCOLS)].map((_,c)=>table.querySelector(`td[data-r="${r}"][data-c="${c}"]`)));

  function outline(r0,c0,rr,cc,style){
    for(let i=0;i<rr;i++) for(let j=0;j<cc;j++){
      const td=cells[r0+i]&&cells[r0+i][c0+j]; if(!td) continue;
      if(i===0) td.style.borderTop=style; if(i===rr-1) td.style.borderBottom=style;
      if(j===0) td.style.borderLeft=style; if(j===cc-1) td.style.borderRight=style;
    }
  }
  function render(st){
    for(let r=0;r<NROWS;r++) for(let c=0;c<NCOLS;c++){
      const td=cells[r][c], v=grid[r][c];
      td.className=(r===0&&v!==null?"hdr ":"")+(typeof v==="number"?"num":""); td.textContent=fmt(v); td.removeAttribute("style"); td.title="";
    }
    const {r:ar,c:ac}=target;
    if(st.res){
      const res=st.res;
      for(let i=0;i<res.r;i++) for(let j=0;j<res.c;j++){
        const td=cells[ar+i][ac+j], v=res.d[i][j];
        td.className="spilled pop"+(typeof v==="number"?" num":""); td.style.animationDelay=Math.min((i+j)*18,300)+"ms"; td.textContent=fmt(v);
      }
      if(res.r*res.c>1) outline(ar,ac,res.r,res.c,"2px solid var(--spill)");
    }
    const anchor=cells[ar][ac];
    if(st.err){
      anchor.className="errcell"; anchor.textContent=st.err.code==="#ERR"?"⚠":st.err.code; anchor.title=explain(st.err);
      if(st.ghost) outline(ar,ac,st.ghost.r,st.ghost.c,"2px dashed var(--bad)");
    }
    anchor.classList.add("anchor");
    nameBox.textContent=addr(ar,ac);
  }
  function run(){
    const f=input.value.trim(); let out;
    if(!f){ render({}); out={empty:true}; }
    else try{
      const res=evaluate(f), {r:ar,c:ac}=target;
      let blocked=null;
      for(let i=0;i<res.r&&!blocked;i++) for(let j=0;j<res.c;j++){
        if(i===0&&j===0) continue;
        const r=ar+i, c=ac+j;
        if(r>=NROWS||c>=NCOLS){ blocked="Hasilnya melewati batas lembar."; break; }
        if(grid[r][c]!==null){ blocked=`Sel ${addr(r,c)} sudah berisi data.`; break; }
      }
      if(grid[ar][ac]!==null) blocked=`Sel ${addr(ar,ac)} sendiri sudah berisi data.`;
      if(blocked){ const e=new XErr("#SPILL!",blocked); render({err:e,ghost:res}); out={err:e,formula:f}; }
      else { render({res}); out={res,formula:f}; }
    }catch(e){
      const err = e instanceof XErr ? e : new XErr("#ERR", "Rumus belum bisa dibaca.");
      render({err}); out={err,formula:f};
    }
    if(status){
      status.className="sstatus"+(out.err?" err":"");
      if(out.empty) status.textContent="Ketik rumus lalu tekan Enter.";
      else if(out.err) status.textContent=(out.err.code==="#ERR"?"Rumus belum benar: ":out.err.code+": ")+explain(out.err)+(out.err.code==="#SPILL!"?" ("+out.err.message+")":"");
      else { const r=out.res; status.innerHTML = r.r*r.c>1 ? `Hasil tumpah ke <b>${addr(target.r,target.c)}:${addr(target.r+r.r-1,target.c+r.c-1)}</b> (${r.r} baris × ${r.c} kolom). Seluruh hasil bisa dirujuk dengan <code>${addr(target.r,target.c)}#</code>.` : `Hasil: <b>${fmt(r.d[0][0])}</b>`; }
    }
    opts.onRun && opts.onRun(out);
    return out;
  }
  input.addEventListener("keydown",e=>{ if(e.key==="Enter"){ e.preventDefault(); run(); } });
  btn.addEventListener("click",run);
  input.value=opts.formula||""; render({});
  return {
    run, input,
    set(f,t,extra){ input.value=f; if(t) target=t; grid=base.map(r=>r.slice()); for(const k in (extra||{})){ const m=/^([A-Z]+)(\d+)$/.exec(k); grid[+m[2]-1][colIndex(m[1])]=extra[k]; } run(); },
    setTarget(t){ target=t; },
  };
}


/* ================== Init: setiap .lembar-mini di halaman ================== */
document.querySelectorAll(".lembar-mini").forEach(el => {
  const T_F2 = {r:1, c:5};
  const sheet = makeSheet(el, {target:T_F2, formula: el.dataset.rumus || "", status:true});
  sheet.run();
  const tries = el.nextElementSibling;
  if (tries && tries.classList.contains("tries")) {
    tries.querySelectorAll("button").forEach(b => b.addEventListener("click", () => {
      sheet.set(b.dataset.f, T_F2, b.dataset.extra ? JSON.parse(b.dataset.extra) : null);
    }));
  }
});
})();
