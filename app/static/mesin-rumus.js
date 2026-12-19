/* Mesin rumus mini untuk lembar latihan (ADR 0005).
 * Murni tanpa DOM: dipakai di browser (window.MesinRumus) dan di tes Node (module.exports).
 * Awalnya dari prototype/pelajaran-filter.html; versi ini yang dikembangkan. */
(function(root){
"use strict";
const colName = i => { let s=""; i++; while(i>0){ const m=(i-1)%26; s=String.fromCharCode(65+m)+s; i=Math.floor((i-1)/26);} return s; };
const colIndex = s => { let n=0; for(const ch of s.toUpperCase()) n=n*26+(ch.charCodeAt(0)-64); return n-1; };
const addr = (r,c) => colName(c)+(r+1);
/* Terjemahan (docs/specs/i18n.md): halaman menyisipkan <script id="i18n"> berisi bahasa dan kamus
 * string. Tanpa itu (tes Node) dipakai bahasa sumber, Inggris. tr("... %(x)s", {x}) mengisi placeholder. */
const I18N = (()=>{ try { return JSON.parse(root.document.getElementById("i18n").textContent); } catch(e){ return {bahasa:"en", angka:"en-US", pesan:{}}; } })();
const trN = s => s;  // tandai string untuk diekstrak, diterjemahkan belakangan lewat tr()
const tr = (s, v) => (I18N.pesan[s] || s).replace(/%\((\w+)\)s/g, (m, k) => v && k in v ? String(v[k]) : m);
// Dipisah dari pemanggilan bertingkat supaya ikut diekstrak Babel (tr di dalam argumen tr tidak terbaca).
const BELUM_DIDUKUNG = trN("This practice sheet doesn't support it yet (it does exist in Excel 365).");
const CEK_EJAAN = trN("Check the spelling.");
const RENTANG_NILAI_LALU = tr("a value range, then ");
const fmt = (v, f) => v===null||v===undefined ? "" : typeof v==="number" ? (tampilTanggal(v,f) ?? v.toLocaleString(I18N.angka)) : typeof v==="boolean" ? (v?"TRUE":"FALSE") : String(v);

/* ================== Formula engine (mini) ================== */
class XErr extends Error { constructor(code,msg){ super(msg||code); this.code=code; } }
const S = v => ({r:1,c:1,d:[[v]]});

/** Konstanta array {…}: , atau \ = kolom berikutnya, ; = baris berikutnya. Isi: angka, "teks", TRUE/FALSE. */
function bacaKonstanta(isi){
  const baris=[[]]; let i=0, harapNilai=true;
  const salah=()=>new XErr("#ERR",tr("An array constant may only contain numbers, \"text\", TRUE or FALSE, e.g. {1,2,3}."));
  while(i < isi.length){
    const ch=isi[i], rest=isi.slice(i); let m;
    if(/\s/.test(ch)){ i++; continue; }
    if(!harapNilai){
      if(ch===","||ch==="\\"){ harapNilai=true; i++; continue; }
      if(ch===";"){ baris.push([]); harapNilai=true; i++; continue; }
      throw salah();
    }
    if(ch==='"'){
      let j=i+1, v="";
      while(j < isi.length){ if(isi[j]==='"'){ if(isi[j+1]==='"'){ v+='"'; j+=2; continue; } break; } v+=isi[j++]; }
      if(j>=isi.length) throw new XErr("#ERR",tr("A quotation mark isn't closed."));
      baris[baris.length-1].push(v); i=j+1;
    } else if((m=/^-?\d+(\.\d+)?%?/.exec(rest))){ baris[baris.length-1].push(m[0].endsWith("%")?parseFloat(m[0])/100:parseFloat(m[0])); i+=m[0].length; }
    else if((m=/^(TRUE|FALSE)(?![A-Za-z0-9_])/i.exec(rest))){ baris[baris.length-1].push(m[1].toUpperCase()==="TRUE"); i+=m[0].length; }
    else throw salah();
    harapNilai=false;
  }
  if(harapNilai) throw salah();
  if(baris.some(b=>b.length!==baris[0].length)) throw new XErr("#ERR",tr("Every row of an array constant needs the same number of values."));
  return baris;
}

function tokenize(src){
  let s = src.trim();
  if(s.startsWith("{=")) throw new XErr("#ERR",tr("Curly braces { } aren't something you type: older Excel added them with Ctrl+Shift+Enter. In Excel 365, type the formula without { } and press Enter."));
  if(!s.startsWith("=")) throw new XErr("#ERR",tr("A formula in Excel always starts with an equals sign (=)."));
  s = s.slice(1);
  if(/\d\.\d{3}\.\d{3}/.test(s.replace(/"[^"]*"/g,""))) throw new XErr("#ERR",tr("Write numbers without thousands separators, e.g. 5000000 (not 5.000.000)."));
  const toks=[]; let i=0;
  while(i < s.length){
    const ch=s[i], rest=s.slice(i); let m;
    if(/\s/.test(ch)){ i++; continue; }
    if(ch==='"'){
      let j=i+1, v="";
      while(j < s.length){ if(s[j]==='"'){ if(s[j+1]==='"'){ v+='"'; j+=2; continue; } break; } v+=s[j++]; }
      if(j>=s.length) throw new XErr("#ERR",tr("A quotation mark isn't closed."));
      toks.push({t:"str",v}); i=j+1; continue;
    }
    if(ch==="“"||ch==="”") throw new XErr("#ERR",tr("Use straight quotes (\") instead of curly quotes (“ ”)."));
    if((m=/^\$?([A-Za-z]{1,3})\$?(\d+)(?::\$?([A-Za-z]{1,3})\$?(\d+))?(?![A-Za-z0-9_(.\[])/.exec(rest))){
      const c1=colIndex(m[1]), r1=+m[2]-1, c2=m[3]?colIndex(m[3]):c1, r2=m[4]?+m[4]-1:r1;
      if(!m[3] && s[i+m[0].length]==="#"){ toks.push({t:"spill",r:r1,c:c1,txt:m[0]+"#"}); i+=m[0].length+1; continue; }
      toks.push({t:"ref",c1:Math.min(c1,c2),r1:Math.min(r1,r2),c2:Math.max(c1,c2),r2:Math.max(r1,r2),txt:m[0]}); i+=m[0].length; continue;
    }
    if((m=/^\d+(\.\d+)?%?/.exec(rest))){ toks.push({t:"num",v:m[0].endsWith("%")?parseFloat(m[0])/100:parseFloat(m[0])}); i+=m[0].length; continue; }
    if(ch==="{"){ const j=s.indexOf("}",i); if(j < 0) throw new XErr("#ERR",tr("A curly brace { isn't closed with }.")); toks.push({t:"arr",d:bacaKonstanta(s.slice(i+1,j))}); i=j+1; continue; }
    if(ch==="["){ const j=akhirKurung(s,i); toks.push({t:"tabel",nama:null,isi:s.slice(i+1,j)}); i=j+1; continue; }
    if((m=/^[A-Za-z_][A-Za-z0-9_.]*/.exec(rest))){
      if(s[i+m[0].length]==="["){ const j=akhirKurung(s,i+m[0].length); toks.push({t:"tabel",nama:m[0],isi:s.slice(i+m[0].length+1,j)}); i=j+1; continue; }
      toks.push({t:"name",v:m[0].toUpperCase(),asli:m[0]}); i+=m[0].length; continue;
    }
    if((m=/^(<>|<=|>=|[=<>+\-*\/&@])/.exec(rest))){ toks.push({t:"op",v:m[0]}); i+=m[0].length; continue; }
    if(ch==="("||ch===")"){ toks.push({t:ch}); i++; continue; }
    if(ch===","||ch===";"){ toks.push({t:","}); i++; continue; }
    throw new XErr("#ERR",tr("Character \"%(ch)s\" isn't recognized.", {ch}));
  }
  return toks;
}

function num(x){
  if(x===null) return 0;
  if(typeof x==="boolean") return x?1:0;
  if(typeof x==="number") return x;
  const n=Number(String(x).trim()); if(String(x).trim()!=="" && !isNaN(n)) return n;
  const t=seriDariTeks(x); if(t!==null) return t;
  throw new XErr("#VALUE!",tr("The text \"%(x)s\" can't be calculated as a number.", {x}));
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
  throw new XErr("#VALUE!",tr("The ranges have different sizes (%(what)s %(a)s vs %(b)s). Make sure all ranges are the same height, e.g. all rows 2 to 11.", {what, a, b}));
}
/** Operator per sel. Pada hasil berukuran lebih dari satu sel, galat di satu sel (mis. #DIV/0!) tetap di sel itu, seperti Excel. */
function bc(a,b,fn){
  const r=dimPick(a.r,b.r,"baris"), c=dimPick(a.c,b.c,"kolom"), d=[], banyak=r*c>1;
  const sel=(x,y)=>{
    if(!banyak) return fn(x,y);
    for(const v of [x,y]) if(typeof v==="string"&&KODE_GALAT.has(v)) return v;
    try { return fn(x,y); } catch(e){ if(e instanceof XErr && KODE_GALAT.has(e.code)) return e.code; throw e; }
  };
  for(let i=0;i < r;i++){ const row=[]; for(let j=0;j < c;j++) row.push(sel(a.d[a.r===1?0:i][a.c===1?0:j], b.d[b.r===1?0:i][b.c===1?0:j])); d.push(row); }
  return {r,c,d};
}
const mapA = (a,fn) => ({r:a.r,c:a.c,d:a.d.map(row=>row.map(fn))});
function scalar(a,name){ if(a.r!==1||a.c!==1) throw new XErr("#VALUE!",tr("The %(name)s argument must be a single value, not a range.", {name})); return a.d[0][0]; }
function truthy(x){
  if(typeof x==="boolean") return x; if(typeof x==="number") return x!==0; if(x===null) return false;
  throw new XErr("#VALUE!",tr("The FILTER condition must return TRUE/FALSE. Did you forget a comparison sign, e.g. B2:B11=\"Bali\"?"));
}
function nargs(name,args,min,max){
  if(args.length < min||args.length>max) throw new XErr("#ERR",tr("%(name)s needs %(n)s arguments; you gave %(diberi)s.", {name, n: min===max?min:min+"–"+max, diberi: args.length}));
}
/** Angka dari argumen fungsi agregat: di rentang hanya angka yang dihitung, nilai tunggal diubah ke angka. */
function angkaDari(args){
  const out=[];
  for(const a of args){ if(a===null) continue;
    for(const row of a.d) for(const v of row){
      if(typeof v==="string"&&KODE_GALAT.has(v)) throw new XErr(v,tr("There is a %(v)s in the data being calculated.", {v}));
      if(typeof v==="number") out.push(v); else if(a.r===1&&a.c===1&&v!==null) out.push(num(v));
    } }
  return out;
}
/** Kriteria gaya COUNTIF: "Bali", ">3000000", "<>Teh", atau angka. Hasilnya fungsi pencocok satu nilai. */
function kriteria(k){
  let op="=", v=k;
  if(typeof k==="string"){ const m=/^(<>|<=|>=|=|<|>)(.*)$/.exec(k); if(m){ op=m[1]; v=m[2]; if(v.trim()!==""&&!isNaN(Number(v))) v=Number(v); } }
  return x=>x!==null&&cmp(op,x,v);
}
/** SUMIFS/COUNTIFS/AVERAGEIFS: pasangan (rentang; kriteria). Kriteria boleh array: hasilnya satu nilai per
 *  posisi kriteria (disamakan ukurannya seperti operator), jadi UNIQUE(...) sebagai kriteria ikut tumpah. */
function agregatIfs(nama,args,pakaiRentangNilai,ringkas){
  if(args.some(a=>a===null)) throw new XErr("#ERR",tr("One of the %(nama)s arguments is empty.", {nama}));
  const awal=pakaiRentangNilai?1:0, pasangan=args.slice(awal);
  if(!pasangan.length||pasangan.length%2) throw new XErr("#ERR",tr("%(nama)s needs %(awal)scriteria_range,criteria pairs.", {nama, awal: pakaiRentangNilai ? RENTANG_NILAI_LALU : ""}));
  const rentang=[], krit=[];
  for(let i=0;i < pasangan.length;i+=2){ rentang.push(pasangan[i].d.flat()); krit.push(pasangan[i+1]); }
  const acuan=pakaiRentangNilai?args[0]:pasangan[0], n=acuan.r*acuan.c;
  if([acuan,...pasangan.filter((_,i)=>i%2===0)].some(a=>a.r!==acuan.r||a.c!==acuan.c))
    throw new XErr("#VALUE!",tr("All %(nama)s ranges must be the same size, e.g. all rows 2 to 13.", {nama}));
  const nilai=pakaiRentangNilai?args[0].d.flat():null;
  return perSel(nama,krit,ks=>{
    const cocok=ks.map(kriteria), ambil=[];
    for(let i=0;i < n;i++) if(cocok.every((f,j)=>f(rentang[j][i]))){ if(!nilai) ambil.push(1); else if(typeof nilai[i]==="number") ambil.push(nilai[i]); }
    return ringkas(ambil);
  });
}
const KODE_GALAT = new Set(["#N/A","#VALUE!","#REF!","#DIV/0!","#NAME?","#NUM!","#CALC!","#SPILL!","#NULL!"]);
function truthyIf(x,nama){
  if(typeof x==="boolean") return x; if(typeof x==="number") return x!==0; if(x===null) return false;
  throw new XErr("#VALUE!",tr("The %(nama)s condition must return TRUE/FALSE, not the text \"%(x)s\". Did you forget a comparison sign, e.g. C2:C11>=90?", {nama, x}));
}
/* Fungsi per sel (IF/IFS/SWITCH): semua argumen disamakan ukurannya seperti operator,
 * lalu fn dipanggil untuk tiap posisi. fn mengembalikan undefined bila tidak ada yang cocok:
 * untuk satu nilai menjadi error #N/A, untuk array sel itu berisi #N/A. */
function perSel(nama,args,fn,pesanNA){
  let r=1,c=1; for(const a of args){ r=dimPick(r,a.r,tr("rows")); c=dimPick(c,a.c,tr("columns")); }
  const d=[];
  for(let i=0;i < r;i++){ const row=[]; for(let j=0;j < c;j++){
    const v=fn(args.map(a=>a.d[a.r===1?0:i][a.c===1?0:j]));
    if(v===undefined && r===1 && c===1){ const e=new XErr("#N/A",pesanNA); e.tanpaTambahan=true; throw e; }
    row.push(v===undefined?"#N/A":v);
  } d.push(row); }
  return {r,c,d};
}
const transpose = a => ({r:a.c,c:a.r,d:Array.from({length:a.c},(_,j)=>a.d.map(row=>row[j]))});
const FN = {
  FILTER(args){
    nargs("FILTER",args,2,3);
    const [a,inc]=args; let d;
    if(inc.c===1 && inc.r===a.r) d=a.d.filter((_,i)=>truthy(inc.d[i][0]));
    else if(inc.r===1 && inc.c===a.c && a.c>1){ const keep=inc.d[0].map(truthy); d=a.d.map(row=>row.filter((_,j)=>keep[j])); if(!keep.some(Boolean)) d=[]; }
    else throw new XErr("#VALUE!",tr("The condition range (%(a)s rows) must be as tall as the array (%(b)s rows).", {a: inc.r, b: a.r}));
    if(!d.length||!d[0].length){ if(args[2]) return args[2]; throw new XErr("#CALC!",tr("No matching data.")); }
    return {r:d.length,c:d[0].length,d};
  },
  SORT(args){
    nargs("SORT",args,1,4);
    const a=args[0], idx=args[1]?num(scalar(args[1],"sort_index")):1, ord=args[2]?num(scalar(args[2],"sort_order")):1;
    if(idx<1||idx>a.c) throw new XErr("#VALUE!",tr("sort_index %(idx)s is beyond the number of columns (%(n)s).", {idx, n: a.c}));
    if(ord!==1&&ord!==-1) throw new XErr("#VALUE!",tr("sort_order must be 1 (ascending) or -1 (descending)."));
    const d=a.d.map(r=>r.slice()).sort((x,y)=>compare(x[idx-1],y[idx-1])*ord);
    return {r:a.r,c:a.c,d};
  },
  SORTBY(args){
    if(args.length<2) throw new XErr("#ERR",tr("SORTBY needs at least 2 arguments."));
    const a=args[0], keys=[];
    for(let k=1;k < args.length;k+=2){
      const by=args[k], ord=args[k+1]?num(scalar(args[k+1],"sort_order")):1;
      if(by.r!==a.r) throw new XErr("#VALUE!",tr("by_array #%(k)s must be as tall as the array (%(n)s rows).", {k: (k+1)/2, n: a.r}));
      if(ord!==1&&ord!==-1) throw new XErr("#VALUE!",tr("sort_order must be 1 (ascending) or -1 (descending)."));
      keys.push({by,ord});
    }
    const idx=a.d.map((_,i)=>i).sort((i,j)=>{ for(const {by,ord} of keys){ const k=compare(by.d[i][0],by.d[j][0])*ord; if(k) return k; } return i-j; });
    return {r:a.r,c:a.c,d:idx.map(i=>a.d[i].slice())};
  },
  TAKE(args){
    nargs("TAKE",args,2,3);
    const a=args[0]; let d=a.d.map(r=>r.slice());
    const n=args[1]?num(scalar(args[1],"rows")):a.r;
    const m=args[2]?num(scalar(args[2],"columns")):a.c;
    if(n===0||m===0) throw new XErr("#CALC!",tr("TAKE with 0 rows or columns returns an empty array."));
    d = n>0 ? d.slice(0,n) : d.slice(n);
    d = d.map(r=> m>0 ? r.slice(0,m) : r.slice(m));
    return {r:d.length,c:d[0].length,d};
  },
  DROP(args){
    nargs("DROP",args,2,3);
    const a=args[0]; let d=a.d.map(r=>r.slice());
    const n=args[1]?num(scalar(args[1],"rows")):0;
    const m=args[2]?num(scalar(args[2],"columns")):0;
    d = n>=0 ? d.slice(n) : d.slice(0,n);
    d = d.map(r=> m>=0 ? r.slice(m) : r.slice(0,m));
    if(!d.length||!d[0].length) throw new XErr("#CALC!",tr("DROP removes all rows or columns."));
    return {r:d.length,c:d[0].length,d};
  },
  CHOOSECOLS(args){
    if(args.length<2) throw new XErr("#ERR",tr("CHOOSECOLS needs at least 2 arguments."));
    const a=args[0], cols=args.slice(1).flatMap(x=>x.d.flat().map(num));
    for(const k of cols) if(k===0||Math.abs(k)>a.c) throw new XErr("#VALUE!",tr("Column number %(k)s is beyond the number of columns (%(n)s).", {k, n: a.c}));
    const d=a.d.map(r=>cols.map(k=> r[k>0?k-1:a.c+k]));
    return {r:a.r,c:cols.length,d};
  },
  CHOOSEROWS(args){
    if(args.length<2) throw new XErr("#ERR",tr("CHOOSEROWS needs at least 2 arguments."));
    const a=args[0], rows=args.slice(1).flatMap(x=>x.d.flat().map(num));
    for(const k of rows) if(k===0||Math.abs(k)>a.r) throw new XErr("#VALUE!",tr("Row number %(k)s is beyond the number of rows (%(n)s).", {k, n: a.r}));
    const d=rows.map(k=>a.d[k>0?k-1:a.r+k].slice());
    return {r:d.length,c:a.c,d};
  },
  UNIQUE(args){
    nargs("UNIQUE",args,1,3);
    const byCol=args[1]?truthy(scalar(args[1],"by_col")):false, sekali=args[2]?truthy(scalar(args[2],"exactly_once")):false;
    const a=byCol?transpose(args[0]):args[0];
    const kunci=row=>JSON.stringify(row.map(v=>typeof v==="string"?v.toLowerCase():v));
    const hitungan=new Map();
    for(const row of a.d){ const k=kunci(row); hitungan.set(k,(hitungan.get(k)||0)+1); }
    const seen=new Set(), d=[];
    for(const row of a.d){ const k=kunci(row); if(seen.has(k)) continue; seen.add(k); if(!sekali||hitungan.get(k)===1) d.push(row.slice()); }
    if(!d.length) throw new XErr("#CALC!",tr("No value appears exactly once."));
    const out={r:d.length,c:a.c,d};
    return byCol?transpose(out):out;
  },
  COUNTIF(args){
    nargs("COUNTIF",args,2,2);
    const [rng,krit]=args, nilai=rng.d.flat();
    return mapA(krit,k=>{ const cocok=kriteria(k); return nilai.filter(cocok).length; });
  },
  SUMIF(args){
    nargs("SUMIF",args,2,3);
    const [rng,krit]=args, jumlah=args[2]||rng;
    if(jumlah.r!==rng.r||jumlah.c!==rng.c) throw new XErr("#VALUE!",tr("In this exercise, the SUMIF sum_range must be the same size as range."));
    const nilai=rng.d.flat(), angka=jumlah.d.flat();
    return mapA(krit,k=>{ const cocok=kriteria(k); let s=0; nilai.forEach((x,i)=>{ if(cocok(x)&&typeof angka[i]==="number") s+=angka[i]; }); return s; });
  },
  SUMIFS(args){ return agregatIfs("SUMIFS",args,true,v=>v.reduce((a,b)=>a+b,0)); },
  AVERAGEIFS(args){ return agregatIfs("AVERAGEIFS",args,true,v=>v.length?v.reduce((a,b)=>a+b,0)/v.length:"#DIV/0!"); },
  COUNTIFS(args){ return agregatIfs("COUNTIFS",args,false,v=>v.length); },
  TRANSPOSE(args){ nargs("TRANSPOSE",args,1,1); return transpose(args[0]); },
  HSTACK(args){
    if(!args.length) throw new XErr("#ERR",tr("HSTACK needs at least 1 argument."));
    const r=Math.max(...args.map(a=>a.r)), d=[];
    for(let i=0;i < r;i++){ const row=[]; for(const a of args) for(let j=0;j < a.c;j++) row.push(i < a.r?a.d[i][j]:"#N/A"); d.push(row); }
    return {r,c:d[0].length,d};
  },
  VSTACK(args){
    if(!args.length) throw new XErr("#ERR",tr("VSTACK needs at least 1 argument."));
    const c=Math.max(...args.map(a=>a.c)), d=[];
    for(const a of args) for(const row of a.d){ const x=row.slice(); while(x.length < c) x.push("#N/A"); d.push(x); }
    return {r:d.length,c,d};
  },
  XLOOKUP(args){
    nargs("XLOOKUP",args,3,6);
    const [nilai, cari, ambil] = args;
    const gagal = args[3] || null;
    const mode = args[4] ? num(scalar(args[4],"match_mode")) : 0, arah = args[5] ? num(scalar(args[5],"search_mode")) : 1;
    if(![0,-1,1,2].includes(mode)) throw new XErr("#VALUE!",tr("match_mode must be 0 (exact), -1 (exact or next smaller), 1 (exact or next larger), or 2 (wildcard)."));
    if(![1,-1,2,-2].includes(arah)) throw new XErr("#VALUE!",tr("search_mode must be 1, -1, 2, or -2."));
    let tegak;
    if(cari.c===1) tegak=true; else if(cari.r===1) tegak=false;
    else throw new XErr("#VALUE!",tr("lookup_array must be a single column or a single row."));
    const n = tegak ? cari.r : cari.c, daftar = tegak ? cari.d.map(r=>r[0]) : cari.d[0];
    if((tegak ? ambil.r : ambil.c)!==n) throw new XErr("#VALUE!",tr("return_array must match the size of lookup_array (%(n)s %(satuan)s), e.g. both rows 2 to 11.", {n, satuan: tegak ? tr("rows") : tr("columns")}));
    // wildcard Excel: * = teks apa saja, ? = satu karakter, ~* / ~? / ~~ = tanda itu sendiri
    const pola = v => {
      const s = txt(v).toLowerCase(); let re = "";
      for(let i=0;i < s.length;i++){
        const ch = s[i];
        if(ch==="~" && "*?~".includes(s[i+1] || "")){ re += "\\" + s[++i]; continue; }
        re += ch==="*" ? ".*" : ch==="?" ? "." : ch.replace(/[.+^${}()|[\]\\/-]/g, "\$&");
      }
      return new RegExp("^" + re + "$");
    };
    function posisi(v){
      const urut = [...Array(n).keys()]; if(arah<0) urut.reverse();
      if(mode===2){ const re=pola(v); return urut.find(i=>daftar[i]!==null && re.test(txt(daftar[i]).toLowerCase())); }
      const persis = urut.find(i=>daftar[i]!==null && compare(daftar[i],v)===0);
      if(persis!==undefined || mode===0) return persis;
      let terbaik;
      for(const i of urut){
        const x=daftar[i]; if(x===null || rank(x)!==rank(v)) continue;
        const k=compare(x,v);
        if(mode===-1 && k<0 && (terbaik===undefined || compare(x,daftar[terbaik])>0)) terbaik=i;
        if(mode===1 && k>0 && (terbaik===undefined || compare(x,daftar[terbaik])<0)) terbaik=i;
      }
      return terbaik;
    }
    const baris = i => tegak ? {r:1,c:ambil.c,d:[ambil.d[i].slice()]} : {r:ambil.r,c:1,d:ambil.d.map(r=>[r[i]])};
    if(nilai.r===1 && nilai.c===1){
      const i=posisi(nilai.d[0][0]);
      if(i===undefined){ if(gagal) return gagal; throw new XErr("#N/A",tr("\"%(x)s\" was not found in lookup_array.", {x: fmt(nilai.d[0][0])})); }
      return baris(i);
    }
    // nilai yang dicari berupa array: satu hasil per nilai, ikut tumpah
    if((tegak ? ambil.c : ambil.r)!==1) throw new XErr("#VALUE!",tr("When you look up several values at once, return_array must be a single column (or row)."));
    return mapA(nilai, v=>{ const i=posisi(v); if(i===undefined) return gagal ? gagal.d[0][0] : "#N/A"; return tegak ? ambil.d[i][0] : ambil.d[0][i]; });
  },
  INDEX(args){
    nargs("INDEX",args,2,3);
    const a=args[0];
    let r=Math.trunc(num(scalar(args[1]||S(0),"row_num"))), c=args[2]?Math.trunc(num(scalar(args[2],"column_num"))):null;
    if(c===null){ if(a.r===1&&a.c>1){ c=r; r=1; } else c = a.c===1 ? 1 : 0; }   // satu baris: angka kedua = kolom
    if(r<0||c<0||r>a.r||c>a.c) throw new XErr("#REF!",tr("INDEX: position (%(r)s, %(c)s) is outside the array (%(n)s rows × %(m)s columns).", {r, c, n: a.r, m: a.c}));
    if(r===0&&c===0) return {r:a.r,c:a.c,d:a.d.map(b=>b.slice())};
    if(r===0) return {r:a.r,c:1,d:a.d.map(b=>[b[c-1]])};
    if(c===0) return {r:1,c:a.c,d:[a.d[r-1].slice()]};
    return S(a.d[r-1][c-1]);
  },
  // XMATCH = posisi hasil XLOOKUP: cari di lookup_array, kembalikan nomor urutnya (1, 2, …).
  XMATCH(args){
    nargs("XMATCH",args,2,4);
    const cari=args[1];
    if(cari.c!==1&&cari.r!==1) throw new XErr("#VALUE!",tr("lookup_array must be a single column or a single row."));
    const n=Math.max(cari.r,cari.c), urut=[...Array(n).keys()].map(i=>i+1);
    const nomor = cari.c===1 ? {r:n,c:1,d:urut.map(i=>[i])} : {r:1,c:n,d:[urut]};
    return FN.XLOOKUP([args[0],cari,nomor,null,args[2]||null,args[3]||null]);
  },
  IF(args){
    nargs("IF",args,2,3);
    const [syarat, ya] = args, tidak = args[2] || S(false);
    return perSel("IF",[syarat,ya,tidak],([s,y,t])=>truthyIf(s,"IF")?y:t);
  },
  IFS(args){
    if(args.length<2||args.length%2) throw new XErr("#ERR",tr("IFS needs condition,result pairs (an even number of arguments); you gave %(n)s.", {n: args.length}));
    if(args.some(a=>a===null)) throw new XErr("#ERR",tr("One of the IFS arguments is empty. Every condition needs a result."));
    return perSel("IFS",args,v=>{
      for(let i=0;i < v.length;i+=2) if(truthyIf(v[i],"IFS")) return v[i+1];
      return undefined;
    },tr("No IFS condition was met. Add a final TRUE,\"…\" pair as the \"otherwise\" case."));
  },
  SWITCH(args){
    if(args.length<3) throw new XErr("#ERR",tr("SWITCH needs at least 3 arguments (expression, value, result); you gave %(n)s.", {n: args.length}));
    if(args.some(a=>a===null)) throw new XErr("#ERR",tr("One of the SWITCH arguments is empty."));
    const adaBawaan = (args.length-1)%2===1;
    return perSel("SWITCH",args,([x,...v])=>{
      const n = adaBawaan ? v.length-1 : v.length;
      for(let i=0;i < n;i+=2) if(compare(x,v[i])===0 && rank(x===null?"":x)===rank(v[i]===null?"":v[i])) return v[i+1];
      return adaBawaan ? v[v.length-1] : undefined;
    },tr("The expression doesn't match any of the values. Add a last argument as the default result."));
  },
  VLOOKUP(args){
    nargs("VLOOKUP",args,3,4);
    const [nilai, tabel] = args;
    const kol = Math.trunc(num(scalar(args[2],"col_index_num")));
    const perkiraan = args[3] ? truthyIf(scalar(args[3],"range_lookup"),"VLOOKUP") : true;  // bawaan Excel: TRUE
    if(kol<1) throw new XErr("#VALUE!",tr("The VLOOKUP column number must be at least 1."));
    if(kol>tabel.c) throw new XErr("#REF!",tr("Column number %(kol)s is wider than the table (%(n)s columns). VLOOKUP counts columns from the table's first column.", {kol, n: tabel.c}));
    const pertama = tabel.d.map(r=>r[0]);
    function posisi(v){
      if(!perkiraan) { const i=pertama.findIndex(x=>x!==null && rank(x)===rank(v) && compare(x,v)===0); return i<0?undefined:i; }
      // range_lookup TRUE: pencarian biner yang menganggap kolom pertama sudah urut naik
      let lo=0, hi=pertama.length-1;
      // (cocok persis di titik tengah: berhenti di situ, lalu maju selama nilainya masih sama; dicocokkan dengan Excel 365)
      while(lo<=hi){
        const m=Math.floor((lo+hi)/2), x=pertama[m], sejenis=x!==null && rank(x)===rank(v);
        if(sejenis && compare(x,v)===0){ let i=m; while(i+1 < pertama.length && pertama[i+1]!==null && compare(pertama[i+1],v)===0) i++; return i; }
        if(sejenis && compare(x,v)<0) lo=m+1; else hi=m-1;
      }
      return hi<0?undefined:hi;
    }
    if(nilai.r===1 && nilai.c===1){
      const i=posisi(nilai.d[0][0]);
      if(i===undefined) throw new XErr("#N/A",tr("\"%(x)s\" was not found in the first column of the VLOOKUP table.", {x: fmt(nilai.d[0][0])}));
      return S(tabel.d[i][kol-1]);
    }
    return mapA(nilai, v=>{ const i=posisi(v); return i===undefined ? "#N/A" : tabel.d[i][kol-1]; });
  },
  IFERROR(args){
    nargs("IFERROR",args,2,2);
    const [nilai, ganti] = [args[0], args[1] || S(0)];
    if(nilai.galat) return ganti;
    return perSel("IFERROR",[nilai,ganti],([v,g])=>KODE_GALAT.has(v)?g:v);
  },
  IFNA(args){
    nargs("IFNA",args,2,2);
    const [nilai, ganti] = [args[0], args[1] || S(0)];
    if(nilai.galat){ if(nilai.galat.code==="#N/A") return ganti; throw nilai.galat; }
    return perSel("IFNA",[nilai,ganti],([v,g])=>v==="#N/A"?g:v);
  },
  REGEXTEST(args){
    nargs("REGEXTEST",args,2,3);
    return perSel("REGEXTEST",[args[0],args[1],args[2]||S(0)],([t,p,k])=>regexDari("REGEXTEST",p,k,false).test(txt(t)));
  },
  REGEXEXTRACT(args){
    nargs("REGEXEXTRACT",args,2,4);
    const mode=args[2]?Math.trunc(num(scalar(args[2],"return_mode"))):0;
    if(![0,1,2].includes(mode)) throw new XErr("#VALUE!",tr("return_mode must be 0 (first match), 1 (all matches), or 2 (capture groups)."));
    const tidakCocok=()=>new XErr("#N/A",tr("The pattern wasn't found in the text."));
    const ambil=(t,p,k)=>{
      const re=regexDari("REGEXEXTRACT",p,k,true), teks=txt(t), semua=[...teks.matchAll(re)].filter((m,i,a)=>m[0]!==""||!a.some(x=>x[0]!==""));
      if(!semua.length) return null;
      if(mode===0) return [[semua[0][0]]];
      if(mode===1) return semua.map(m=>[m[0]]);
      const g=semua[0].slice(1).map(x=>x===undefined?"":x);
      return [g.length?g:[semua[0][0]]];
    };
    const k=args[3]||S(0);
    if(args[0].r===1&&args[0].c===1&&args[1].r===1&&args[1].c===1){
      const d=ambil(args[0].d[0][0],args[1].d[0][0],k.d[0][0]);
      if(!d) throw tidakCocok();
      return {r:d.length,c:d[0].length,d};
    }
    // teks berupa rentang: Excel tidak bisa mengembalikan array bertingkat, per sel hanya nilai pertama
    return perSel("REGEXEXTRACT",[args[0],args[1],k],([t,p,kk])=>{ const d=ambil(t,p,kk); return d?d[0][0]:"#N/A"; });
  },
  REGEXREPLACE(args){
    nargs("REGEXREPLACE",args,3,5);
    if(args[2]===null) args[2]=S("");
    return perSel("REGEXREPLACE",[args[0],args[1],args[2],args[3]||S(0),args[4]||S(0)],([t,p,g,ke,k])=>{
      const re=regexDari("REGEXREPLACE",p,k,true), teks=txt(t), semua=[...teks.matchAll(re)];
      ke=Math.trunc(num(ke));
      const dipilih = ke===0 ? semua : [semua[ke>0?ke-1:semua.length+ke]].filter(Boolean);
      let hasil="", akhir=0;
      for(const m of dipilih){
        hasil+=teks.slice(akhir,m.index)+txt(g).replace(/\$(?:(\d+)|\{(\d+)\}|(\$))/g,(x,a,b,c)=>c?"$":(m[+(a??b)]??""));
        akhir=m.index+m[0].length;
      }
      return hasil+teks.slice(akhir);
    });
  },
  SUMPRODUCT(args){
    if(!args.length||args.some(a=>a===null)) throw new XErr("#ERR",tr("SUMPRODUCT needs at least 1 range."));
    const r=args[0].r, c=args[0].c;
    if(args.some(a=>a.r!==r||a.c!==c)) throw new XErr("#VALUE!",tr("All SUMPRODUCT ranges must be the same size."));
    let s=0; for(let i=0;i < r;i++) for(let j=0;j < c;j++){ let p=1; for(const a of args){ const v=a.d[i][j]; p*= typeof v==="number"?v: typeof v==="boolean"?0: 0; } s+=p; }
    return S(s);
  },
  MAX(args){ const v=angkaDari(args); return S(v.length?Math.max(...v):0); },
  MIN(args){ const v=angkaDari(args); return S(v.length?Math.min(...v):0); },
  AVERAGE(args){ const v=angkaDari(args); if(!v.length) throw new XErr("#DIV/0!",tr("AVERAGE found no numbers to average.")); return S(v.reduce((a,b)=>a+b,0)/v.length); },
  TEXTJOIN(args){
    if(args.length<3) throw new XErr("#ERR",tr("TEXTJOIN needs at least 3 arguments (delimiter, ignore_empty, text); you gave %(n)s.", {n: args.length}));
    if(args[1]===null) throw new XErr("#ERR",tr("The second TEXTJOIN argument (ignore_empty) can't be empty: use TRUE or FALSE."));
    const pemisah = args[0].d.flat().map(txt), abaikan = truthyIf(scalar(args[1],"abaikan_kosong"),"TEXTJOIN");
    const nilai = args.slice(2).flatMap(a=>a===null?[null]:a.d.flat()).filter(v=>!(abaikan&&(v===null||v==="")));
    let s=""; nilai.forEach((v,i)=>{ if(i) s+=pemisah[(i-1)%pemisah.length]; s+=txt(v); });
    return S(s);
  },
  CONCAT(args){
    if(!args.length) throw new XErr("#ERR",tr("CONCAT needs at least 1 argument."));
    return S(args.flatMap(a=>a===null?[]:a.d.flat()).map(txt).join(""));
  },
  TRIM(args){ nargs("TRIM",args,1,1); return mapA(args[0],v=>txt(v).replace(/ +/g," ").trim()); },
  UPPER(args){ nargs("UPPER",args,1,1); return mapA(args[0],v=>txt(v).toUpperCase()); },
  LOWER(args){ nargs("LOWER",args,1,1); return mapA(args[0],v=>txt(v).toLowerCase()); },
  PROPER(args){ nargs("PROPER",args,1,1); return mapA(args[0],v=>txt(v).toLowerCase().replace(/(^|[^a-z])([a-z])/g,(m,a,b)=>a+b.toUpperCase())); },
  LEN(args){ nargs("LEN",args,1,1); return mapA(args[0],v=>txt(v).length); },
  LEFT(args){ nargs("LEFT",args,1,2); return perSel("LEFT",[args[0],args[1]||S(1)],([t,n])=>{ n=num(n); if(n<0) throw new XErr("#VALUE!",tr("The LEFT character count can't be negative.")); return txt(t).slice(0,Math.trunc(n)); }); },
  RIGHT(args){ nargs("RIGHT",args,1,2); return perSel("RIGHT",[args[0],args[1]||S(1)],([t,n])=>{ n=Math.trunc(num(n)); if(n<0) throw new XErr("#VALUE!",tr("The RIGHT character count can't be negative.")); return n?txt(t).slice(-n):""; }); },
  SEQUENCE(args){
    nargs("SEQUENCE",args,1,4);
    const r=num(scalar(args[0],"rows")), c=args[1]?num(scalar(args[1],"columns")):1;
    const mulai=args[2]?num(scalar(args[2],"start")):1, lompat=args[3]?num(scalar(args[3],"step")):1;
    if(r<0||c<0) throw new XErr("#VALUE!",tr("The SEQUENCE row and column counts can't be negative."));
    if(Math.trunc(r)===0||Math.trunc(c)===0) throw new XErr("#CALC!",tr("SEQUENCE with 0 rows or columns returns an empty array."));
    const R=Math.trunc(r), C=Math.trunc(c);
    if(R*C>10000) throw new XErr("#ERR",tr("In this exercise SEQUENCE is limited to 10,000 cells."));
    const d=[]; for(let i=0;i < R;i++){ const row=[]; for(let j=0;j < C;j++) row.push(mulai+(i*C+j)*lompat); d.push(row); }
    return {r:R,c:C,d};
  },
  SUM(args){ return S(angkaDari(args).reduce((x,y)=>x+y,0)); },
  COUNTA(args){ let n=0; for(const a of args) for(const row of a.d) for(const v of row) if(v!==null&&v!=="") n++; return S(n); },
  COUNT(args){ let n=0; for(const a of args) for(const row of a.d) for(const v of row) if(typeof v==="number") n++; return S(n); },
  ROWS(args){ nargs("ROWS",args,1,1); return S(args[0].r); },
  COLUMNS(args){ nargs("COLUMNS",args,1,1); return S(args[0].c); },
  TEXTBEFORE(args){ return potongTeks("TEXTBEFORE",args,true); },
  TEXTAFTER(args){ return potongTeks("TEXTAFTER",args,false); },
  TEXTSPLIT(args){
    nargs("TEXTSPLIT",args,2,6);
    const [teks, pk, pb] = args;
    const daftarPemisah = a => a.d.flat().map(txt).filter(x=>x!=="");
    const pisahKolom = pk===null ? null : daftarPemisah(pk), pisahBaris = pb ? daftarPemisah(pb) : null;
    if(!(pisahKolom&&pisahKolom.length)&&!(pisahBaris&&pisahBaris.length)) throw new XErr("#VALUE!",tr("TEXTSPLIT needs a column delimiter or a row delimiter."));
    const abaikan = args[3] ? truthyIf(scalar(args[3],"ignore_empty"),"TEXTSPLIT") : false;
    const mode = args[4] ? num(scalar(args[4],"match_mode")) : 0;
    const isi = args[5] ? scalar(args[5],"pad_with") : "#N/A";
    const pecah = (s,d) => { if(!d||!d.length) return [s]; const out=txt(s).split(new RegExp(d.map(escRe).join("|"), mode===1?"i":"")); return abaikan?out.filter(x=>x!==""):out; };
    const tabel = t => { const baris=pecah(txt(t),pisahBaris).map(b=>pecah(b,pisahKolom)).filter(b=>b.length); return baris.length?baris:[[""]]; };
    if(teks.r!==1||teks.c!==1)  // Excel tidak bisa mengembalikan array bertingkat: per sel hanya bagian pertama
      return mapA(teks, v=>tabel(v)[0][0]);
    const d=tabel(teks.d[0][0]), c=Math.max(...d.map(b=>b.length));
    return {r:d.length, c, d:d.map(b=>{ const x=b.slice(); while(x.length < c) x.push(isi); return x; })};
  },
  // AND/OR menggabungkan SEMUA nilai menjadi satu TRUE/FALSE, juga pada rentang (seperti Excel).
  // Per baris: pakai * / + (pelajaran IFS) atau MAP + LAMBDA (pelajaran LET & LAMBDA).
  AND(args){ return S(nilaiLogika("AND",args).every(Boolean)); },
  OR(args){ return S(nilaiLogika("OR",args).some(Boolean)); },
  MAP(args){
    if(args.length<2) throw new XErr("#ERR",tr("MAP needs at least one array and a LAMBDA, e.g. MAP(C2:C11, LAMBDA(q, q*2))."));
    const f=args[args.length-1], larik=args.slice(0,-1);
    if(!f||!f.lambda) throw new XErr("#VALUE!",tr("The last MAP argument must be a LAMBDA, e.g. LAMBDA(q, q*2)."));
    if(larik.some(a=>a===null||a.lambda)) throw new XErr("#ERR",tr("Every MAP argument before the LAMBDA must be an array or range."));
    if(f.n!==larik.length) throw new XErr("#VALUE!",tr("The LAMBDA has %(n)s parameters, but MAP passes it %(m)s arrays. Give it one parameter per array.", {n: f.n, m: larik.length}));
    return perSel("MAP",larik,v=>{
      const h=f.panggil(v.map(S));
      if(h.lambda||h.r!==1||h.c!==1) throw pesanSendiri(new XErr("#CALC!",tr("Inside MAP, the LAMBDA must return a single value for each cell.")));
      return h.d[0][0];
    });
  },
  MAKEARRAY(args){
    const contoh=contohRumus("MAKEARRAY(3, 4, LAMBDA(r, c, r*c))");
    if(args.length!==3) throw new XErr("#ERR",tr("%(nama)s needs a row count, a column count, and a LAMBDA, e.g. %(contoh)s.", {nama: "MAKEARRAY", contoh}));
    const R=Math.trunc(num(scalar(args[0],"rows"))), C=Math.trunc(num(scalar(args[1],"cols")));
    cekLambda("MAKEARRAY",args[2],2,contoh);
    if(R < 1||C < 1) throw new XErr("#VALUE!",tr("The MAKEARRAY row and column counts must be at least 1."));
    if(R*C>10000) throw new XErr("#ERR",tr("In this exercise MAKEARRAY is limited to 10,000 cells."));
    const d=[];
    for(let i=1;i<=R;i++){ const row=[]; for(let j=1;j<=C;j++){
      const h=args[2].panggil([S(i),S(j)]);
      if(h.lambda||h.r!==1||h.c!==1) throw pesanSendiri(new XErr("#CALC!",tr("Inside MAKEARRAY, the LAMBDA must return a single value for each cell.")));
      row.push(h.d[0][0]);
    } d.push(row); }
    return {r:R,c:C,d};
  },
  // PERCENTOF(subset, semua) = SUM(subset) / SUM(semua)
  PERCENTOF(args){
    nargs("PERCENTOF",args,2,2);
    const semua=FN.SUM([args[1]]).d[0][0];
    if(semua===0) throw new XErr("#DIV/0!",tr("The PERCENTOF total (data_all) is 0."));
    return S(FN.SUM([args[0]]).d[0][0]/semua);
  },
  BYROW(args){ return perBarisKolom("BYROW",args,true); },
  BYCOL(args){ return perBarisKolom("BYCOL",args,false); },
  SCAN(args){ return akumulasi("SCAN",args,true); },
  REDUCE(args){ return akumulasi("REDUCE",args,false); },
  GROUPBY(args){ return groupby(args); },
  PIVOTBY(args){ return pivotby(args); },
};

/* ---------- Tanggal & jam (ADR 0015, docs/specs/modul-tanggal.md) ----------
 * Tanggal = nomor seri Excel sistem 1900 (1 = 1-1-1900; 60 = 29-2-1900 fiktif, seperti Excel), jam = pecahan hari.
 * Hitungan memakai UTC supaya tidak terpengaruh zona waktu browser. Format tampilan ("tanggal", "jam",
 * "tanggal_jam") menempel di hasil (properti fmt), satu untuk seluruh hasil tumpah seperti di Excel. */
const HARI_MS = 86400000, UTC_1900 = Date.UTC(1900,0,1), MAKS_SERI = 2958465;  // 31-12-9999
function tanggalKeSeri(y,m,d){
  y=Math.trunc(y); m=Math.trunc(m); d=Math.trunc(d);
  if(y>=0 && y < 1900) y+=1900;
  if(y < 0 || y>9999) throw new XErr("#NUM!",tr("The year must be between 1900 and 9999."));
  if(y===1900 && m===2 && d===29) return 60;
  const t=new Date(Date.UTC(2000,0,1)); t.setUTCFullYear(y, m-1, d);
  let n=Math.round((t.getTime()-UTC_1900)/HARI_MS)+1;
  if(n>=60) n++;
  if(n < 0 || n>MAKS_SERI) throw new XErr("#NUM!",tr("That date is outside the range Excel can show (1900 to 9999)."));
  return n;
}
function seriKeTanggal(s){
  s=num(s);
  if(s < 0 || s>=MAKS_SERI+1) throw new XErr("#NUM!",tr("%(x)s isn't a valid date serial number (Excel dates start at 1 = 1/1/1900).", {x: s}));
  let n=Math.floor(s);
  if(n===60) return {y:1900,m:2,d:29};
  if(n===0) return {y:1900,m:1,d:0};
  if(n>60) n--;
  const t=new Date(UTC_1900+(n-1)*HARI_MS);
  return {y:t.getUTCFullYear(), m:t.getUTCMonth()+1, d:t.getUTCDate()};
}
function hariDalamBulan(y,m){ const t=new Date(Date.UTC(2000,0,1)); t.setUTCFullYear(y,m,0); return t.getUTCDate(); }
/** Hari dalam minggu: 0 = Senin … 6 = Minggu (seri 1 = Minggu, mengikuti Excel). */
const hariKe = s => ((Math.floor(num(s))+5)%7+7)%7;
const detikDari = s => Math.round((num(s)-Math.floor(num(s)))*86400)%86400;
const pad2 = n => String(n).padStart(2,"0");
const NAMA_BULAN = {en:["January","February","March","April","May","June","July","August","September","October","November","December"],
  id:["Januari","Februari","Maret","April","Mei","Juni","Juli","Agustus","September","Oktober","November","Desember"]};
const NAMA_HARI = {en:["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"],
  id:["Senin","Selasa","Rabu","Kamis","Jumat","Sabtu","Minggu"]};
const bahasaNama = () => NAMA_BULAN[I18N.bahasa] ? I18N.bahasa : "en";
/** Tampilan nomor seri: id 15/01/2026, en 15-Jan-2026; jam hh:mm (detik bila ada). */
function tampilTanggal(v, f){
  if(typeof v!=="number" || !f) return null;
  if(f==="polos") return String(v);
  if(f==="persen") return (v*100).toLocaleString(I18N.angka,{maximumFractionDigits:2})+"%";
  if(v < 0 || v>=MAKS_SERI+1) return null;
  const jam = () => { const s=detikDari(v); return pad2(Math.floor(s/3600))+":"+pad2(Math.floor(s/60)%60)+(s%60?":"+pad2(s%60):""); };
  if(f==="jam") return jam();
  const {y,m,d}=seriKeTanggal(v);
  const tgl = I18N.bahasa==="id" ? pad2(d)+"/"+pad2(m)+"/"+y : pad2(d)+"-"+NAMA_BULAN.en[m-1].slice(0,3)+"-"+y;
  return f==="tanggal_jam" ? tgl+" "+jam() : tgl;
}
/** Teks tanggal/jam ISO (2026-01-15, 08:30, 2026-01-15 08:30) → nomor seri; null bila bukan. */
function seriDariTeks(t){
  const m=/^\s*(?:(\d{4})-(\d{1,2})-(\d{1,2}))?(?:[ T]?(\d{1,2}):(\d{2})(?::(\d{2}))?)?\s*$/.exec(String(t));
  if(!m || (!m[1] && !m[4])) return null;
  let s=0;
  if(m[1]){ if(+m[2] < 1||+m[2]>12||+m[3] < 1||+m[3]>hariDalamBulan(+m[1],+m[2])) return null; s=tanggalKeSeri(+m[1],+m[2],+m[3]); }
  if(m[4]){ if(+m[4]>23||+m[5]>59||(m[6]&&+m[6]>59)) return null; s+=(+m[4]*3600+ +m[5]*60+ +(m[6]||0))/86400; }
  return s;
}
/** Teks tanggal sesuai bahasa (DATEVALUE): ISO, id 15/01/2026, en 15-Jan-2026 atau Jan 15, 2026. */
function seriDariTeksLokal(t){
  const iso=seriDariTeks(t); if(iso!==null) return Math.floor(iso);
  const s=String(t).trim(); let m;
  const bulanDari = x => { const k=x.slice(0,3).toLowerCase(); const i=NAMA_BULAN.en.findIndex(b=>b.slice(0,3).toLowerCase()===k); const j=NAMA_BULAN.id.findIndex(b=>b.slice(0,3).toLowerCase()===k); return i>=0?i+1:j>=0?j+1:0; };
  const sah = (y,mo,d) => mo>=1&&mo<=12&&d>=1&&d<=hariDalamBulan(y,mo) ? tanggalKeSeri(y,mo,d) : null;
  if(I18N.bahasa==="id" && (m=/^(\d{1,2})[\/-](\d{1,2})[\/-](\d{4})$/.exec(s))) return sah(+m[3],+m[2],+m[1]);
  if(I18N.bahasa!=="id" && (m=/^(\d{1,2})\/(\d{1,2})\/(\d{4})$/.exec(s))) return sah(+m[3],+m[1],+m[2]);
  if((m=/^(\d{1,2})[ -]([A-Za-z]+)[ -](\d{4})$/.exec(s)) && bulanDari(m[2])) return sah(+m[3],bulanDari(m[2]),+m[1]);
  if((m=/^([A-Za-z]+) (\d{1,2}),? (\d{4})$/.exec(s)) && bulanDari(m[1])) return sah(+m[3],bulanDari(m[1]),+m[2]);
  return null;
}
const bertanggal = (a,f) => { a.fmt=f; return a; };
/** Akhir pekan untuk .INTL: kode 1–7 (dua hari), 11–17 (satu hari), atau teks 7 digit Senin…Minggu (1 = libur). */
function polaAkhirPekan(nama, w){
  if(w===null||w===undefined) return [0,0,0,0,0,1,1];
  if(typeof w==="string"){
    if(!/^[01]{7}$/.test(w) || w==="1111111") throw new XErr("#VALUE!",tr("The %(nama)s weekend text must be 7 digits of 0/1 from Monday to Sunday (1 = day off), e.g. \"0000011\", and not all 1.", {nama}));
    return [...w].map(Number);
  }
  const k=Math.trunc(num(w)), p=[0,0,0,0,0,0,0];
  if(k>=1&&k<=7){ p[(k+4)%7]=1; p[(k+5)%7]=1; return p; }   // 1 = Sabtu+Minggu, 2 = Minggu+Senin, …, 7 = Jumat+Sabtu
  if(k>=11&&k<=17){ p[(k-11+6)%7]=1; return p; }           // 11 = Minggu, 12 = Senin, …, 17 = Sabtu
  throw new XErr("#NUM!",tr("The %(nama)s weekend code must be 1–7 or 11–17, or 7 digits such as \"0000011\".", {nama}));
}
const daftarLibur = a => new Set(a ? a.d.flat().filter(v=>typeof v==="number").map(v=>Math.floor(v)) : []);
function hariKerja(nama, args, intl){
  nargs(nama,args,2,intl?4:3);
  const pola = intl ? polaAkhirPekan(nama, args[2]?scalar(args[2],"weekend"):null) : polaAkhirPekan(nama,null);
  const libur = daftarLibur(intl?args[3]:args[2]);
  const kerja = s => !pola[hariKe(s)] && !libur.has(s);
  return [pola, libur, kerja];
}
/** Nilai tanggal satu sel: angka (seri) atau teks ISO; selain itu #VALUE!. */
function seriArg(v, nama){
  if(typeof v==="string"){ const s=seriDariTeks(v); if(s!==null) return s; throw new XErr("#VALUE!",tr("%(nama)s needs a date, but \"%(x)s\" is text. Use DATE(2026,1,15) or a cell that contains a real date.", {nama, x: v})); }
  if(typeof v==="boolean") throw new XErr("#VALUE!",tr("%(nama)s needs a date, not TRUE/FALSE.", {nama}));
  return num(v);
}
/** TEXT: kode tanggal (d dd ddd dddd m mm mmm mmmm yy yyyy h hh m mm s ss AM/PM) dan kode angka sederhana. */
function formatTeks(v, kode){
  kode=txt(kode);
  if(typeof v!=="number"){ if(typeof v==="string" && v.trim()!=="" && !isNaN(Number(v))) v=Number(v); else return txt(v); }
  const angka=/^[#0,]*0?(\.0+)?%?$/;
  if(angka.test(kode) && /0|#/.test(kode)){
    const persen=kode.endsWith("%"), x=persen?v*100:v, desimal=(kode.split(".")[1]||"").replace("%","").length;
    const ribuan=kode.includes(",");
    const s=Math.abs(x).toFixed(desimal), [bulat,pecahan]=s.split(".");
    const sepR = I18N.bahasa==="id"?".":",", sepD = I18N.bahasa==="id"?",":".";
    const b = ribuan ? bulat.replace(/\B(?=(\d{3})+(?!\d))/g, sepR) : bulat;
    return (x < 0?"-":"")+b+(pecahan?sepD+pecahan:"")+(persen?"%":"");
  }
  const {y,m,d}=seriKeTanggal(v), det=detikDari(v), jam=Math.floor(det/3600), mnt=Math.floor(det/60)%60, dtk=det%60;
  const ampm=/AM\/PM/i.test(kode), b=bahasaNama();
  const tok=kode.match(/AM\/PM|yyyy|yy|mmmm|mmm|mm|m|dddd|ddd|dd|d|hh|h|ss|s|"[^"]*"|\\.|./gi)||[];
  const KODE=/^(yyyy|yy|mmmm|mmm|mm|m|dddd|ddd|dd|d|hh|h|ss|s|am\/pm)$/i;
  let out="", adaJam=false;
  tok.forEach((t,i)=>{
    const k=t.toLowerCase();
    const kodeBerikut = tok.slice(i+1).find(x=>KODE.test(x));
    const menit = (k==="m"||k==="mm") && (adaJam || (kodeBerikut && /^s+$/i.test(kodeBerikut)));
    if(k==="yyyy") out+=y; else if(k==="yy") out+=pad2(y%100);
    else if(menit) out+=k==="mm"?pad2(mnt):mnt;
    else if(k==="mmmm") out+=NAMA_BULAN[b][m-1]; else if(k==="mmm") out+=NAMA_BULAN[b][m-1].slice(0,3);
    else if(k==="mm") out+=pad2(m); else if(k==="m") out+=m;
    else if(k==="dddd") out+=NAMA_HARI[b][hariKe(v)]; else if(k==="ddd") out+=NAMA_HARI[b][hariKe(v)].slice(0,3);
    else if(k==="dd") out+=pad2(d); else if(k==="d") out+=d;
    else if(k==="hh"||k==="h"){ const h=ampm?((jam+11)%12)+1:jam; out+=k==="hh"?pad2(h):h; adaJam=true; return; }
    else if(k==="ss") out+=pad2(dtk); else if(k==="s") out+=dtk;
    else if(k==="am/pm") out+=jam < 12?"AM":"PM";
    else if(t.startsWith('"')) out+=t.slice(1,-1); else if(t.startsWith("\\")) out+=t.slice(1);
    else out+=t;
    if(KODE.test(t)) adaJam=false;
  });
  return out;
}
const FN_TANGGAL = {
  DATE(args){ nargs("DATE",args,3,3); return bertanggal(perSel("DATE",args,([y,m,d])=>tanggalKeSeri(num(y),num(m),num(d))),"tanggal"); },
  YEAR(args){ nargs("YEAR",args,1,1); return bertanggal(mapA(args[0],v=>seriKeTanggal(seriArg(v,"YEAR")).y),"polos"); },
  MONTH(args){ nargs("MONTH",args,1,1); return mapA(args[0],v=>seriKeTanggal(seriArg(v,"MONTH")).m); },
  DAY(args){ nargs("DAY",args,1,1); return mapA(args[0],v=>seriKeTanggal(seriArg(v,"DAY")).d); },
  TODAY(args){ nargs("TODAY",args,0,0); const t=new Date(); return bertanggal(S(tanggalKeSeri(t.getFullYear(),t.getMonth()+1,t.getDate())),"tanggal"); },
  NOW(args){ nargs("NOW",args,0,0); const t=new Date(); return bertanggal(S(tanggalKeSeri(t.getFullYear(),t.getMonth()+1,t.getDate())+(t.getHours()*3600+t.getMinutes()*60+t.getSeconds())/86400),"tanggal_jam"); },
  DATEVALUE(args){
    nargs("DATEVALUE",args,1,1);
    return bertanggal(mapA(args[0],v=>{
      const s = typeof v==="string" ? seriDariTeksLokal(v) : null;
      if(s===null) throw new XErr("#VALUE!",tr("DATEVALUE can't read \"%(x)s\" as a date. It needs text such as \"2026-01-15\".", {x: txt(v)}));
      return s;
    }),"tanggal");
  },
  EDATE(args){
    nargs("EDATE",args,2,2);
    return bertanggal(perSel("EDATE",args,([s,n])=>{ const t=seriKeTanggal(seriArg(s,"EDATE")); const bln=t.m-1+Math.trunc(num(n)), y=t.y+Math.floor(bln/12), m=((bln%12)+12)%12+1; return tanggalKeSeri(y,m,Math.min(t.d,hariDalamBulan(y,m))); }),"tanggal");
  },
  EOMONTH(args){
    nargs("EOMONTH",args,2,2);
    return bertanggal(perSel("EOMONTH",args,([s,n])=>{ const t=seriKeTanggal(seriArg(s,"EOMONTH")); const bln=t.m-1+Math.trunc(num(n)), y=t.y+Math.floor(bln/12), m=((bln%12)+12)%12+1; return tanggalKeSeri(y,m,hariDalamBulan(y,m)); }),"tanggal");
  },
  WEEKDAY(args){
    nargs("WEEKDAY",args,1,2);
    const jenis=args[1]?Math.trunc(num(scalar(args[1],"return_type"))):1;
    // geser: hari Senin (0) → nilai pertama di setiap jenis
    const awal={1:6,2:0,3:0,11:0,12:1,13:2,14:3,15:4,16:5,17:6}[jenis];
    if(awal===undefined) throw new XErr("#NUM!",tr("WEEKDAY return_type must be 1, 2, 3, or 11–17."));
    return mapA(args[0],v=>{ const h=hariKe(seriArg(v,"WEEKDAY")); return ((h-awal+7)%7)+(jenis===3?0:1); });
  },
  WORKDAY(args){ return kerjaMaju("WORKDAY",args,false); },
  "WORKDAY.INTL"(args){ return kerjaMaju("WORKDAY.INTL",args,true); },
  NETWORKDAYS(args){ return hitungKerja("NETWORKDAYS",args,false); },
  "NETWORKDAYS.INTL"(args){ return hitungKerja("NETWORKDAYS.INTL",args,true); },
  TIME(args){
    nargs("TIME",args,3,3);
    return bertanggal(perSel("TIME",args,([h,m,s])=>{ const t=Math.trunc(num(h))*3600+Math.trunc(num(m))*60+Math.trunc(num(s)); if(t < 0) throw new XErr("#NUM!",tr("TIME can't be negative.")); return (t%86400)/86400; }),"jam");
  },
  HOUR(args){ nargs("HOUR",args,1,1); return mapA(args[0],v=>Math.floor(detikDari(seriArg(v,"HOUR"))/3600)); },
  MINUTE(args){ nargs("MINUTE",args,1,1); return mapA(args[0],v=>Math.floor(detikDari(seriArg(v,"MINUTE"))/60)%60); },
  SECOND(args){ nargs("SECOND",args,1,1); return mapA(args[0],v=>detikDari(seriArg(v,"SECOND"))%60); },
  TEXT(args){ nargs("TEXT",args,2,2); return perSel("TEXT",args,([v,k])=>formatTeks(v,k)); },
  MOD(args){
    nargs("MOD",args,2,2);
    return perSel("MOD",args,([n,d])=>{ n=num(n); d=num(d); if(d===0) throw new XErr("#DIV/0!",tr("MOD by 0: the divisor can't be 0.")); return n-d*Math.floor(n/d); });
  },
  INT(args){ nargs("INT",args,1,1); return mapA(args[0],v=>Math.floor(num(v))); },
  ROUND(args){ nargs("ROUND",args,2,2); return perSel("ROUND",args,([n,k])=>bulatkan(num(n),Math.trunc(num(k)))); },
  ROUNDUP(args){ nargs("ROUNDUP",args,2,2); return perSel("ROUNDUP",args,([n,k])=>bulatkanArah(num(n),Math.trunc(num(k)),Math.ceil)); },
  ROUNDDOWN(args){ nargs("ROUNDDOWN",args,2,2); return perSel("ROUNDDOWN",args,([n,k])=>bulatkanArah(num(n),Math.trunc(num(k)),Math.floor)); },
  TRUNC(args){ nargs("TRUNC",args,1,2); return perSel("TRUNC",[args[0],args.length>1?args[1]:{r:1,c:1,d:[[0]]}],([n,k])=>bulatkanArah(num(n),Math.trunc(num(k)),Math.floor)); },
  CEILING(args){
    nargs("CEILING",args,2,2);
    return perSel("CEILING",args,([n,k])=>{ n=num(n); k=num(k); if(k===0) return 0; if(n>0&&k < 0) throw new XErr("#NUM!",tr("In CEILING, a positive number needs a positive significance.")); return bersih(Math.ceil(n/k-1e-9)*k); });
  },
  MROUND(args){
    nargs("MROUND",args,2,2);
    return perSel("MROUND",args,([n,k])=>{ n=num(n); k=num(k); if(k===0) return 0; if(n*k < 0) throw new XErr("#NUM!",tr("In MROUND, the number and the multiple must have the same sign.")); return bersih(Math.round(n/k+1e-9*Math.sign(n/k))*k); });
  },
  FLOOR(args){
    nargs("FLOOR",args,2,2);
    return perSel("FLOOR",args,([n,k])=>{ n=num(n); k=num(k); if(k===0) throw new XErr("#DIV/0!",tr("FLOOR by 0: the significance can't be 0.")); if(n>0&&k < 0) throw new XErr("#NUM!",tr("In FLOOR, a positive number needs a positive significance.")); return bersih(Math.floor(n/k+1e-9)*k); });
  },
  ISNUMBER(args){ nargs("ISNUMBER",args,1,1); return mapA(args[0],v=>typeof v==="number"); },
  ISTEXT(args){ nargs("ISTEXT",args,1,1); return mapA(args[0],v=>typeof v==="string"&&!KODE_GALAT.has(v)); },
};
/** Buang galat pembulatan biner (0.1+0.2) supaya hasil jam/menit tampil rapi. */
const bersih = x => Math.round(x*1e12)/1e12;
function bulatkan(n,k){ const f=Math.pow(10,k); return bersih(Math.sign(n)*Math.round(Math.abs(n)*f+1e-9)/f)+0; }  // +0: tanpa -0
/** ROUNDUP/ROUNDDOWN/TRUNC: menjauhi (ceil) atau mendekati (floor) nol pada k digit; toleransi galat biner. */
function bulatkanArah(n,k,arah){ const f=Math.pow(10,k), x=Math.abs(n)*f; return bersih(Math.sign(n)*(arah===Math.ceil?Math.ceil(x-1e-9):Math.floor(x+1e-9))/f)+0; }
function kerjaMaju(nama, args, intl){
  const [, libur, kerja]=hariKerja(nama,args,intl);
  return bertanggal(perSel(nama,[args[0],args[1]],([s,n])=>{
    let t=Math.floor(seriArg(s,nama)), sisa=Math.trunc(num(n)); const arah=Math.sign(sisa);
    while(sisa!==0){ t+=arah; if(t < 1||t>MAKS_SERI) throw new XErr("#NUM!",tr("%(nama)s goes past the dates Excel can show.", {nama})); if(kerja(t)) sisa-=arah; }
    return t;
  }),"tanggal");
}
function hitungKerja(nama, args, intl){
  const [, , kerja]=hariKerja(nama,args,intl);
  return perSel(nama,[args[0],args[1]],([a,b])=>{
    a=Math.floor(seriArg(a,nama)); b=Math.floor(seriArg(b,nama));
    const arah=a<=b?1:-1; let n=0;
    if(Math.abs(b-a)>40000) throw new XErr("#NUM!",tr("In this exercise %(nama)s is limited to about 100 years.", {nama}));
    for(let t=a;;t+=arah){ if(kerja(t)) n++; if(t===b) break; }
    return n*arah;
  });
}

Object.assign(FN, FN_TANGGAL);

/* ---------- BYROW, BYCOL, SCAN, REDUCE (docs/specs/pelajaran-byrow.md) ---------- */
// Contoh rumus di dalam pesan memakai pemisah sesuai bahasa halaman (Indonesia: titik koma).
const contohRumus = r => I18N.bahasa==="id" ? r.replace(/, /g,"; ") : r;
const SATU_PER_BARIS = trN("Inside BYROW, the LAMBDA must return a single value for each row, e.g. SUM(r) or MAX(r).");
const SATU_PER_KOLOM = trN("Inside BYCOL, the LAMBDA must return a single value for each column, e.g. SUM(c) or MAX(c).");
function cekLambda(nama, f, n, contoh){
  if(!f||!f.lambda) throw new XErr("#VALUE!",tr("The last %(nama)s argument must be a LAMBDA, e.g. %(contoh)s.", {nama, contoh}));
  if(f.n!==n) throw new XErr("#VALUE!",tr("The LAMBDA in %(nama)s must have %(n)s parameter(s), but it has %(m)s.", {nama, n, m: f.n}));
}
function perBarisKolom(nama, args, perBaris){
  const contoh = contohRumus(perBaris ? "BYROW(B2:E9, LAMBDA(r, SUM(r)))" : "BYCOL(B2:E9, LAMBDA(c, SUM(c)))");
  if(args.length!==2) throw new XErr("#ERR",tr("%(nama)s needs an array and a LAMBDA, e.g. %(contoh)s.", {nama, contoh}));
  const [a,f]=args;
  if(!a||a.lambda) throw new XErr("#VALUE!",tr("The first %(nama)s argument must be a range or array.", {nama}));
  cekLambda(nama,f,1,contoh);
  const n = perBaris ? a.r : a.c;
  const hasil=[];
  for(let i=0;i < n;i++){
    const bagian = perBaris ? {r:1,c:a.c,d:[a.d[i].slice()]} : {r:a.r,c:1,d:a.d.map(row=>[row[i]])};
    const h=f.panggil([bagian]);
    if(h.lambda||h.r!==1||h.c!==1) throw pesanSendiri(new XErr("#CALC!",tr(perBaris ? SATU_PER_BARIS : SATU_PER_KOLOM)));
    hasil.push(h.d[0][0]);
  }
  return perBaris ? {r:n,c:1,d:hasil.map(v=>[v])} : {r:1,c:n,d:[hasil]};
}
function akumulasi(nama, args, simpanSemua){
  const contoh = contohRumus(simpanSemua ? "SCAN(0, B2:E2, LAMBDA(a, v, a+v))" : "REDUCE(0, B2:E2, LAMBDA(a, v, a+v))");
  if(args.length!==3) throw new XErr("#ERR",tr("%(nama)s needs a starting value, an array, and a LAMBDA, e.g. %(contoh)s.", {nama, contoh}));
  const [awal,a,f]=args;
  if(!a||a.lambda) throw new XErr("#VALUE!",tr("The second %(nama)s argument must be a range or array.", {nama}));
  cekLambda(nama,f,2,contoh);
  if(awal&&awal.lambda) throw new XErr("#VALUE!",tr("The starting value of %(nama)s can't be a LAMBDA.", {nama}));
  let acc = awal===null||awal===undefined ? S(null) : awal;
  if(simpanSemua&&(acc.r!==1||acc.c!==1)) throw new XErr("#VALUE!",tr("The starting value of SCAN must be a single value."));
  const d=a.d.map(row=>row.map(v=>{
    acc=f.panggil([acc,S(v)]);
    if(acc.lambda) throw pesanSendiri(new XErr("#CALC!",tr("Inside %(nama)s, the LAMBDA can't return another LAMBDA.", {nama})));
    if(simpanSemua&&(acc.r!==1||acc.c!==1)) throw pesanSendiri(new XErr("#CALC!",tr("Inside SCAN, the LAMBDA must return a single value at each step.")));
    return simpanSemua?acc.d[0][0]:null;
  }));
  return simpanSemua ? {r:a.r,c:a.c,d} : acc;
}

/* ---------- GROUPBY & PIVOTBY (docs/specs/pelajaran-groupby.md) ---------- */
// Nama fungsi tanpa kurung yang boleh dipakai sebagai LAMBDA (eta lambda), mis. GROUPBY(..., SUM).
const ETA = ["SUM","AVERAGE","COUNT","COUNTA","MAX","MIN"];
const LABEL_TOTAL = trN("Total");
const belum = (nama, apa) => new XErr("#VALUE!",tr("%(nama)s: %(apa)s", {nama, apa})+" "+tr(BELUM_DIDUKUNG));
const kolom = (a,j) => ({r:a.r,c:1,d:a.d.map(row=>[row[j]])});
function opsiAngka(a, nama, bawaan){ return a===null||a===undefined ? bawaan : num(scalar(a,nama)); }
function cekLarik(nama, a, arg){
  if(!a||a.lambda) throw new XErr("#VALUE!",tr("The %(arg)s argument of %(nama)s must be a range or array.", {arg, nama}));
}
function cekFungsi(nama, f){
  if(!f||!f.lambda) throw new XErr("#VALUE!",tr("The function argument of %(nama)s must be a function name such as SUM, or a LAMBDA, e.g. LAMBDA(x, MAX(x)-MIN(x)).", {nama}));
  if(f.n!==1) throw new XErr("#VALUE!",tr("The LAMBDA in %(nama)s must have exactly one parameter (the values of one group).", {nama}));
}
/** Hitung fungsi agregat atas sekumpulan nilai satu kolom; hasilnya harus satu nilai. */
function agregat(nama, f, nilai){
  const h=f.panggil([{r:Math.max(nilai.length,1),c:1,d:nilai.length?nilai.map(v=>[v]):[[null]]}]);
  if(h.lambda||h.r!==1||h.c!==1) throw pesanSendiri(new XErr("#CALC!",tr("Inside %(nama)s, the function must return a single value for each group.", {nama})));
  return h.d[0][0];
}
/** Mode judul: 0 tidak ada, 1 ada tapi disembunyikan, 3 ada dan ditampilkan. Kosong = deteksi otomatis. */
function modeJudul(nama, a, nilai){
  if(a===null||a===undefined){
    const ada = nilai.r>1 && typeof nilai.d[0][0]==="string" && typeof nilai.d[1][0]==="number";
    return ada?3:0;
  }
  const m=num(scalar(a,"field_headers"));
  if(m===2) throw belum(nama, tr("field_headers 2 (generated headers)"));
  if(![0,1,3].includes(m)) throw new XErr("#VALUE!",tr("field_headers must be 0, 1, 2, or 3."));
  return m;
}
function barisTerpakai(nama, tinggi, filter, judul){
  let idx=Array.from({length:tinggi},(_,i)=>i).slice(judul?1:0);
  if(filter){
    if(filter.c!==1||filter.r!==tinggi) throw new XErr("#VALUE!",tr("filter_array must be one column as tall as the row fields (%(n)s rows).", {n: tinggi}));
    idx=idx.filter(i=>truthyIf(filter.d[i][0],nama));
  }
  if(!idx.length) throw pesanSendiri(new XErr("#CALC!",tr("%(nama)s found no rows to group (filter_array is FALSE everywhere).", {nama})));
  return idx;
}
/** Kelompokkan indeks baris menurut kunci (array nilai), urutan kemunculan pertama. */
function kelompokkan(idx, kunci){
  const peta=new Map();
  for(const i of idx){ const k=kunci(i), s=JSON.stringify(k); if(!peta.has(s)) peta.set(s,{k,idx:[]}); peta.get(s).idx.push(i); }
  return [...peta.values()];
}
function bandingKunci(a,b){ for(let j=0;j < a.length;j++){ const k=compare(a[j],b[j]); if(k) return k; } return 0; }
function urutkanBaris(nama, baris, urut, lebar){
  baris.sort((x,y)=>bandingKunci(x.kunci,y.kunci));
  if(urut===null) return;
  const n=Math.trunc(urut);
  if(!n||Math.abs(n)>lebar) throw new XErr("#VALUE!",tr("sort_order must be a column number of the result between 1 and %(n)s (negative for descending).", {n: lebar}));
  const j=Math.abs(n)-1, arah=n>0?1:-1;
  baris.sort((x,y)=>arah*compare(x.isi[j],y.isi[j]));  // sort stabil: seri tetap urut kunci
}
function groupby(args){
  const N="GROUPBY";
  if(args.length<3) throw new XErr("#ERR",tr("GROUPBY needs at least row_fields, values, and a function, e.g. GROUPBY(A2:A13, D2:D13, SUM)."));
  if(args.length>7) throw belum(N, tr("the field_relationship argument"));
  const [baris,nilai,f]=args;
  cekLarik(N,baris,"row_fields"); cekLarik(N,nilai,"values"); cekFungsi(N,f);
  if(baris.r!==nilai.r) throw new XErr("#VALUE!",tr("row_fields (%(a)s rows) and values (%(b)s rows) must be the same height.", {a: baris.r, b: nilai.r}));
  const judul=modeJudul(N,args[3],nilai);
  let total=opsiAngka(args[4],"total_depth",1);
  if(![0,1,-1,2,-2].includes(total)) throw new XErr("#VALUE!",tr("total_depth must be 0, 1, 2, -1, or -2."));
  if(Math.abs(total)===2){ if(baris.c>1) throw belum(N, tr("subtotals (total_depth 2)")); total=Math.sign(total); }
  const urut=opsiAngka(args[5],"sort_order",null);
  const idx=barisTerpakai(N,baris.r,args[6],judul);
  const hitungKelompok = ii => Array.from({length:nilai.c},(_,j)=>agregat(N,f,ii.map(i=>nilai.d[i][j])));
  const hasil=kelompokkan(idx,i=>baris.d[i].slice()).map(g=>({kunci:g.k, isi:[...g.k, ...hitungKelompok(g.idx)]}));
  urutkanBaris(N,hasil,urut,baris.c+nilai.c);
  const d=hasil.map(x=>x.isi);
  if(total){
    const t=[tr(LABEL_TOTAL), ...Array(baris.c-1).fill(""), ...hitungKelompok(idx)];
    if(total>0) d.push(t); else d.unshift(t);
  }
  if(judul===3) d.unshift([...baris.d[0], ...nilai.d[0]]);
  return {r:d.length,c:d[0].length,d};
}
function pivotby(args){
  const N="PIVOTBY";
  if(args.length<4) throw new XErr("#ERR",tr("PIVOTBY needs at least row_fields, col_fields, values, and a function, e.g. PIVOTBY(A2:A13, C2:C13, D2:D13, SUM)."));
  if(args.length>10) throw belum(N, tr("the relative_to argument"));
  const [baris,kol,nilai,f]=args;
  cekLarik(N,baris,"row_fields"); cekLarik(N,kol,"col_fields"); cekLarik(N,nilai,"values"); cekFungsi(N,f);
  if(baris.c>1||kol.c>1||nilai.c>1) throw belum(N, tr("more than one column in row_fields, col_fields, or values"));
  if(baris.r!==kol.r||baris.r!==nilai.r) throw new XErr("#VALUE!",tr("row_fields, col_fields, and values must all be the same height."));
  const judul=modeJudul(N,args[4],nilai);
  if(judul===3) throw belum(N, tr("headers in the result. Select the data without its header row, e.g. A2:A13"));
  const totB=opsiAngka(args[5],"row_total_depth",1), totK=opsiAngka(args[7],"col_total_depth",1);
  for(const t of [totB,totK]) if(![0,1,-1].includes(t)) throw (Math.abs(t)===2 ? belum(N, tr("subtotals (total_depth 2)")) : new XErr("#VALUE!",tr("The total_depth arguments of PIVOTBY must be 0, 1, or -1.")));
  const urutB=opsiAngka(args[6],"row_sort_order",null), urutK=opsiAngka(args[8],"col_sort_order",1);
  if(![1,-1].includes(urutK)) throw belum(N, tr("col_sort_order other than 1 or -1"));
  const idx=barisTerpakai(N,baris.r,args[9],judul);
  const kelK=kelompokkan(idx,i=>[kol.d[i][0]]).sort((x,y)=>urutK*bandingKunci(x.k,y.k));
  const sel=(ii)=>ii.length?agregat(N,f,ii.map(i=>nilai.d[i][0])):"";
  const tambahTotal=(isi,t)=> totK>0 ? [...isi,t] : totK<0 ? [t,...isi] : isi;
  const hasil=kelompokkan(idx,i=>[baris.d[i][0]]).map(g=>{
    const ada=new Set(g.idx);
    const isi=kelK.map(k=>sel(k.idx.filter(i=>ada.has(i))));
    return {kunci:g.k, isi:[g.k[0], ...tambahTotal(isi, sel(g.idx))]};
  });
  const lebar=1+kelK.length+(totK?1:0);
  urutkanBaris(N,hasil,urutB,lebar);
  const d=hasil.map(x=>x.isi);
  if(totB){
    const t=[tr(LABEL_TOTAL), ...tambahTotal(kelK.map(k=>sel(k.idx)), sel(idx))];
    if(totB>0) d.push(t); else d.unshift(t);
  }
  d.unshift(["", ...tambahTotal(kelK.map(k=>k.k[0]), tr(LABEL_TOTAL))]);
  return {r:d.length,c:lebar,d};
}
const escRe = s => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
/** Pola regex Excel (PCRE2) → RegExp JavaScript. case_sensitivity: 0 peka (bawaan), 1 tidak peka. */
function regexDari(nama, pola, peka, global){
  let p=txt(pola), flag=global?"g":"";
  if(p==="") throw new XErr("#VALUE!",tr("The %(nama)s pattern can't be empty.", {nama}));
  const k=num(peka);
  if(k!==0&&k!==1) throw new XErr("#VALUE!",tr("case_sensitivity must be 0 (case-sensitive) or 1 (ignore case)."));
  if(k===1) flag+="i";
  if(p.startsWith("(?i)")){ p=p.slice(4); if(!flag.includes("i")) flag+="i"; }
  p=p.replace(/\\A/g,"^").replace(/\\[zZ]/g,"$");
  try { return new RegExp(p,flag); }
  catch(e){ throw new XErr("#VALUE!",tr("The %(nama)s pattern isn't a valid regular expression. Check brackets and backslashes.", {nama})); }
}
/** Pemisah teks TEXTBEFORE/TEXTAFTER: satu nilai teks (beberapa pemisah sekaligus belum didukung). */
function pemisahTunggal(nama,a){
  if(a.r!==1||a.c!==1) throw new XErr("#VALUE!",tr("In this practice sheet, %(nama)s takes one delimiter at a time, e.g. \", \".", {nama}));
  return txt(a.d[0][0]);
}
/** TEXTBEFORE/TEXTAFTER per sel: (text, delimiter, [instance_num], [match_mode], [match_end], [if_not_found]). */
function potongTeks(nama,args,sebelum){
  nargs(nama,args,2,6);
  if(args[1]===null) throw new XErr("#ERR",tr("The %(nama)s delimiter can't be empty. Use quotes, e.g. \" \" for a space.", {nama}));
  const pemisah=pemisahTunggal(nama,args[1]);
  const ke=args[2]?Math.trunc(num(scalar(args[2],"instance_num"))):1;
  const mode=args[3]?num(scalar(args[3],"match_mode")):0, ujung=args[4]?num(scalar(args[4],"match_end")):0;
  const gagal=args[5]||null;
  if(ke===0) throw new XErr("#VALUE!",tr("%(nama)s instance_num can't be 0: use 1 for the first match, or -1 to count from the end.", {nama}));
  return perSel(nama,[args[0]],([v])=>{
    const t=txt(v);
    if(Math.abs(ke)>t.length && t.length) return "#VALUE!";
    const cari = mode===1 ? t.toLowerCase() : t, d = mode===1 ? pemisah.toLowerCase() : pemisah;
    let mulai=-1, akhir=-1;
    if(d===""){ mulai=akhir=ke>0?0:t.length; }
    else {
      const pos=[]; for(let i=cari.indexOf(d); i>=0; i=cari.indexOf(d,i+d.length)) pos.push(i);
      const n=Math.abs(ke);
      if(ke>0){ if(n<=pos.length){ mulai=pos[n-1]; akhir=mulai+d.length; } else if(ujung===1&&n===pos.length+1){ mulai=akhir=t.length; } }
      else { if(n<=pos.length){ mulai=pos[pos.length-n]; akhir=mulai+d.length; } else if(ujung===1&&n===pos.length+1){ mulai=akhir=0; } }
    }
    if(mulai<0) return gagal ? gagal.d[0][0] : "#N/A";
    return sebelum ? t.slice(0,mulai) : t.slice(akhir);
  });
}
/** Nilai TRUE/FALSE untuk AND/OR: di rentang, teks dan sel kosong diabaikan; nilai tunggal berupa teks ditolak. */
function nilaiLogika(nama,args){
  if(!args.length||args.some(a=>a===null)) throw new XErr("#ERR",tr("One of the %(nama)s arguments is empty.", {nama}));
  const out=[];
  for(const a of args){ const tunggal=a.r===1&&a.c===1;
    for(const row of a.d) for(const v of row){
      if(typeof v==="string"&&KODE_GALAT.has(v)) throw new XErr(v,tr("There is a %(v)s in the data being calculated.", {v}));
      if(typeof v==="boolean"||typeof v==="number") out.push(typeof v==="boolean"?v:v!==0);
      else if(tunggal&&v!==null) throw new XErr("#VALUE!",tr("%(nama)s needs TRUE/FALSE values, not the text \"%(x)s\".", {nama, x: v}));
    } }
  if(!out.length) throw new XErr("#VALUE!",tr("%(nama)s found no TRUE/FALSE values.", {nama}));
  return out;
}
/** Tandai error yang pesannya sudah spesifik, supaya explain() tidak menggantinya dengan pesan umum kode itu. */
const pesanSendiri = e => { e.pesanSendiri=true; return e; };

function evaluate(src, grid){
  const toks=tokenize(src); let p=0;
  let lingkup=new Map();  // nama LET dan parameter LAMBDA (huruf besar) -> nilai
  const peek=()=>toks[p], next=()=>toks[p++];
  const isOp=v=>peek()&&peek().t==="op"&&peek().v===v;
  const expect=t=>{ const k=next(); if(!k||k.t!==t) throw new XErr("#ERR", t===")"?tr("A closing bracket ) is missing."):tr("Expected \"%(x)s\".", {x: t})); };
  const CMP=["=","<>","<",">","<=",">="];
  function expr(){ return comparison(); }
  function comparison(){ let a=concat(); while(peek()&&peek().t==="op"&&CMP.includes(peek().v)){ const op=next().v, b=concat(); a=bc(a,b,(x,y)=>cmp(op,x,y)); } return a; }
  function concat(){ let a=add(); while(isOp("&")){ next(); const b=add(); a=bc(a,b,(x,y)=>txt(x)+txt(y)); } return a; }
  function add(){ let a=mul(); while(isOp("+")||isOp("-")){ const op=next().v, b=mul(), f=formatOperasi(op,a.fmt,b.fmt); a=bc(a,b,(x,y)=>op==="+"?num(x)+num(y):num(x)-num(y)); if(f) a.fmt=f; } return a; }
  function mul(){ let a=unary(); while(isOp("*")||isOp("/")){ const op=next().v, b=unary(); a=bc(a,b,(x,y)=>{ if(op==="/"){ if(num(y)===0) throw new XErr("#DIV/0!",tr("Division by zero.")); return num(x)/num(y);} return num(x)*num(y); }); } return a; }
  // @ = irisan implisit: dari rentang satu kolom, ambil sel di baris yang sama dengan sel rumus (grid.barisRumus)
  function irisan(){
    next();
    const t=peek();
    if(t&&t.t==="ref"){
      next(); const b=grid.barisRumus;
      if(t.r1===t.r2&&t.c1===t.c2) return S(grid[t.r1]&&grid[t.r1][t.c1]!==undefined?grid[t.r1][t.c1]:null);
      if(t.c1!==t.c2||b===undefined||b < t.r1||b>t.r2) throw new XErr("#VALUE!",tr("@%(x)s doesn't intersect the formula cell's row. The @ operator takes one cell from the same row.", {x: t.txt}));
      return S(grid[b]&&grid[b][t.c1]!==undefined?grid[b][t.c1]:null);
    }
    const v=unary(); return S(v.d[0][0]);
  }
  function unary(){ if(isOp("@")) return irisan(); if(isOp("-")){ next(); return mapA(unary(),x=>-num(x)); } if(isOp("+")){ next(); return unary(); } return primary(); }
  function primary(){
    let t=next();
    if(!t) throw new XErr("#ERR",tr("The formula is incomplete."));
    if(t.t==="num"||t.t==="str") return S(t.v);
    if(t.t==="arr") return {r:t.d.length,c:t.d[0].length,d:t.d.map(b=>b.slice())};
    if(t.t==="spill"){
      const sp=grid.spill&&grid.spill[addr(t.r,t.c)];
      if(!sp) throw new XErr("#REF!",tr("%(sel)s isn't a formula cell with a spilled result, so %(x)s doesn't refer to anything.", {sel: addr(t.r,t.c), x: t.txt}));
      t={t:"ref",r1:sp.r1,c1:sp.c1,r2:sp.r2,c2:sp.c2};
    }
    if(t.t==="tabel") t=rujukTabel(grid,t);
    if(t.t==="ref"){ const d=[]; for(let r=t.r1;r<=t.r2;r++){ const row=[]; for(let c=t.c1;c<=t.c2;c++) row.push(grid[r]&&grid[r][c]!==undefined?grid[r][c]:null); d.push(row);} const hasil={r:t.r2-t.r1+1,c:t.c2-t.c1+1,d}; const f=formatRentang(grid,t); if(f) hasil.fmt=f; return hasil; }
    if(t.t==="("){ const v=expr(); expect(")"); return v; }
    if(t.t==="name"){
      if(peek()&&peek().t==="("){
        if(t.v==="LET") return bacaLet();
        if(t.v==="LAMBDA") return bacaLambda();
        const f=lingkup.get(t.v);
        if(f&&f.lambda) return f.panggil(argumenPanggil());
        next(); const args=[];
        const kosong=()=>peek()&&(peek().t===","||peek().t===")");
        // IFERROR: error di argumen pertama ditangkap (kecuali salah tulis rumus), lalu lanjut membaca setelah argumen itu
        const argumen = i => {
          if((t.v!=="IFERROR"&&t.v!=="IFNA")||i!==0) return expr();
          let akhir=toks.length;
          for(let k=p,d=0;k < toks.length;k++){ const u=toks[k]; if(u.t==="(") d++; else if(u.t===")"){ if(d===0){ akhir=k; break; } d--; } else if(u.t===","&&d===0){ akhir=k; break; } }
          try { return expr(); }
          catch(e){ if(!(e instanceof XErr)||e.code==="#ERR") throw e; p=akhir; return {r:1,c:1,d:[[e.code]],galat:e}; }
        };
        if(!(peek()&&peek().t===")")){ args.push(kosong()?null:argumen(0)); while(peek()&&peek().t===","){ next(); args.push(kosong()?null:argumen(args.length)); } }
        expect(")");
        if(!FN[t.v]) throw new XErr("#NAME?",tr("Unknown function \"%(x)s\".%(lanjut)s", {x: t.v, lanjut: " "+tr(CEK_EJAAN)}));
        // initial_value SCAN/REDUCE boleh kosong
        if(args[0]===null && t.v!=="SCAN" && t.v!=="REDUCE") throw new XErr("#ERR",tr("The first %(x)s argument can't be empty.", {x: t.v}));
        try { return teruskanFormat(t.v, args, FN[t.v](args)); }
        catch(e){ if(e instanceof XErr) throw e; throw new XErr("#ERR",tr("One of the %(x)s arguments is empty or incomplete.", {x: t.v})); }
      }
      if(lingkup.has(t.v)) return lingkup.get(t.v);
      if(t.v==="TRUE") return S(true); if(t.v==="FALSE") return S(false);
      if(grid.tabel&&grid.tabel[t.v.toLowerCase()]){ const T=grid.tabel[t.v.toLowerCase()]; const d=[]; for(let r=T.r1;r<=T.r2;r++){ d.push(grid[r].slice(T.c1,T.c2+1)); } return {r:d.length,c:d[0].length,d}; }
      // eta lambda: SUM tanpa kurung = LAMBDA(x, SUM(x))
      if(ETA.includes(t.v)){ const nama=t.v; return {lambda:true, n:1, r:1, c:1, d:[["#CALC!"]], panggil:a=>{ if(a.length!==1) throw new XErr("#VALUE!",tr("This LAMBDA expects %(n)s value(s), but it was given %(m)s.", {n: 1, m: a.length})); return FN[nama](a); }}; }
      if(lingkup.size) throw new XErr("#NAME?",tr("\"%(x)s\" isn't one of the names defined in LET or LAMBDA (%(nama)s). Check the spelling; text must be in quotes.", {x: t.asli, nama: [...lingkup.keys()].map(k=>k.toLowerCase()).join(", ")}));
      throw new XErr("#NAME?",tr("\"%(x)s\" isn't recognized. Text must be in quotes, e.g. \"Bali\".", {x: t.v}));
    }
    throw new XErr("#ERR",tr("Unexpected \"%(x)s\" here.", {x: t.v||t.t}));
  }
  /* ---------- LET & LAMBDA (docs/specs/pelajaran-let-lambda.md) ---------- */
  const NAMA_SEL = trN("Names in LET and LAMBDA can't look like a cell address (%(x)s). Use a name such as rate or tax_rate.");
  // posisi token: nama diikuti koma = nama LET / parameter LAMBDA
  const namaLalu = () => peek()&&peek().t==="name"&&toks[p+1]&&toks[p+1].t===",";
  const cekNamaSel = () => { if(peek()&&peek().t==="ref"&&toks[p+1]&&toks[p+1].t===",") throw new XErr("#NAME?",tr(NAMA_SEL, {x: peek().txt})); };
  function bacaLet(){
    next();  // "("
    const lama=lingkup; lingkup=new Map(lingkup);
    try {
      let pasangan=0;
      for(cekNamaSel(); namaLalu(); cekNamaSel()){
        const nama=next().v; next();
        if(peek()&&(peek().t===","||peek().t===")")) throw new XErr("#ERR",tr("The name %(x)s in LET has no value.", {x: nama}));
        lingkup.set(nama, expr()); pasangan++;
        if(!(peek()&&peek().t===",")) throw new XErr("#ERR",tr("LET needs a final calculation after the last name and value."));
        next();
      }
      if(!pasangan) throw new XErr("#ERR",tr("LET needs at least one name,value pair, then a calculation, e.g. LET(x, 5, x*2)."));
      const v=expr(); expect(")"); return v;
    } finally { lingkup=lama; }
  }
  function argumenPanggil(){
    next();  // "("
    const args=[];
    if(peek()&&peek().t===")"){ next(); return args; }
    for(;;){
      if(peek()&&(peek().t===","||peek().t===")")) throw new XErr("#ERR",tr("One of the values passed to the LAMBDA is empty."));
      args.push(expr());
      if(peek()&&peek().t===","){ next(); continue; }
      expect(")"); return args;
    }
  }
  function bacaLambda(){
    next();  // "("
    const param=[];
    for(cekNamaSel(); namaLalu(); cekNamaSel()){ param.push(next().v); next(); }
    const mulai=p; let akhir=-1;
    for(let k=p,d=0;k < toks.length;k++){
      const u=toks[k];
      if(u.t==="(") d++;
      else if(u.t===")"){ if(d===0){ akhir=k; break; } d--; }
      else if(u.t===","&&d===0) throw new XErr("#ERR",tr("LAMBDA parameters must be names, e.g. LAMBDA(qty, price, qty*price)."));
    }
    if(akhir<0) throw new XErr("#ERR",tr("A closing bracket ) is missing."));
    if(akhir===mulai) throw new XErr("#ERR",tr("LAMBDA needs a calculation as its last argument, e.g. LAMBDA(x, x*2)."));
    p=akhir+1;
    const tangkap=new Map(lingkup);  // closure: nama yang ada saat LAMBDA dibuat
    // r/c/d: bila LAMBDA ikut dihitung tanpa dipanggil, nilainya #CALC! seperti Excel
    const L={lambda:true, n:param.length, r:1, c:1, d:[["#CALC!"]]};
    L.panggil=args=>{
      if(args.length!==param.length) throw new XErr("#VALUE!",tr("This LAMBDA expects %(n)s value(s), but it was given %(m)s.", {n: param.length, m: args.length}));
      const simpanP=p, simpanL=lingkup;
      lingkup=new Map(tangkap); param.forEach((nama,i)=>lingkup.set(nama,args[i]));
      p=mulai;
      try {
        const v=expr();
        if(p!==akhir) throw new XErr("#ERR",tr("There is something left over at the end of the formula. Check the brackets and argument separators."));
        return v;
      } finally { p=simpanP; lingkup=simpanL; }
    };
    if(peek()&&peek().t==="(") return L.panggil(argumenPanggil());
    return L;
  }
  const v=expr();
  if(p < toks.length) throw new XErr("#ERR", toks[p].t===")"?tr("There is an extra closing bracket )."):tr("There is something left over at the end of the formula. Check the brackets and argument separators."));
  if(v.lambda) throw pesanSendiri(new XErr("#CALC!",tr("A LAMBDA on its own returns #CALC!. Call it by adding the values in brackets, e.g. =LAMBDA(x, x*2)(C2:C11).")));
  return v;
}

const EXPLAIN = {
  "#CALC!": trN("FILTER found no matching data, and the third argument (if_empty) is empty. Add some text, e.g. ,\"No data\"."),
  "#SPILL!": trN("The spill range is blocked by cells that already contain data. Move the formula to a cell with empty space to the right and below."),
};
const EXPLAIN_TAMBAHAN = {
  "#N/A": trN("For XLOOKUP, fill in the fourth argument (if_not_found), e.g. ,\"Not found\"."),
};
const explain = e => (e.pesanSendiri ? e.message : EXPLAIN[e.code] ? tr(EXPLAIN[e.code]) : EXPLAIN_TAMBAHAN[e.code] && !e.tanpaTambahan ? e.message+" "+tr(EXPLAIN_TAMBAHAN[e.code]) : e.message) + (e.code==="#CALC!"||e.code==="#SPILL!" ? "" : "");


/** Ukuran lembar mini (lembar-mini.js); hasil rumus mulai di baris 2 kolom setelah data + 1 kolom jeda.
 *  Dipakai juga oleh tests/cek_kartu.cjs untuk memastikan hasil setiap kartu muat. */
function ukuranLembar(data){
  return {baris: Math.max(data.length + 3, 14), kolomHasil: Math.max(data[0].length, 5)};
}

/* ---------- Excel Table & rujukan berstruktur ---------- */
/** Posisi "]" penutup untuk "[" di s[i], memperhitungkan kurung bertingkat. */
function akhirKurung(s,i){
  let d=0;
  for(let j=i;j < s.length;j++){ if(s[j]==="[") d++; else if(s[j]==="]"){ d--; if(d===0) return j; } }
  throw new XErr("#ERR",tr("A square bracket ] isn't closed in the table reference."));
}
/** Daftarkan Table: baris judul `hdr`, isi sampai baris r2, kolom c1..c2 (indeks 0). */
function pasangTabel(grid, nama, hdr, c1, r2, c2){
  const kolom=[]; for(let c=c1;c<=c2;c++) kolom.push(txt(grid[hdr][c]));
  grid.tabel=grid.tabel||{};
  grid.tabel[nama.toLowerCase()]={nama, hdr, r1:hdr+1, r2, c1, c2, kolom};
}
/** Grid pelajaran: data di A1, baris tambahan tepat di bawahnya, dan Table (bila ada) yang mencakup semuanya. */
function gridPelajaran(data, nrows, ncols, tabel, tambah, format){
  const semua=data.concat(tambah||[]);
  const g=gridDari(semua, nrows, ncols);
  g.fmtKolom={};
  for(const [k,f] of Object.entries(format||{})) g.fmtKolom[colIndex(k)]=f;
  if(tabel) pasangTabel(g, tabel, 0, 0, semua.length-1, data[0].length-1);
  return g;
}
/** Ubah rujukan berstruktur menjadi rentang {r1,c1,r2,c2}. */
function rujukTabel(grid, t){
  const daftar=grid.tabel||{};
  let T;
  if(t.nama){ T=daftar[t.nama.toLowerCase()]; if(!T) throw new XErr("#NAME?",tr("There is no table named \"%(x)s\".", {x: t.nama})); }
  else { T=Object.values(daftar)[0]; if(!T) throw new XErr("#NAME?",tr("A [@…] reference only works inside a Table.")); }
  const isi=t.isi.trim();
  let butir=[];
  if(isi.startsWith("[")){
    let j=0;
    while(j < isi.length){
      if(isi[j]==="["){ const k=akhirKurung(isi,j); butir.push(isi.slice(j+1,k).trim()); j=k+1; }
      else if(isi[j]===":"){ butir.push(":"); j++; }
      else j++;  // pemisah , atau ; dan spasi
    }
  } else if(isi) butir=[isi];
  let ini=false, baris=null, kolom=[];
  for(let x of butir){
    if(x.startsWith("@")){ ini=true; x=x.slice(1).trim(); if(x.startsWith("[")) x=x.slice(1,-1).trim(); if(!x) continue; }
    const kh=x.toLowerCase();
    if(kh==="#headers") baris=baris==="data"?"all":"hdr";
    else if(kh==="#data") baris=baris==="hdr"?"all":"data";
    else if(kh==="#all") baris="all";
    else if(kh==="#this row") ini=true;
    else if(kh==="#totals") throw new XErr("#REF!",tr("Table %(x)s has no totals row.", {x: T.nama}));
    else if(x===":") kolom.push(":");
    else {
      const c=T.kolom.findIndex(k=>k.toLowerCase()===kh);
      if(c<0) throw new XErr("#REF!",tr("There is no column \"%(x)s\" in Table %(tabel)s. Its columns are: %(kolom)s.", {x, tabel: T.nama, kolom: T.kolom.join(", ")}));
      kolom.push(T.c1+c);
    }
  }
  let c1=T.c1, c2=T.c2;
  const ck=kolom.filter(k=>k!==":");
  if(ck.length){ c1=Math.min(...ck); c2=Math.max(...ck); if(ck.length===2&&!kolom.includes(":")) throw new XErr("#ERR",tr("For several columns, write [[Column1]:[Column2]].")); }
  let r1=T.r1, r2=T.r2;
  if(ini){
    const b=grid.barisRumus;
    if(b===undefined||b < T.r1||b>T.r2) throw new XErr("#VALUE!",tr("[@Column] means \"this row\": the formula must be on the same row as one of the Table's rows."));
    r1=r2=b;
  } else if(baris==="hdr"){ r1=r2=T.hdr; }
  else if(baris==="all"){ r1=T.hdr; }
  return {t:"ref",r1,c1,r2,c2};
}

/* ---------- utilitas pembanding & pemeriksa ---------- */
function samaNilai(a,b){
  const kosong = v => v===null||v===undefined||v==="";
  if(kosong(a)&&kosong(b)) return true;  // sel kosong = teks kosong (mis. sel kiri atas PIVOTBY), sama seperti penilai
  if(typeof a==="number"&&typeof b==="number") return Math.abs(a-b)<1e-9;
  if(typeof a==="string"&&typeof b==="string") return a.trim().toLowerCase()===b.trim().toLowerCase();
  return a===b;
}
function samaBaris(x,y){ return x.length===y.length && x.every((v,i)=>samaNilai(v,y[i])); }
/** Bandingkan dua hasil {r,c,d}. urutanBebas: baris boleh beda urutan. */
function samaHasil(a,b,urutanBebas){
  if(!a||!b||a.r!==b.r||a.c!==b.c) return false;
  if(!urutanBebas) return a.d.every((row,i)=>samaBaris(row,b.d[i]));
  const sisa=b.d.slice();
  return a.d.every(row=>{ const k=sisa.findIndex(x=>samaBaris(row,x)); if(k<0) return false; sisa.splice(k,1); return true; });
}
function fungsiDipakai(rumus){
  const tanpaTeks=String(rumus).replace(/_xl(fn|ws|pm|eta)\./g,"").replace(/"[^"]*"/g,'""');
  return new Set((tanpaTeks.match(/[A-Za-z][A-Za-z0-9.]*(?=\s*\()/g)||[]).map(x=>x.toUpperCase()));
}
/** Hitung tanpa melempar: {res} atau {err}. */
function hitung(src, grid){
  try { return {res: evaluate(src, grid)}; }
  catch(e){ return {err: e instanceof XErr ? e : new XErr("#ERR",tr("The formula can't be read yet."))}; }
}
function gridDari(data, nrows, ncols){
  const g=Array.from({length:nrows},(_,r)=>Array.from({length:ncols},(_,c)=> (data[r]&&data[r][c]!==undefined)?data[r][c]:null));
  g.spill={};  // "F2" -> {r1,c1,r2,c2}: area spill per sel rumus, untuk operator #
  return g;
}
/** Hitung rumus di sel `sel` (mis. "F2"), tulis hasilnya ke grid, dan daftarkan spill-nya.
 *  Mengembalikan {res} atau {err}; grid tidak berubah bila error. */
function pasangSpill(grid, rumus, sel){
  const p=parseRef(sel), h=hitung(rumus, grid);
  if(h.err) return h;
  const {r,c,d}=h.res;
  for(let a=0;a < r;a++) for(let b=0;b < c;b++){
    const rr=p.r1+a, cc=p.c1+b;
    if(!grid[rr]||cc>=grid[rr].length) return {err:new XErr("#SPILL!",tr("The result goes past the edge of the sheet."))};
    if((a||b)&&grid[rr][cc]!==null) return {err:new XErr("#SPILL!",tr("Cell %(sel)s already contains data.", {sel: addr(rr,cc)}))};
  }
  for(let a=0;a < r;a++) for(let b=0;b < c;b++) grid[p.r1+a][p.c1+b]=d[a][b];
  grid.spill[addr(p.r1,p.c1)]={r1:p.r1,c1:p.c1,r2:p.r1+r-1,c2:p.c1+c-1,fmt:h.res.fmt};
  return h;
}
/** Fungsi/operator wajib yang belum dipakai rumus. "#" = operator spill (F2#, di file Excel: ANCHORARRAY). */
function wajibKurang(rumus, wajib){
  const dipakai=fungsiDipakai(rumus), tanpaTeks=String(rumus).replace(/"[^"]*"/g,'""');
  return (wajib||[]).filter(f=>
    f==="#" ? !(/[A-Za-z]+\d+#/.test(tanpaTeks)||dipakai.has("ANCHORARRAY")) :
    f==="[]" ? !/(^|[^A-Za-z0-9_.])([A-Za-z_][A-Za-z0-9_.]*)?\[/.test(tanpaTeks) :
    !dipakai.has(String(f).toUpperCase()));
}
function parseRef(ref){
  const m=/^\$?([A-Za-z]+)\$?(\d+)(?::\$?([A-Za-z]+)\$?(\d+))?$/.exec(String(ref).trim());
  if(!m) throw new Error("Rentang tidak valid: "+ref);
  const c1=colIndex(m[1]), r1=+m[2]-1, c2=m[3]?colIndex(m[3]):c1, r2=m[4]?+m[4]-1:r1;
  return {r1:Math.min(r1,r2), c1:Math.min(c1,c2), r2:Math.max(r1,r2), c2:Math.max(c1,c2)};
}

/* ---------- Format tampilan tanggal/jam (ADR 0015) ---------- */
/** Format sel: area spill yang memuatnya, lalu format kolom data (baris judul tidak). */
function formatSel(grid, r, c){
  for(const a of Object.values(grid.spill||{})) if(a.fmt && r>=a.r1 && r<=a.r2 && c>=a.c1 && c<=a.c2) return a.fmt;
  return r>0 && grid.fmtKolom ? grid.fmtKolom[c] : undefined;
}
/** Format rentang: sama untuk semua sel berisi angka, selain itu tidak ada. */
function formatRentang(grid, t){
  let f;
  for(let r=t.r1;r<=t.r2;r++) for(let c=t.c1;c<=t.c2;c++){
    if(typeof (grid[r]&&grid[r][c])!=="number") continue;
    const g=formatSel(grid,r,c); if(!g) return undefined;
    if(f===undefined) f=g; else if(f!==g) return undefined;
  }
  return f;
}
/** + dan -: tanggal ± angka = tanggal, tanggal - tanggal = angka (hari), jam ± jam = jam, tanggal + jam = tanggal_jam. */
function formatOperasi(op, fa, fb){
  if(fa && fb){
    if(op==="-" && fa===fb) return fa==="jam" ? "jam" : undefined;
    if(op==="+" && fa!==fb) return "tanggal_jam";
    return fa;
  }
  return fa || (op==="+" ? fb : undefined);
}
/** Fungsi yang meneruskan nilai argumennya meneruskan juga formatnya (indeks argumen; "*" = semua). */
const TERUS_FORMAT = {SORT:[0],SORTBY:[0],FILTER:[0],UNIQUE:[0],TAKE:[0],DROP:[0],CHOOSECOLS:[0],CHOOSEROWS:[0],INDEX:[0],TRANSPOSE:[0],
  XLOOKUP:[2,3],VLOOKUP:[1],SEQUENCE:[2],MOD:[0],MROUND:[0],FLOOR:[0],CEILING:[0],ROUND:[0],ROUNDUP:[0],ROUNDDOWN:[0],TRUNC:[0],IF:[1,2],IFERROR:[0,1],IFNA:[0,1],MIN:"*",MAX:"*",VSTACK:"*",HSTACK:"*",SWITCH:"*",IFS:"*"};
function teruskanFormat(nama, args, hasil){
  if(!hasil || hasil.lambda || hasil.fmt) return hasil;
  const daftar=TERUS_FORMAT[nama]; if(!daftar) return hasil;
  const f=(daftar==="*" ? args : daftar.map(i=>args[i])).find(a=>a&&a.fmt);
  if(f) return {...hasil, fmt:f.fmt};
  return hasil;
}

const api = {tr, I18N, XErr, evaluate, hitung, samaHasil, fungsiDipakai, explain, fmt, colName, colIndex, addr, gridDari, parseRef, ukuranLembar, pasangSpill, wajibKurang, pasangTabel, gridPelajaran, formatSel, tanggalKeSeri, seriKeTanggal, seriDariTeks};
root.MesinRumus = api;
if(typeof module!=="undefined" && module.exports) module.exports = api;
})(typeof window!=="undefined" ? window : globalThis);
