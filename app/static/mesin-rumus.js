/* Mesin rumus mini untuk lembar latihan (ADR 0005).
 * Murni tanpa DOM: dipakai di browser (window.MesinRumus) dan di tes Node (module.exports).
 * Awalnya dari prototype/pelajaran-filter.html; versi ini yang dikembangkan. */
(function(root){
"use strict";
const colName = i => { let s=""; i++; while(i>0){ const m=(i-1)%26; s=String.fromCharCode(65+m)+s; i=Math.floor((i-1)/26);} return s; };
const colIndex = s => { let n=0; for(const ch of s.toUpperCase()) n=n*26+(ch.charCodeAt(0)-64); return n-1; };
const addr = (r,c) => colName(c)+(r+1);
const fmt = v => v===null||v===undefined ? "" : typeof v==="number" ? v.toLocaleString("id-ID") : typeof v==="boolean" ? (v?"TRUE":"FALSE") : String(v);

/* ================== Formula engine (mini) ================== */
class XErr extends Error { constructor(code,msg){ super(msg||code); this.code=code; } }
const S = v => ({r:1,c:1,d:[[v]]});

function tokenize(src){
  let s = src.trim();
  if(s.startsWith("{=")) throw new XErr("#ERR","Kurung kurawal { } bukan bagian yang diketik: dulu Excel menambahkannya saat Ctrl+Shift+Enter. Di Excel 365, ketik rumusnya tanpa { } lalu tekan Enter.");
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
    if((m=/^\$?([A-Za-z]{1,3})\$?(\d+)(?::\$?([A-Za-z]{1,3})\$?(\d+))?(?![A-Za-z0-9_(.\[])/.exec(rest))){
      const c1=colIndex(m[1]), r1=+m[2]-1, c2=m[3]?colIndex(m[3]):c1, r2=m[4]?+m[4]-1:r1;
      if(!m[3] && s[i+m[0].length]==="#"){ toks.push({t:"spill",r:r1,c:c1,txt:m[0]+"#"}); i+=m[0].length+1; continue; }
      toks.push({t:"ref",c1:Math.min(c1,c2),r1:Math.min(r1,r2),c2:Math.max(c1,c2),r2:Math.max(r1,r2),txt:m[0]}); i+=m[0].length; continue;
    }
    if((m=/^\d+(\.\d+)?%?/.exec(rest))){ toks.push({t:"num",v:m[0].endsWith("%")?parseFloat(m[0])/100:parseFloat(m[0])}); i+=m[0].length; continue; }
    if(ch==="["){ const j=akhirKurung(s,i); toks.push({t:"tabel",nama:null,isi:s.slice(i+1,j)}); i=j+1; continue; }
    if((m=/^[A-Za-z_][A-Za-z0-9_.]*/.exec(rest))){
      if(s[i+m[0].length]==="["){ const j=akhirKurung(s,i+m[0].length); toks.push({t:"tabel",nama:m[0],isi:s.slice(i+m[0].length+1,j)}); i=j+1; continue; }
      toks.push({t:"name",v:m[0].toUpperCase(),asli:m[0]}); i+=m[0].length; continue;
    }
    if((m=/^(<>|<=|>=|[=<>+\-*\/&@])/.exec(rest))){ toks.push({t:"op",v:m[0]}); i+=m[0].length; continue; }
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
/** Angka dari argumen fungsi agregat: di rentang hanya angka yang dihitung, nilai tunggal diubah ke angka. */
function angkaDari(args){
  const out=[];
  for(const a of args){ if(a===null) continue;
    for(const row of a.d) for(const v of row){
      if(typeof v==="string"&&KODE_GALAT.has(v)) throw new XErr(v,`Ada ${v} di dalam data yang dihitung.`);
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
  if(args.some(a=>a===null)) throw new XErr("#ERR",`Ada argumen ${nama} yang kosong.`);
  const awal=pakaiRentangNilai?1:0, pasangan=args.slice(awal);
  if(!pasangan.length||pasangan.length%2) throw new XErr("#ERR",`${nama} butuh ${pakaiRentangNilai?"rentang nilai, lalu ":""}pasangan rentang_kriteria;kriteria.`);
  const rentang=[], krit=[];
  for(let i=0;i<pasangan.length;i+=2){ rentang.push(pasangan[i].d.flat()); krit.push(pasangan[i+1]); }
  const acuan=pakaiRentangNilai?args[0]:pasangan[0], n=acuan.r*acuan.c;
  if([acuan,...pasangan.filter((_,i)=>i%2===0)].some(a=>a.r!==acuan.r||a.c!==acuan.c))
    throw new XErr("#VALUE!",`Semua rentang ${nama} harus sama ukurannya, mis. sama-sama baris 2 sampai 13.`);
  const nilai=pakaiRentangNilai?args[0].d.flat():null;
  return perSel(nama,krit,ks=>{
    const cocok=ks.map(kriteria), ambil=[];
    for(let i=0;i<n;i++) if(cocok.every((f,j)=>f(rentang[j][i]))){ if(!nilai) ambil.push(1); else if(typeof nilai[i]==="number") ambil.push(nilai[i]); }
    return ringkas(ambil);
  });
}
const KODE_GALAT = new Set(["#N/A","#VALUE!","#REF!","#DIV/0!","#NAME?","#NUM!","#CALC!","#SPILL!","#NULL!"]);
function truthyIf(x,nama){
  if(typeof x==="boolean") return x; if(typeof x==="number") return x!==0; if(x===null) return false;
  throw new XErr("#VALUE!",`Syarat ${nama} harus menghasilkan TRUE/FALSE, bukan teks "${x}". Apakah kamu lupa tanda perbandingan, mis. C2:C11>=90?`);
}
/* Fungsi per sel (IF/IFS/SWITCH): semua argumen disamakan ukurannya seperti operator,
 * lalu fn dipanggil untuk tiap posisi. fn mengembalikan undefined bila tidak ada yang cocok:
 * untuk satu nilai menjadi error #N/A, untuk array sel itu berisi #N/A. */
function perSel(nama,args,fn,pesanNA){
  let r=1,c=1; for(const a of args){ r=dimPick(r,a.r,"baris"); c=dimPick(c,a.c,"kolom"); }
  const d=[];
  for(let i=0;i<r;i++){ const row=[]; for(let j=0;j<c;j++){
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
    const a=args[0], keys=[];
    for(let k=1;k<args.length;k+=2){
      const by=args[k], ord=args[k+1]?num(scalar(args[k+1],"sort_order")):1;
      if(by.r!==a.r) throw new XErr("#VALUE!",`by_array ke-${(k+1)/2} harus setinggi array (${a.r} baris).`);
      if(ord!==1&&ord!==-1) throw new XErr("#VALUE!","sort_order harus 1 (naik) atau -1 (turun).");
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
    if(n===0||m===0) throw new XErr("#CALC!","TAKE dengan 0 baris atau kolom menghasilkan array kosong.");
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
    if(!d.length||!d[0].length) throw new XErr("#CALC!","DROP membuang semua baris atau kolom.");
    return {r:d.length,c:d[0].length,d};
  },
  CHOOSECOLS(args){
    if(args.length<2) throw new XErr("#ERR","CHOOSECOLS butuh minimal 2 argumen.");
    const a=args[0], cols=args.slice(1).map(x=>num(scalar(x,"col_num")));
    for(const k of cols) if(k===0||Math.abs(k)>a.c) throw new XErr("#VALUE!",`Nomor kolom ${k} di luar jumlah kolom (${a.c}).`);
    const d=a.d.map(r=>cols.map(k=> r[k>0?k-1:a.c+k]));
    return {r:a.r,c:cols.length,d};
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
    if(!d.length) throw new XErr("#CALC!","Tidak ada nilai yang muncul tepat sekali.");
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
    if(jumlah.r!==rng.r||jumlah.c!==rng.c) throw new XErr("#VALUE!","Di latihan ini, sum_range SUMIF harus sama ukurannya dengan range.");
    const nilai=rng.d.flat(), angka=jumlah.d.flat();
    return mapA(krit,k=>{ const cocok=kriteria(k); let s=0; nilai.forEach((x,i)=>{ if(cocok(x)&&typeof angka[i]==="number") s+=angka[i]; }); return s; });
  },
  SUMIFS(args){ return agregatIfs("SUMIFS",args,true,v=>v.reduce((a,b)=>a+b,0)); },
  AVERAGEIFS(args){ return agregatIfs("AVERAGEIFS",args,true,v=>v.length?v.reduce((a,b)=>a+b,0)/v.length:"#DIV/0!"); },
  COUNTIFS(args){ return agregatIfs("COUNTIFS",args,false,v=>v.length); },
  TRANSPOSE(args){ nargs("TRANSPOSE",args,1,1); return transpose(args[0]); },
  HSTACK(args){
    if(!args.length) throw new XErr("#ERR","HSTACK butuh minimal 1 argumen.");
    const r=Math.max(...args.map(a=>a.r)), d=[];
    for(let i=0;i<r;i++){ const row=[]; for(const a of args) for(let j=0;j<a.c;j++) row.push(i<a.r?a.d[i][j]:"#N/A"); d.push(row); }
    return {r,c:d[0].length,d};
  },
  VSTACK(args){
    if(!args.length) throw new XErr("#ERR","VSTACK butuh minimal 1 argumen.");
    const c=Math.max(...args.map(a=>a.c)), d=[];
    for(const a of args) for(const row of a.d){ const x=row.slice(); while(x.length<c) x.push("#N/A"); d.push(x); }
    return {r:d.length,c,d};
  },
  XLOOKUP(args){
    nargs("XLOOKUP",args,3,6);
    const [nilai, cari, ambil] = args;
    const gagal = args[3] || null;
    const mode = args[4] ? num(scalar(args[4],"match_mode")) : 0, arah = args[5] ? num(scalar(args[5],"search_mode")) : 1;
    if(![0,-1,1,2].includes(mode)) throw new XErr("#VALUE!","match_mode harus 0 (persis), -1 (persis atau lebih kecil), 1 (persis atau lebih besar), atau 2 (wildcard).");
    if(![1,-1,2,-2].includes(arah)) throw new XErr("#VALUE!","search_mode harus 1, -1, 2, atau -2.");
    let tegak;
    if(cari.c===1) tegak=true; else if(cari.r===1) tegak=false;
    else throw new XErr("#VALUE!","lookup_array harus satu kolom atau satu baris.");
    const n = tegak ? cari.r : cari.c, daftar = tegak ? cari.d.map(r=>r[0]) : cari.d[0];
    if((tegak ? ambil.r : ambil.c)!==n) throw new XErr("#VALUE!",`return_array harus ${tegak?"setinggi":"selebar"} lookup_array (${n} ${tegak?"baris":"kolom"}), mis. sama-sama baris 2 sampai 11.`);
    // wildcard Excel: * = teks apa saja, ? = satu karakter, ~* / ~? / ~~ = tanda itu sendiri
    const pola = v => {
      const s = txt(v).toLowerCase(); let re = "";
      for(let i=0;i<s.length;i++){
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
      if(i===undefined){ if(gagal) return gagal; throw new XErr("#N/A",`"${fmt(nilai.d[0][0])}" tidak ditemukan di lookup_array.`); }
      return baris(i);
    }
    // nilai yang dicari berupa array: satu hasil per nilai, ikut tumpah
    if((tegak ? ambil.c : ambil.r)!==1) throw new XErr("#VALUE!","Kalau yang dicari banyak nilai sekaligus, return_array harus satu kolom (atau satu baris).");
    return mapA(nilai, v=>{ const i=posisi(v); if(i===undefined) return gagal ? gagal.d[0][0] : "#N/A"; return tegak ? ambil.d[i][0] : ambil.d[0][i]; });
  },
  IF(args){
    nargs("IF",args,2,3);
    const [syarat, ya] = args, tidak = args[2] || S(false);
    return perSel("IF",[syarat,ya,tidak],([s,y,t])=>truthyIf(s,"IF")?y:t);
  },
  IFS(args){
    if(args.length<2||args.length%2) throw new XErr("#ERR",`IFS butuh pasangan syarat;hasil (jumlah argumen genap), kamu memberi ${args.length}.`);
    if(args.some(a=>a===null)) throw new XErr("#ERR","Ada argumen IFS yang kosong. Setiap syarat harus punya hasil.");
    return perSel("IFS",args,v=>{
      for(let i=0;i<v.length;i+=2) if(truthyIf(v[i],"IFS")) return v[i+1];
      return undefined;
    },"Tidak ada syarat IFS yang terpenuhi. Tambahkan pasangan terakhir TRUE;\"…\" sebagai \"selain itu\".");
  },
  SWITCH(args){
    if(args.length<3) throw new XErr("#ERR",`SWITCH butuh minimal 3 argumen (ekspresi; nilai; hasil), kamu memberi ${args.length}.`);
    if(args.some(a=>a===null)) throw new XErr("#ERR","Ada argumen SWITCH yang kosong.");
    const adaBawaan = (args.length-1)%2===1;
    return perSel("SWITCH",args,([x,...v])=>{
      const n = adaBawaan ? v.length-1 : v.length;
      for(let i=0;i<n;i+=2) if(compare(x,v[i])===0 && rank(x===null?"":x)===rank(v[i]===null?"":v[i])) return v[i+1];
      return adaBawaan ? v[v.length-1] : undefined;
    },"Nilai ekspresi tidak cocok dengan pilihan mana pun. Tambahkan argumen terakhir sebagai hasil bawaan (default).");
  },
  VLOOKUP(args){
    nargs("VLOOKUP",args,3,4);
    const [nilai, tabel] = args;
    const kol = Math.trunc(num(scalar(args[2],"col_index_num")));
    const perkiraan = args[3] ? truthyIf(scalar(args[3],"range_lookup"),"VLOOKUP") : true;  // bawaan Excel: TRUE
    if(kol<1) throw new XErr("#VALUE!","Nomor kolom VLOOKUP minimal 1.");
    if(kol>tabel.c) throw new XErr("#REF!",`Nomor kolom ${kol} melebihi lebar tabel (${tabel.c} kolom). VLOOKUP menghitung kolom dari kolom pertama tabel.`);
    const pertama = tabel.d.map(r=>r[0]);
    function posisi(v){
      if(!perkiraan) { const i=pertama.findIndex(x=>x!==null && rank(x)===rank(v) && compare(x,v)===0); return i<0?undefined:i; }
      // range_lookup TRUE: pencarian biner yang menganggap kolom pertama sudah urut naik
      let lo=0, hi=pertama.length-1;
      // (cocok persis di titik tengah: berhenti di situ, lalu maju selama nilainya masih sama; dicocokkan dengan Excel 365)
      while(lo<=hi){
        const m=Math.floor((lo+hi)/2), x=pertama[m], sejenis=x!==null && rank(x)===rank(v);
        if(sejenis && compare(x,v)===0){ let i=m; while(i+1<pertama.length && pertama[i+1]!==null && compare(pertama[i+1],v)===0) i++; return i; }
        if(sejenis && compare(x,v)<0) lo=m+1; else hi=m-1;
      }
      return hi<0?undefined:hi;
    }
    if(nilai.r===1 && nilai.c===1){
      const i=posisi(nilai.d[0][0]);
      if(i===undefined) throw new XErr("#N/A",`"${fmt(nilai.d[0][0])}" tidak ditemukan di kolom pertama tabel VLOOKUP.`);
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
  SUMPRODUCT(args){
    if(!args.length||args.some(a=>a===null)) throw new XErr("#ERR","SUMPRODUCT butuh minimal 1 rentang.");
    const r=args[0].r, c=args[0].c;
    if(args.some(a=>a.r!==r||a.c!==c)) throw new XErr("#VALUE!","Semua rentang SUMPRODUCT harus berukuran sama.");
    let s=0; for(let i=0;i<r;i++) for(let j=0;j<c;j++){ let p=1; for(const a of args){ const v=a.d[i][j]; p*= typeof v==="number"?v: typeof v==="boolean"?0: 0; } s+=p; }
    return S(s);
  },
  MAX(args){ const v=angkaDari(args); return S(v.length?Math.max(...v):0); },
  MIN(args){ const v=angkaDari(args); return S(v.length?Math.min(...v):0); },
  AVERAGE(args){ const v=angkaDari(args); if(!v.length) throw new XErr("#DIV/0!","AVERAGE tidak menemukan angka untuk dirata-rata."); return S(v.reduce((a,b)=>a+b,0)/v.length); },
  TEXTJOIN(args){
    if(args.length<3) throw new XErr("#ERR",`TEXTJOIN butuh minimal 3 argumen (pemisah; abaikan_kosong; teks), kamu memberi ${args.length}.`);
    if(args[1]===null) throw new XErr("#ERR","Argumen kedua TEXTJOIN (abaikan_kosong) tidak boleh kosong: isi TRUE atau FALSE.");
    const pemisah = args[0].d.flat().map(txt), abaikan = truthyIf(scalar(args[1],"abaikan_kosong"),"TEXTJOIN");
    const nilai = args.slice(2).flatMap(a=>a===null?[null]:a.d.flat()).filter(v=>!(abaikan&&(v===null||v==="")));
    let s=""; nilai.forEach((v,i)=>{ if(i) s+=pemisah[(i-1)%pemisah.length]; s+=txt(v); });
    return S(s);
  },
  CONCAT(args){
    if(!args.length) throw new XErr("#ERR","CONCAT butuh minimal 1 argumen.");
    return S(args.flatMap(a=>a===null?[]:a.d.flat()).map(txt).join(""));
  },
  TRIM(args){ nargs("TRIM",args,1,1); return mapA(args[0],v=>txt(v).replace(/ +/g," ").trim()); },
  UPPER(args){ nargs("UPPER",args,1,1); return mapA(args[0],v=>txt(v).toUpperCase()); },
  LOWER(args){ nargs("LOWER",args,1,1); return mapA(args[0],v=>txt(v).toLowerCase()); },
  PROPER(args){ nargs("PROPER",args,1,1); return mapA(args[0],v=>txt(v).toLowerCase().replace(/(^|[^a-z])([a-z])/g,(m,a,b)=>a+b.toUpperCase())); },
  LEN(args){ nargs("LEN",args,1,1); return mapA(args[0],v=>txt(v).length); },
  LEFT(args){ nargs("LEFT",args,1,2); return perSel("LEFT",[args[0],args[1]||S(1)],([t,n])=>{ n=num(n); if(n<0) throw new XErr("#VALUE!","Jumlah karakter LEFT tidak boleh negatif."); return txt(t).slice(0,Math.trunc(n)); }); },
  RIGHT(args){ nargs("RIGHT",args,1,2); return perSel("RIGHT",[args[0],args[1]||S(1)],([t,n])=>{ n=Math.trunc(num(n)); if(n<0) throw new XErr("#VALUE!","Jumlah karakter RIGHT tidak boleh negatif."); return n?txt(t).slice(-n):""; }); },
  SEQUENCE(args){
    nargs("SEQUENCE",args,1,4);
    const r=num(scalar(args[0],"rows")), c=args[1]?num(scalar(args[1],"columns")):1;
    const mulai=args[2]?num(scalar(args[2],"start")):1, lompat=args[3]?num(scalar(args[3],"step")):1;
    if(r<0||c<0) throw new XErr("#VALUE!","Jumlah baris dan kolom SEQUENCE tidak boleh negatif.");
    if(Math.trunc(r)===0||Math.trunc(c)===0) throw new XErr("#CALC!","SEQUENCE dengan 0 baris atau kolom menghasilkan array kosong.");
    const R=Math.trunc(r), C=Math.trunc(c);
    if(R*C>10000) throw new XErr("#ERR","Di latihan ini SEQUENCE dibatasi 10.000 sel.");
    const d=[]; for(let i=0;i<R;i++){ const row=[]; for(let j=0;j<C;j++) row.push(mulai+(i*C+j)*lompat); d.push(row); }
    return {r:R,c:C,d};
  },
  SUM(args){ let s=0; for(const a of args) for(const row of a.d) for(const v of row) if(typeof v==="number") s+=v; else if(a.r===1&&a.c===1&&v!==null) s+=num(v); return S(s); },
  COUNTA(args){ let n=0; for(const a of args) for(const row of a.d) for(const v of row) if(v!==null&&v!=="") n++; return S(n); },
  COUNT(args){ let n=0; for(const a of args) for(const row of a.d) for(const v of row) if(typeof v==="number") n++; return S(n); },
  ROWS(args){ nargs("ROWS",args,1,1); return S(args[0].r); },
  COLUMNS(args){ nargs("COLUMNS",args,1,1); return S(args[0].c); },
};

function evaluate(src, grid){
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
  // @ = irisan implisit: dari rentang satu kolom, ambil sel di baris yang sama dengan sel rumus (grid.barisRumus)
  function irisan(){
    next();
    const t=peek();
    if(t&&t.t==="ref"){
      next(); const b=grid.barisRumus;
      if(t.r1===t.r2&&t.c1===t.c2) return S(grid[t.r1]&&grid[t.r1][t.c1]!==undefined?grid[t.r1][t.c1]:null);
      if(t.c1!==t.c2||b===undefined||b<t.r1||b>t.r2) throw new XErr("#VALUE!",`@${t.txt} tidak beririsan dengan baris sel rumus. Operator @ mengambil satu sel dari baris yang sama.`);
      return S(grid[b]&&grid[b][t.c1]!==undefined?grid[b][t.c1]:null);
    }
    const v=unary(); return S(v.d[0][0]);
  }
  function unary(){ if(isOp("@")) return irisan(); if(isOp("-")){ next(); return mapA(unary(),x=>-num(x)); } if(isOp("+")){ next(); return unary(); } return primary(); }
  function primary(){
    let t=next();
    if(!t) throw new XErr("#ERR","Rumus belum lengkap.");
    if(t.t==="num"||t.t==="str") return S(t.v);
    if(t.t==="spill"){
      const sp=grid.spill&&grid.spill[addr(t.r,t.c)];
      if(!sp) throw new XErr("#REF!",`${addr(t.r,t.c)} bukan sel rumus yang hasilnya tumpah, jadi ${t.txt} tidak merujuk apa-apa.`);
      t={t:"ref",r1:sp.r1,c1:sp.c1,r2:sp.r2,c2:sp.c2};
    }
    if(t.t==="tabel") t=rujukTabel(grid,t);
    if(t.t==="ref"){ const d=[]; for(let r=t.r1;r<=t.r2;r++){ const row=[]; for(let c=t.c1;c<=t.c2;c++) row.push(grid[r]&&grid[r][c]!==undefined?grid[r][c]:null); d.push(row);} return {r:t.r2-t.r1+1,c:t.c2-t.c1+1,d}; }
    if(t.t==="("){ const v=expr(); expect(")"); return v; }
    if(t.t==="name"){
      if(peek()&&peek().t==="("){
        next(); const args=[];
        const kosong=()=>peek()&&(peek().t===","||peek().t===")");
        // IFERROR: error di argumen pertama ditangkap (kecuali salah tulis rumus), lalu lanjut membaca setelah argumen itu
        const argumen = i => {
          if(t.v!=="IFERROR"||i!==0) return expr();
          let akhir=toks.length;
          for(let k=p,d=0;k<toks.length;k++){ const u=toks[k]; if(u.t==="(") d++; else if(u.t===")"){ if(d===0){ akhir=k; break; } d--; } else if(u.t===","&&d===0){ akhir=k; break; } }
          try { return expr(); }
          catch(e){ if(!(e instanceof XErr)||e.code==="#ERR") throw e; p=akhir; return {r:1,c:1,d:[[e.code]],galat:e}; }
        };
        if(!(peek()&&peek().t===")")){ args.push(kosong()?null:argumen(0)); while(peek()&&peek().t===","){ next(); args.push(kosong()?null:argumen(args.length)); } }
        expect(")");
        if(!FN[t.v]) throw new XErr("#NAME?",`Fungsi "${t.v}" tidak dikenal${["XMATCH","LET","LAMBDA","CHOOSEROWS","GROUPBY","TEXTSPLIT"].includes(t.v)?" di prototipe ini (di Excel 365 fungsi ini ada)":". Cek ejaannya"}.`);
        if(args[0]===null) throw new XErr("#ERR",`Argumen pertama ${t.v} tidak boleh kosong.`);
        try { return FN[t.v](args); }
        catch(e){ if(e instanceof XErr) throw e; throw new XErr("#ERR",`Ada argumen ${t.v} yang kosong atau tidak lengkap.`); }
      }
      if(t.v==="TRUE") return S(true); if(t.v==="FALSE") return S(false);
      if(grid.tabel&&grid.tabel[t.v.toLowerCase()]){ const T=grid.tabel[t.v.toLowerCase()]; const d=[]; for(let r=T.r1;r<=T.r2;r++){ d.push(grid[r].slice(T.c1,T.c2+1)); } return {r:d.length,c:d[0].length,d}; }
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
const EXPLAIN_TAMBAHAN = {
  "#N/A": "Untuk XLOOKUP, isi argumen keempat (if_not_found), mis. ;\"Tidak ditemukan\".",
};
const explain = e => (EXPLAIN[e.code] ? EXPLAIN[e.code] : EXPLAIN_TAMBAHAN[e.code] && !e.tanpaTambahan ? e.message+" "+EXPLAIN_TAMBAHAN[e.code] : e.message) + (e.code==="#CALC!"||e.code==="#SPILL!" ? "" : "");


/** Ukuran lembar mini (lembar-mini.js); hasil rumus mulai di baris 2 kolom setelah data + 1 kolom jeda.
 *  Dipakai juga oleh tests/cek_kartu.cjs untuk memastikan hasil setiap kartu muat. */
function ukuranLembar(data){
  return {baris: Math.max(data.length + 3, 14), kolomHasil: Math.max(data[0].length, 5)};
}

/* ---------- Excel Table & rujukan berstruktur ---------- */
/** Posisi "]" penutup untuk "[" di s[i], memperhitungkan kurung bertingkat. */
function akhirKurung(s,i){
  let d=0;
  for(let j=i;j<s.length;j++){ if(s[j]==="[") d++; else if(s[j]==="]"){ d--; if(d===0) return j; } }
  throw new XErr("#ERR","Kurung siku ] belum ditutup pada rujukan tabel.");
}
/** Daftarkan Table: baris judul `hdr`, isi sampai baris r2, kolom c1..c2 (indeks 0). */
function pasangTabel(grid, nama, hdr, c1, r2, c2){
  const kolom=[]; for(let c=c1;c<=c2;c++) kolom.push(txt(grid[hdr][c]));
  grid.tabel=grid.tabel||{};
  grid.tabel[nama.toLowerCase()]={nama, hdr, r1:hdr+1, r2, c1, c2, kolom};
}
/** Grid pelajaran: data di A1, baris tambahan tepat di bawahnya, dan Table (bila ada) yang mencakup semuanya. */
function gridPelajaran(data, nrows, ncols, tabel, tambah){
  const semua=data.concat(tambah||[]);
  const g=gridDari(semua, nrows, ncols);
  if(tabel) pasangTabel(g, tabel, 0, 0, semua.length-1, data[0].length-1);
  return g;
}
/** Ubah rujukan berstruktur menjadi rentang {r1,c1,r2,c2}. */
function rujukTabel(grid, t){
  const daftar=grid.tabel||{};
  let T;
  if(t.nama){ T=daftar[t.nama.toLowerCase()]; if(!T) throw new XErr("#NAME?",`Table "${t.nama}" tidak ada.`); }
  else { T=Object.values(daftar)[0]; if(!T) throw new XErr("#NAME?","Rujukan [@…] hanya berlaku di dalam Table."); }
  const isi=t.isi.trim();
  let butir=[];
  if(isi.startsWith("[")){
    let j=0;
    while(j<isi.length){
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
    else if(kh==="#totals") throw new XErr("#REF!",`Table ${T.nama} tidak punya baris total.`);
    else if(x===":") kolom.push(":");
    else {
      const c=T.kolom.findIndex(k=>k.toLowerCase()===kh);
      if(c<0) throw new XErr("#REF!",`Kolom "${x}" tidak ada di Table ${T.nama}. Kolomnya: ${T.kolom.join(", ")}.`);
      kolom.push(T.c1+c);
    }
  }
  let c1=T.c1, c2=T.c2;
  const ck=kolom.filter(k=>k!==":");
  if(ck.length){ c1=Math.min(...ck); c2=Math.max(...ck); if(ck.length===2&&!kolom.includes(":")) throw new XErr("#ERR","Untuk beberapa kolom, tulis [[Kolom1]:[Kolom2]]."); }
  let r1=T.r1, r2=T.r2;
  if(ini){
    const b=grid.barisRumus;
    if(b===undefined||b<T.r1||b>T.r2) throw new XErr("#VALUE!","[@Kolom] berarti \"baris ini\": rumusnya harus berada di baris yang sama dengan salah satu baris Table.");
    r1=r2=b;
  } else if(baris==="hdr"){ r1=r2=T.hdr; }
  else if(baris==="all"){ r1=T.hdr; }
  return {t:"ref",r1,c1,r2,c2};
}

/* ---------- utilitas pembanding & pemeriksa ---------- */
function samaNilai(a,b){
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
  const tanpaTeks=String(rumus).replace(/_xl(fn|ws|pm)\./g,"").replace(/"[^"]*"/g,'""');
  return new Set((tanpaTeks.match(/[A-Za-z][A-Za-z0-9.]*(?=\s*\()/g)||[]).map(x=>x.toUpperCase()));
}
/** Hitung tanpa melempar: {res} atau {err}. */
function hitung(src, grid){
  try { return {res: evaluate(src, grid)}; }
  catch(e){ return {err: e instanceof XErr ? e : new XErr("#ERR","Rumus belum bisa dibaca.")}; }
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
  for(let a=0;a<r;a++) for(let b=0;b<c;b++){
    const rr=p.r1+a, cc=p.c1+b;
    if(!grid[rr]||cc>=grid[rr].length) return {err:new XErr("#SPILL!","Hasilnya melewati batas lembar.")};
    if((a||b)&&grid[rr][cc]!==null) return {err:new XErr("#SPILL!",`Sel ${addr(rr,cc)} sudah berisi data.`)};
  }
  for(let a=0;a<r;a++) for(let b=0;b<c;b++) grid[p.r1+a][p.c1+b]=d[a][b];
  grid.spill[addr(p.r1,p.c1)]={r1:p.r1,c1:p.c1,r2:p.r1+r-1,c2:p.c1+c-1};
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

const api = {XErr, evaluate, hitung, samaHasil, fungsiDipakai, explain, fmt, colName, colIndex, addr, gridDari, parseRef, ukuranLembar, pasangSpill, wajibKurang, pasangTabel, gridPelajaran};
root.MesinRumus = api;
if(typeof module!=="undefined" && module.exports) module.exports = api;
})(typeof window!=="undefined" ? window : globalThis);
