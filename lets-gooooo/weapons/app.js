// app.js — detail panel, 拆解圖, same-class comparison, interception model and flight-profile animation.
// Ported from the weapon demo; every fact now comes from data/weapons/*.json through js/adapt.js.
import { FLG } from '../js/flags.js';
import { DRAW } from '../js/engine/drawings.js';
export function createApp({SRC,E,CC,CAT,DER,SUP,GRP,DIR,ALIAS,USE,SIM,PROF,GUIDE,GTERM},{NAMES,EQG,ART,SHAPE,MODEL,SPIN,CUT,specBox,onOpen,onShow,MK,onAdd}){
const F={
 I:{hull:'51–71',len:505,disp:8300,vls:90,fwd:29,heli:0,harp:1,radar:'spy1d',ciws:2,cal:54,crew:303},
 II:{hull:'72–78',len:505,disp:8400,vls:90,fwd:29,heli:0,harp:1,radar:'spy1d',ciws:2,cal:54,crew:0},
 IIA:{hull:'79–124 · 127',len:509.5,disp:9500,vls:96,fwd:32,heli:2,harp:0,radar:'spy1d',ciws:'2→1',cal:'54→62',crew:329},
 III:{hull:'125–126 · 128+',len:509.5,disp:9700,vls:96,fwd:32,heli:2,harp:0,radar:'spy6',ciws:1,cal:62,crew:359}
};
const CHG={I:[['首艦 1991',1]],II:[['+100 噸',1]],IIA:[['+機庫',1],['VLS 96',1],['−魚叉',1],['Mk45 Mod 4',0],['CIWS 1',0]],III:[['SPY-6',1],['電力冷卻升級',0]]};
const IC={jet:'M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z',
 radar:'M6 6l6-3 6 3v12l-6 3-6-3z M9 9h6v6H9z',
 vls:'M4 6h16v12H4z M4 12h16 M8 6v12 M12 6v12 M16 6v12',
 gun:'M3 16h9l2-4h-6 M14 12l7-3 M5 16v3h7v-3',
 ciws:'M7 18h10 M9 18v-4 M15 18v-4 M8 14a4 4 0 018 0 M12 10V4',
 missile:'M12 2l3 5v11l-3 3-3-3V7z M9 15l-3 3 M15 15l3 3',
 engine:'M12 12m-8 0a8 8 0 1016 0a8 8 0 10-16 0 M12 4v16 M4 12h16 M6.5 6.5l11 11 M17.5 6.5l-11 11',
 sonar:'M4 12a8 8 0 0116 0 M7 12a5 5 0 0110 0 M10 12a2 2 0 014 0 M12 12v8',
 ew:'M13 2L6 13h5l-1 9 7-11h-5z',
 heli:'M2 6h20 M12 6v4 M5 14a7 4 0 0014 0a7 4 0 00-14 0 M19 14h3',
 torp:'M3 12h14l4-3v6l-4-3 M6 9v6',
 tank:'M3 14h18l1.5 2.5L20 20H4l-2.5-3.5z M7 14l1.5-5H15l1.5 5 M15.5 10.5H23 M6 17h.01 M10 17h.01 M14 17h.01 M18 17h.01',
 turn:'M20 12a8 4 0 1 1-4-3.5 M16 5v3.7h-3.7',
 ship:'M2 15h16l4-3-2 6H4z M8 15l1-4h5l1 4 M11 11V6'
};
const HS2E={spy1d:'spy1d',spy6:'spy6',mk41:'mk41',mk45:'mk45',ciws:'ciws',harp:'harpoon',lm2500:'lm2500',sonar:'sqs53',towed:'towed',slq32:'slq32',heli:'mh60r',mk32:'mk32'};
const TAG={spy1d:'SPY-1D',spy6:'SPY-6',mk41:f=>'VLS '+F[f].vls,mk45:'Mk 45',ciws:'CIWS',harp:'魚叉',lm2500:'LM2500 ×4',sonar:'SQS-53C',towed:'拖曳聲納',slq32:'SLQ-32',heli:'MH-60R ×2',mk32:'Mk 32'};
const RAIL=[['感測器',['spy1d','spy6','sqs53','towed','slq32']],['武器系統',['mk41','mk45','ciws','mk141','mk32']],['彈藥',['sm2','sm6','sm3','essm','tomahawk','harpoon','asroc','mk46']],['動力與航空',['lm2500','mh60r']]];
const $=i=>document.getElementById(i);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const sk=k=>k==='Q'?'q':({'官方':'gov','CRS':'gov','NavWeaps':'nw'})[(SRC[k]||[])[0]]||'wiki';
const tag=k=>{const s=SRC[k]||SRC.Q;return '<span class="si s-'+sk(k)+'" tabindex="0" role="note" aria-label="出處 '+esc(s[1])+'">'+(k==='Q'?'?':'')+'<span class="tip"><b>'+esc(s[0])+'</b> '+esc(s[1])+(s[2]?'<br><a href="'+s[2]+'">開啟來源 ↗</a>':'')+'</span></span>'};
const ico=(k,s)=>'<svg width="'+s+'" height="'+s+'" viewBox="0 0 24 24" aria-hidden="true"><path d="'+IC[k]+'"/></svg>';
// small picture of an entry: its side/top view when art/shapes has one, otherwise the line icon
const sil=(id,w,h)=>{const s=SHAPE(id);return s?'<img class="sil" src="'+s.src+'" alt="" style="width:'+w+'px;max-height:'+h+'px" loading="lazy">':ico(E[id].ic||'ship',Math.min(24,h))};
const icOf=id=>isShip(E[id])?'ship':E[id].ic;
// simplified national flags drawn as SVG (emoji flags don't render on Windows)

const flag=(c,h)=>{h=h||14;const d=FLG[c];return d?'<svg class="flag" width="'+(h*1.5)+'" height="'+h+'" viewBox="0 0 30 20" role="img" aria-label="'+esc(CC[c]||c)+'"><title>'+esc(CC[c]||c)+'</title>'+d+'</svg>':'<span class="cc">'+esc(c)+'</span>'};
// a flag on its own always leads to that country's equipment; one that no weapon lists stays a plain picture
const flagBtn=(c,h,name)=>c&&ORG&&ORG.has(c)?'<button class="'+(name?'ccf':'hfl')+'" data-org="'+c+'" title="看'+esc(CC[c]||c)+'的裝備">'+flag(c,h)+(name?'<span>'+esc(CC[c]||c)+'</span>':'')+'</button>':c?name?'<span class="ccf">'+flag(c,h)+'<span>'+esc(CC[c]||c)+'</span></span>':flag(c,h):'';
const flags=(cs,h,max)=>{cs=cs||[];max=max||4;return '<span class="flags">'+cs.slice(0,max).map(c=>flagBtn(c,h)).join('')+(cs.length>max?'<small>+'+(cs.length-max)+'</small>':'')+'</span>'};
const isShip=e=>e.t==='plat'&&['ship','carrier','sub'].includes(e.cat);
const pic=sil;
const fmt=n=>n>=1000?n.toLocaleString('en-US'):String(n);
let fl='IIA',cur='mk41',hist=[],pins=[],vsel=null,coh='all';
const era=id=>E[id].yr&&E[id].yr<=1991?'冷戰':'現代';

// Burke cutaway: a pixel side view per flight (art/cutaway, 1000×300 units) with hotspots on top.
// Positions are printed by tools/art/scenes.py cut.
const HS={spy1d:[694,72],spy6:[694,72],mk41:[806,116],mk45:[880,104],ciws:[750,96],harp:[429,84],lm2500:[437,264],sonar:[840,266],towed:[44,268],slq32:[556,76],heli:[122,108],mk32:[526,116]};
const AN={spy1d:[[704,140]],spy6:[[704,138]],mk41:[[780,166],[298,130],[246,172]],mk45:[[856,152]],ciws:[[734,162],[296,120],[325,132]],harp:[[429,137]],lm2500:[[385,217],[489,217]],sonar:[[905,258]],towed:[[36,226]],slq32:[[558,125]],heli:[[122,158]],mk32:[[535,166]]};
function parts(f){
 const src=CUT(f),z=availF(f).flatMap(k=>{const [w,h]=ZN[k]||[36,28];return anOf(k,f).map(([x,y])=>'<rect class="zone" data-c="'+k+'" x="'+(x-w/2)+'" y="'+(y-h/2)+'" width="'+w+'" height="'+h+'" rx="3"/>')});
 return '<rect x="-20" y="216" width="1040" height="84" fill="#8fb4c2" opacity=".28"/>'+(src?'<image href="'+src+'" width="999" height="300"/>':'')+'<path class="thin" style="stroke-dasharray:3 4" d="M30,234 q-22,16 -42,22"/>'+z.join('');
}
const ZN={mk41:[66,20],mk45:[64,34],spy1d:[30,40],spy6:[30,40],lm2500:[52,30],sonar:[118,34],heli:[120,44],harp:[36,30],ciws:[24,40],slq32:[24,24],mk32:[34,20],towed:[30,20]};
const anOf=(k,f)=>{const a=AN[k];return k==='ciws'?F[f].ciws===1?[a[1]]:F[f].heli?[a[0],a[1]]:[a[0],a[2]]:k==='mk41'?[a[0],F[f].heli?a[1]:a[2]]:k==='lm2500'?a:[a[0]]};
function availF(f){const s=F[f];return Object.keys(HS).filter(k=>!(k==='spy1d'&&s.radar!=='spy1d'||k==='spy6'&&s.radar!=='spy6'||k==='harp'&&!s.harp||k==='heli'&&!s.heli))}
// which hotspot to light for an entity
function hsOf(id){const e=E[id];if(e.hs)return e.hs;if(id==='mk141')return 'harp';const b=(e.by||[])[0];return b&&E[b[0]]?hsOf(b[0]):null}
function onBurkeFlights(id){const h=hsOf(id);if(!h)return [];return Object.keys(F).filter(f=>availF(f).includes(h))}
function hsSvg(f,sel){
 return availF(f).map(k=>{let [x,y]=HS[k],[ax,ay]=anOf(k,f)[0];if(k==='ciws'&&F[f].ciws===1){x=ax;y=84}
  const t=typeof TAG[k]==='function'?TAG[k](f):TAG[k],below=y>200;
  return '<g class="hs'+(k===sel?' on':'')+'" data-h="'+k+'" tabindex="0" role="button" aria-label="'+esc(E[HS2E[k]].zh)+'"><path class="ld" d="M'+x+','+y+' L'+ax+','+ay+'"/><circle cx="'+ax+'" cy="'+ay+'" r="2.5" class="ad"/><circle class="pulse" cx="'+x+'" cy="'+y+'" r="14"/><circle class="bg" cx="'+x+'" cy="'+y+'" r="14"/><g class="ic" transform="translate('+(x-9)+','+(y-9)+') scale(.75)"><path d="'+IC[E[HS2E[k]].ic]+'"/></g><text class="tag" x="'+x+'" y="'+(below?y+29:y-20)+'" text-anchor="middle">'+esc(t)+'</text></g>'}).join('');
}
function drawShip(){
 const sel=hsOf(cur);
 $('ship').innerHTML=parts(fl)+hsSvg(fl,sel);
 if(sel)$('ship').querySelectorAll('.zone[data-c="'+sel+'"]').forEach(e=>e.classList.add('on'));
 $('cap').textContent='FLIGHT '+fl+' · DDG-'+F[fl].hull;
 $('flights').innerHTML=Object.keys(F).map(k=>'<button data-f="'+k+'" aria-pressed="'+(k===fl)+'">'+k+'</button>').join('');
}
function rail(){
 const av=availF(fl).map(h=>HS2E[h]);
 $('rail').innerHTML=RAIL.map(([g,ids])=>'<div class="grp"><span>'+g+'</span><div>'+ids.map(id=>{
  const on=E[id].t==='mun'?(E[id].on||[]).some(o=>o[0]==='burke')&&onBurkeFlights(id).includes(fl):av.includes(id)||id==='mk141'&&F[fl].harp;
  return '<button class="chipb'+(id===cur?' cur':'')+(on?'':' off')+'" data-e="'+id+'">'+ico(E[id].ic,18)+esc(shortName(id))+'</button>'}).join('')+'</div></div>').join('');
}
const shortName=id=>({spy1d:'SPY-1',spy6:'SPY-6',sqs53:'SQS-53',towed:'拖曳聲納',slq32:'SLQ-32',mk41:'Mk 41',mk45:'Mk 45',ciws:'Phalanx',mk141:'Mk 141',mk32:'Mk 32',sm2:'SM-2',sm6:'SM-6',sm3:'SM-3',essm:'ESSM',tomahawk:'戰斧',harpoon:'魚叉',asroc:'ASROC',mk46:'Mk 46',lm2500:'LM2500',mh60r:'MH-60R'})[id]||E[id].zh;
function gauge(v,max,label,txt){const a=Math.min(v/max,1),L=Math.PI*40;
 return '<div class="g glass"><svg viewBox="0 0 100 58"><path d="M10,52 A40,40 0 0 1 90,52" fill="none" stroke="#e3d3bd" stroke-width="8" stroke-linecap="round"/>'+(a>0?'<path d="M10,52 A40,40 0 0 1 90,52" fill="none" stroke="#b8562a" stroke-width="8" stroke-linecap="round" stroke-dasharray="'+(a*L).toFixed(1)+' 999"/>':'')+'</svg><div class="v">'+txt+'</div><div class="l">'+label+'</div></div>'}
function gauges(){const s=F[fl];$('gauges').innerHTML=gauge(s.vls,122,'VLS 管',s.vls)+gauge(s.disp,10000,'排水量 t',fmt(Math.round(s.disp*1.01605)))+gauge(30,35,'航速 節','30')+gauge(s.len,520,'艦長 m',(s.len*.3048).toFixed(0))+gauge(s.crew||0,400,'乘員',s.crew||'—')}
// statcast-style percentile
function cohort(lb,u,id){
 let ks=pool(id).filter(k=>(E[k].st||[]).some(s=>s[0]===lb&&s[2]===u));
 if(coh==='era'&&E[id].yr)ks=ks.filter(k=>E[k].yr&&era(k)===era(id));
 return ks;
}
const valOf=(k,lb,u)=>{const s=(E[k].st||[]).find(s=>s[0]===lb&&s[2]===u);return s?s[1]:null};
function prOf(k,ks,lb,u){const x=valOf(k,lb,u),vs=ks.map(j=>valOf(j,lb,u)),n=vs.length;
 if(n<2)return 50;const lo=vs.filter(v=>v<x).length,eq=vs.filter(v=>v===x).length-1;return Math.max(1,Math.round((lo+eq/2)/(n-1)*100))}
function prCol(p,d){if(!d)return '#a8957f';const b=[63,101,133],g=[200,186,168],r=[184,86,42];const m=(c1,c2,t)=>c1.map((v,i)=>Math.round(v+(c2[i]-v)*t));const c=p<50?m(b,g,p/50):m(g,r,(p-50)/50);return 'rgb('+c.join(',')+')'}
function statRow(s,id){
 const [lb,v,u,sr]=s,ks=cohort(lb,u,id),d=DIR[lb]||0;
 const at=' data-rank="'+esc(lb+'|'+u)+'"',name='<button class="lb" aria-label="'+esc(lb)+'：看完整排名">'+esc(lb)+'</button>';
 if(ks.length<3)return '<div class="stat"'+at+'>'+name+(ks.length<2?'<i></i>':'<div class="trk na"><span>同類只有 '+ks.length+' 筆</span></div>')+'<span class="vv">'+fmt(v)+'<small>'+esc(u)+'</small>'+tag(sr)+'</span></div>';
 const p=prOf(id,ks,lb,u),c=prCol(p,d);
 const dots=ks.filter(k=>k!==id).map(k=>{const q=prOf(k,ks,lb,u);return '<i class="pe" style="left:'+q+'%" title="'+esc(E[k].zh+'　'+fmt(valOf(k,lb,u))+' '+u+'　PR '+q)+'"></i>'}).join('');
 return '<div class="stat"'+at+'>'+name+'<div class="trk pr"><i class="fill" data-w="'+p+'" style="background:'+c+'"></i>'+dots+'<b class="pc" data-w="'+p+'" style="background:'+c+'">'+p+'</b></div><span class="vv">'+fmt(v)+'<small>'+esc(u)+'</small>'+tag(sr)+'</span></div>';
}
// who counts as 同類: narrowest tier first (第 3 代戰鬥機 → 戰鬥機 → 固定翼飛機). Widening is always the reader's choice.
let lv=0;
function levels(id){
 const e=E[id],g=GRP[e.cat],own=e.cls,all=Object.keys(E).filter(k=>GRP[E[k].cat]===g&&(k===id||!(E[k].cls&&E[E[k].cls])&&k!==own&&(E[k].st||[]).length));
 const out=e.tiers.map(([key,l])=>({l,ks:all.filter(k=>E[k].tiers.some(t=>t[0]===key))}));
 out.push({l:NAMES[g]||CAT[e.cat],ks:all});
 return out.filter((x,i)=>i===0||x.ks.length>out[i-1].ks.length&&out.slice(0,i).every(y=>y.ks.length<x.ks.length));
}
const levelAt=id=>{const L=levels(id);return L[Math.min(lv,L.length-1)]};
const pool=id=>levelAt(id).ks;
const lvBar=id=>levels(id).map((x,i,L)=>'<button data-lv="'+i+'" aria-pressed="'+(i===Math.min(lv,L.length-1))+'">'+esc(x.l)+'<small>'+x.ks.length+'</small></button>').join('');
const typeOf=id=>E[id].tiers[0][1];
/** Said out loud whenever the comparison is thin or mixes different jobs. */
function lvNote(id){
 const L=levels(id),i=Math.min(lv,L.length-1),x=L[i];
 if(x.ks.length<2)return '資料庫目前只有這一項「'+esc(x.l)+'」，沒有可以公平比較的對象。'+(L.length>1?'要跟別種比，請自己放寬範圍。':'');
 if(i)return '已放寬到「'+esc(x.l)+'」：裡面用途或世代不同，排名只供參考。';
 return '';
}
function cohBar(id){const n=lvNote(id);
 return '<div class="coh lvs">'+lvBar(id)+(E[id].yr?'<button data-coh="'+(coh==='era'?'all':'era')+'" aria-pressed="'+(coh==='era')+'">只看同年代 '+era(id)+'</button>':'')+'</div>'+(n?'<div class="vs lvn">'+n+'</div>':'')}
function varTL(vars){
 const ys=vars.map(v=>v[1]),a=Math.min(1960,...ys),b=Math.max(2030,...ys),X=y=>12+(y-a)/(b-a)*476;
 const decs=[];for(let y=Math.ceil(a/10)*10;y<=b;y+=10)decs.push(y);
 let lastX=-99,lvl=0;
 const nodes=vars.map((v,i)=>{const x=X(v[1]);lvl=x-lastX<60?(lvl+1)%3:0;lastX=x;const ty=18+lvl*14;
  return '<g class="nd" data-v="'+i+'" tabindex="0" role="button" aria-label="'+esc(v[0]+' '+v[1])+'"><circle cx="'+x+'" cy="62" r="'+(vsel===i?7:5)+'" fill="'+(vsel===i?'#b8562a':'#fffaf3')+'" stroke="#b8562a" stroke-width="2"/><path d="M'+x+',55 V'+(ty+4)+'" stroke="#d8c6ae"/><text x="'+x+'" y="'+ty+'" text-anchor="middle" font-size="12" font-weight="600" fill="'+(vsel===i?'#b8562a':'#2a1d14')+'">'+esc(v[0])+'</text></g>'}).join('');
 return '<svg viewBox="0 0 500 92"><path d="M12,62 H488" stroke="#dcc8b0" stroke-width="3" stroke-linecap="round"/>'+decs.map(y=>'<text x="'+X(y)+'" y="86" text-anchor="middle" font-size="11" fill="#86695a">'+y+'</text>').join('')+nodes+'</svg>';
}
function tilesFor(list){
 return '<div class="tiles">'+list.map(([k,note,sr])=>{const e=E[k];if(!e)return '';
  return '<button class="tile" data-e="'+k+'"><span class="row">'+sil(k,46,22)+'<b>'+esc(e.zh)+'</b></span>'+'<small'+(sr==='Q'?' class="q"':'')+'>'+esc(note||e.en)+'</small></button>'}).join('')+'</div>';
}
// 搭載：spec slots of this category, grouped. Items the database has are links; the rest show name and icon only.
function equipSec(e){
 const L=(e.eq||[]).filter(s=>s.items.length),none=(e.eq||[]).filter(s=>!s.items.length&&s.none),unk=(e.eq||[]).filter(s=>!s.items.length&&s.unk);
 if(!L.length&&!none.length&&!unk.length)return '';
 const tile=(s,[k,zh,note,sr])=>{const e=k&&E[k],in_='<em>'+esc(s.label)+'</em><span class="row">'+(e?sil(k,46,22):ico(s.icon,20))+'<b>'+esc(zh)+'</b></span>',sm=note||(e?e.en:'');
  return e?'<button class="tile" data-e="'+k+'">'+in_+(sm?'<small>'+esc(sm)+'</small>':'')+'</button>':'<div class="tile plain">'+in_+(sm?'<small>'+esc(sm)+'</small>':'')+'</div>'};
 const N=12,box=t=>t.length>N+2?'<div class="tiles">'+t.slice(0,N).join('')+'</div><details class="more"><summary>其餘 '+(t.length-N)+' 項</summary><div class="tiles">'+t.slice(N).join('')+'</div></details>':'<div class="tiles">'+t.join('')+'</div>';
 const line=(t,l)=>l.length?'<p class="eqn"><b>'+t+'</b> '+l.join('、')+'</p>':'';
 return '<div class="sec equip"><h4>'+(e.t==='plat'?'搭載元件與彈藥':'組成與搭載平台')+' '+L.reduce((n,s)=>n+s.items.length,0)+'</h4>'+Object.entries(EQG).map(([g,l])=>{const S=L.filter(s=>s.group===g);return S.length?'<h5>'+esc(l)+'</h5>'+box(S.flatMap(s=>s.items.map(x=>tile(s,x)))):''}).join('')
  +line('沒有配備',none.map(s=>'<span>'+esc(s.label)+(s.none!=='沒有'?'（'+esc(s.none)+'）':'')+tag(s.src)+'</span>'))+line('查不到',unk.map(s=>'<span title="'+esc('已查：'+s.unk.join('、'))+'">'+esc(s.label)+'</span>'))+'</div>';
}
// Burke page: ships related to the class, as differences from it.
function related(){
 const M=[['滿載排水量','t'],['艦長','m'],['航速','節'],['VLS','管']],bv=lb=>{const s=E.burke.st.find(x=>x[0]===lb);return s&&s[1]};
 return '<div class="sec"><h4>外國衍生與對照艦級</h4><div class="dcards">'+Object.keys(DER).map(k=>{const e=E[k];
  return '<button class="dcard" data-e="'+k+'"><span class="row">'+sil(k,72,24)+'</span><b>'+esc(e.zh)+'</b><small>'+esc(DER[k].rel)+'</small>'+M.map(([lb,u])=>{const s=e.st.find(x=>x[0]===lb);if(!s)return '';const d=(s[1]-bv(lb))/bv(lb)*100;return '<div class="dl"><span>'+lb+'</span><i class="'+(d>0.5?'up':d<-0.5?'dn':'eq')+'">'+(Math.abs(d)<0.5?'＝':(d>0?'+':'')+d.toFixed(0)+'%')+'</i></div>'}).join('')+'</button>'}).join('')+'</div></div>';
}
// Other ships of that family: their own main equipment.
function gear(id){const sw=DER[id]&&DER[id].sw;return sw&&sw.length?'<div class="sec"><h4>主要裝備</h4><div class="swaps">'+sw.map(([role,,to,label,sr])=>'<div class="sw"><small>'+esc(role)+'</small>'+(to?'<button class="chipb" data-e="'+to+'">'+ico(E[to].ic,16)+esc(label)+'</button>':'<span class="chipb off2">'+esc(label)+'</span>')+tag(sr)+'</div>').join('')+'</div></div>':''}
/** `still`: the rest of the record arrived while its page was open; fill in without playing the entrance again. */
function render(still){
 const e=E[cur],P=$('panel');
 const crumbs=hist.slice(-3).map((k,i,a)=>(i?'<i>›</i>':'')+'<button data-e="'+k+'" data-crumb="'+(hist.length-a.length+i)+'">'+esc(shortName(k))+'</button>').join('');
 let h='<div class="nav"><button class="ib" id="back" aria-label="上一頁"'+(hist.length<2?' disabled':'')+'>←</button><div class="crumb">'+crumbs+'</div><button class="ib" id="foldAll" aria-label="全部收合或展開" title="全部收合／展開">≡</button><button class="ib'+(pins.includes(cur)?' on':'')+'" id="pin" aria-label="加入比較" title="加入比較">⇄</button></div>';
 h+='<div'+(still?'':' class="enter"')+'>';
 h+='<div class="hero"><div class="tileic'+(e.cat==='radar'?' sweep':'')+'">'+(ART(cur)||ART(e.cls||cur)||ico(e.ic||'ship',34))+'</div><div><h3>'+esc(e.zh)+'</h3><div class="en">'+esc(e.en)+'</div>'+(e.cc&&e.cc.length?'<div class="hflags">'+e.cc.slice(0,8).map(c=>flagBtn(c,15)).join('')+(e.cc.length>8?'<details class="hmore"><summary>+'+(e.cc.length-8)+'</summary>'+e.cc.slice(8).map(c=>flagBtn(c,15)).join('')+'</details>':'')+'</div>':'')+'<div class="meta"><span class="pill c">'+esc(typeOf(cur))+'</span>'+(e.yt?'<span class="pill">'+esc(String(e.yt))+'</span>':'')+(e.mk?'<span class="pill">'+mkHtml(e.mk)+'</span>':'')+(e.note?'<span class="pill">'+esc(e.note)+'</span>':'')+'</div></div></div>';
 if(e.kpi&&e.kpi.length)h+='<div class="kpis">'+e.kpi.map(([l,v,u,sr])=>'<div class="kpi"><small>'+esc(l)+tag(sr)+'</small><b'+(/^[\d.,–~≈<>×+\-\s]+$/.test(v)?'':' class="txt"')+'>'+esc(v)+(u?'<em>'+esc(u)+'</em>':'')+'</b></div>').join('')+'</div>';
 if(!e.lite&&e.sig.length)h+='<div class="sec sig"><h4>獨有設計</h4>'+e.sig.map(([n,t,sr])=>'<div class="sg1"><b>'+esc(n)+'</b>'+tag(sr)+'<p>'+esc(t)+'</p></div>').join('')+'</div>';
 h+=specBox(cur);
 if(e.st&&e.st.length){const L0=levels(cur)[0];h+='<button class="vsb" data-vs="'+cur+'"><span>同類完整比較</span><small>'+esc(L0.l)+' · '+(L0.ks.length>1?L0.ks.length+' 項 · 參數與外型':'目前只有這一項，可放寬範圍')+'</small><i>↗</i></button>'}
 h+=profSec(cur);
 if(e.st&&e.st.length)h+='<div class="sec"><h4>性能 PR</h4>'+cohBar(cur)+e.st.map(s=>statRow(s,cur)).join('')+'<div class="vs">點任一列看完整排名。'+(pool(cur).length>2?'圓圈是百分位，紅高藍低；灰色代表數值大小不分好壞。細線是其他同類。':'')+'</div>'+'</div>';
 h+=cur==='burke'?related():gear(cur);
 if(USE[cur]&&(USE[cur].use.length||USE[cur].war.length)){const U=USE[cur];h+='<div class="sec"><h4>用法與實戰</h4>'+(U.use.length?'<ul class="use">'+U.use.map(([t,sr])=>'<li>'+esc(t)+tag(sr)+'</li>').join('')+'</ul>':'')+(U.war.length?'<div class="war">'+U.war.map(([d,w,who,r,sr])=>'<div class="wv"><span class="wd">'+esc(d)+'</span><div><b>'+esc(w)+'</b>'+(who&&who!=='—'?'<small>'+esc(who)+'</small>':'')+'<p>'+esc(r)+tag(sr)+'</p></div></div>').join('')+'</div>'+(U.note?'<div class="vs">'+esc(U.note)+'</div>':''):'<div class="vs">'+esc(U.note||'查到的公開資料沒有實戰紀錄')+'</div>')+'</div>'}
 if(SIM[cur])h+='<button class="vsb sim" data-sim="'+cur+'"><span>攔截模擬</span><small>'+(isDef(cur)?'選一枚反艦飛彈來打':'選一種防空飛彈來攔')+' · 推算攔截率與要射幾枚</small><i>▶</i></button>';
 if(SUP[cur])h+='<div class="sec"><h4>廠商與供應鏈</h4><div class="sup"><div class="root">'+esc(e.zh)+'</div>'+SUP[cur].map(([r,c,sr])=>'<div class="nd2"><small>'+esc(r)+'</small><b>'+mkHtml(c)+'</b>'+tag(sr)+'</div>').join('')+'</div></div>';
 else if(e.mk)h+='<div class="sec"><h4>廠商</h4><div class="sup"><div class="nd2"><b>'+mkHtml(e.mk)+'</b></div></div></div>';
 if(e.vars&&e.vars.length){h+='<div class="sec"><h4>改型與年代</h4><div class="tlx">'+varTL(e.vars)+'</div><div class="vnote">'+(vsel!=null&&e.vars[vsel]?esc(e.vars[vsel][0]+' · '+e.vars[vsel][1]+(e.vars[vsel][2]?' · '+e.vars[vsel][2]:''))+tag(e.vars[vsel][3]):'點節點看說明')+'</div></div>'}
 if(!e.lite)h+=equipSec(e);
 if(e.cls&&E[e.cls])h+='<div class="sec"><h4>所屬艦級</h4>'+tilesFor([[e.cls,E[e.cls].en,'']])+'</div>';
 {const sis=Object.keys(E).filter(k=>E[k].cls===cur);if(sis.length)h+='<div class="sec"><h4>同級艦 '+sis.length+'</h4>'+tilesFor(sis.map(k=>[k,E[k].note||E[k].en,'']))+'</div>';}
 if(cur==='burke')h+='<div class="sec"><button class="go" data-scroll="1">回到拆解圖</button></div>';
 if(e.t==='plat'&&e.n)h+='<div class="sec"><h4>現役 '+e.n+tag(e.ns)+'</h4><div class="sq">'+Array.from({length:e.n},()=>'<i class="s"></i>').join('')+'</div></div>';
 if(e.cc&&e.cc.length)h+='<div class="sec"><h4>使用國 '+e.cc.length+'</h4><div class="ccs">'+e.cc.map(c=>flagBtn(c,16,true)).join('')+'</div></div>';
 const rows=[...(e.kpi||[]).map(k=>[k[0],k[1]+' '+k[2],k[3]]),...(e.st||[]).map(s=>[s[0],fmt(s[1])+' '+s[2],s[3]]),...(e.facts||[])];
 const used=[...new Set(rows.map(r=>r[2]).concat((e.sig||[]).map(v=>v[2]),(e.vars||[]).map(v=>v[3]),(e.eq||[]).flatMap(s=>s.items.map(x=>x[3]).concat(s.src||[]))))].filter(k=>SRC[k]&&SRC[k][2]);
 if(used.length)h+='<details><summary>出處 '+used.length+'</summary><ul style="padding-left:18px;font-size:13px;color:var(--mut)">'+used.map(k=>'<li><a href="'+SRC[k][2]+'" style="color:var(--mut)">'+esc(SRC[k][1])+'</a></li>').join('')+'</ul></details>';
 h+='</div>';
 P.innerHTML=h;fold(P);if(PROF[cur])profPlay(cur);
 const run=still?f=>f():f=>requestAnimationFrame(()=>requestAnimationFrame(f));
 run(()=>{P.querySelectorAll('.fill').forEach(f=>f.style.width=f.dataset.w+'%');P.querySelectorAll('.pc').forEach(f=>f.style.left=f.dataset.w+'%')});
}
let fromPanel=false;
const rid=k=>{k=(k||'').replace(/^vs-/,'');return E[k]?k:ALIAS[k]&&E[ALIAS[k]]?ALIAS[k]:null};
function open(id,push){
 id=rid(id);if(!id)return;
 if(id!==cur){vsel=null;pv=0;lv=0;cut=true}
 // The main view must be visible before the stage is drawn, and a pick from 目錄 starts a new trail.
 if(onShow()&&push!==false&&!fromPanel)hist=[];
 cur=id;if(push!==false&&hist[hist.length-1]!==id)hist.push(id);
 if(hist.length>40)hist=hist.slice(-40);
 try{history.replaceState(null,'','#'+id)}catch(_){}
 drawShip();rail();stage();render();onOpen(id);
 if(push!==false&&!fromPanel){const r=$('panel').getBoundingClientRect();if(r.top>innerHeight*.5||r.top<-40&&r.bottom<innerHeight*.3){const pic=[...document.querySelectorAll('#own .own,#burke .stage')].find(e=>e.offsetParent),q=pic&&pic.getBoundingClientRect();if(!(q&&q.top>-20&&q.bottom<innerHeight))(pic||$('panel')).scrollIntoView({behavior:'smooth',block:pic?'center':'start'})}}
}
// The Burke cutaway belongs to the Burke page only; every other entry shows itself.
const DRAWN={type42:'type42',type22:'type22','county-class':'county',type21:'type21','hms-yarmouth':'rothesay','hms-hermes':'hermes','hms-invincible':'invincible','super-etendard':'superetendard','sea-harrier':'seaharrier','sp-2h-neptune':'neptune','kc-130h':'kc130h','learjet-35':'bizjet',dagger:'delta',lynx:'heli',mh60r:'heli','exocet-am39':'am39','f-15':'f15','f-16c':'f16','f-ck-1':'fck1','a-6e':'intruder','f-14':'f14','t-72':'t72','m2-bradley':'ifv','ara-general-belgrano':'belgrano','saar3-class':'saar3','osa-class':'osa','alvand-class':'alvand'};
function picture(id,big){
 const e=E[id],a=ART(id)||(e.cls&&ART(e.cls));if(a)return [a,''];
 const sh=SHAPE(id);if(sh)return ['<img src="'+sh.src+'" alt="'+esc(e.zh)+'">',''];
 const pl=plan(id);if(pl)return ['<svg class="planp" viewBox="0 0 '+(pl.L*10)+' '+(pl.B*10)+'" role="img" aria-label="'+esc(e.zh)+'"><svg class="plan" width="'+pl.L*10+'" height="'+pl.B*10+'" '+pl.inner+'</svg>',(pl.own?'外型示意':'通用外型')+' · 俯視，長寬照機長與翼展'];
 const d=DRAW[DRAWN[id]||DRAWN[e.cls]];if(d)return ['<svg viewBox="0 0 400 '+(d.v==='俯視'?130:112)+'" role="img" aria-label="'+esc(e.zh)+'">'+d.svg()+'</svg>','外型示意 · '+d.v];
 if(e.t==='sys')return ['<svg class="big" viewBox="0 0 24 24" role="img" aria-label="'+esc(e.zh)+'"><path d="'+IC[e.ic]+'"/></svg>','圖示'];
 const m=dimOf(id),L=m.L||1,sc=360/L,D0=e.t==='mun'?Math.max((m.D==null?L*.07:m.D)*sc,3):0,tall=['vehicle','artillery','airdefense'].includes(e.cat),H=e.cat==='aircraft'||e.cat==='heli'||tall?130:e.t==='mun'?Math.max(90,D0*3.4):100;
 return ['<svg viewBox="0 0 400 '+H+'" role="img" aria-label="'+esc(e.zh)+'">'+shapeSvg(id,L,m.D,20,e.t==='mun'?H/2:e.cat==='aircraft'?82:e.cat==='heli'?60:tall?90:62,sc)+'</svg>',m.L&&(m.D||e.t!=='mun')?'通用外型 · 依長度比例':'通用外型'];
}
// Every weapon has a model that turns with the pointer (spin.js); the still picture stays underneath until it is ready.
let turned=false,cut=true;
function spinBox(id,still){return '<div class="spinbox" data-spin="'+id+'">'+still+(MODEL(id,fl)?'<span class="grab'+(turned?' off':'')+'">'+ico('turn',18)+'拖曳轉動</span>':'')+'</div>'}
function startSpin(){const b=[...document.querySelectorAll('.spinbox')].find(e=>!e.closest('[hidden]')),u=b&&MODEL(b.dataset.spin,fl);if(u)SPIN(b,u,E[b.dataset.spin].zh,()=>{turned=true;const g=b.querySelector('.grab');g&&g.classList.add('off')})}
function stage(){
 const e0=E[cur],L=levels(cur)[0],sib=L.ks.filter(k=>k!==cur).sort((a,b)=>Math.abs((E[a].yr||9999)-(e0.yr||1980))-Math.abs((E[b].yr||9999)-(e0.yr||1980))).slice(0,8);
 $('sibs').innerHTML=(sib.length?'<div class="box glass" style="margin-top:10px"><h2>同類：'+esc(L.l)+'</h2><div class="sib">'+sib.map(k=>'<button data-e="'+k+'"><span class="sp">'+picture(k)[0]+'</span><b>'+esc(E[k].zh)+'</b><small>'+(E[k].yt||'年份待補')+'</small></button>').join('')+'</div></div>':'');
 const b=cur==='burke';$('burke').hidden=!b;$('flights').hidden=!b;$('own').hidden=b;if(b){const m=MODEL(cur,fl),on=!!m&&!cut;$('ship').toggleAttribute('hidden',on);$('cap').hidden=on;$('bigv').hidden=!on;$('bigv').innerHTML=on?spinBox(cur,picture(cur,true)[0]):'';$('to3d').hidden=!m;$('to3d').textContent=on?'拆解圖':'3D 轉動';if(on)startSpin();return}
 const e=E[cur],[p,kind]=picture(cur,true),cls=e.cls&&E[e.cls],own=(e.st||[]).length?e:cls&&cls.st.length?cls:null;
 const gs=own?own.st.map(s=>{const v=L.ks.map(k=>k===cur&&own===cls?e.cls:k).map(k=>(E[k].st.find(x=>x[0]===s[0]&&x[2]===s[2])||[])[1]).filter(x=>x!=null);return [s,Math.max(...v),v.length]}).filter(x=>x[1]>0&&x[0][1]>0).sort((a,b)=>b[2]-a[2]).slice(0,5):[];
 const links=[['搭載',e.loads||[]],['搭載於',e.at||[]],['搭載平台',e.on||[]],['由誰發射',e.by||[]]].map(([t,l])=>[t,[...new Set(l.map(o=>o[0]))].filter(k=>E[k])]).filter(x=>x[1].length);
 $('own').innerHTML='<div class="own glass"><span class="cap">'+esc(e.zh)+'</span>'+spinBox(cur,p)+(kind?'<span class="kind">'+esc(kind)+'</span>':'')+'</div>'+
  (links.length?'<div class="rail glass">'+links.map(([t,ids])=>'<div class="grp"><span>'+t+'</span><div>'+ids.map(k=>'<button class="chipb" data-e="'+k+'">'+sil(k,34,18)+esc(shortName(k))+'</button>').join('')+'</div></div>').join('')+'</div>':'')+
  (gs.length?'<div class="gauges">'+gs.map(([s,mx,n])=>gauge(n>1?s[1]:0,mx,s[0]+(s[2]?' '+s[2]:''),fmt(s[1]))).join('')+'</div><p class="vs" style="margin:6px 4px 0">'+(own===cls?'所屬艦級「'+esc(cls.zh)+'」的數值。':'')+(gs[0][2]>1?'滿格是「'+esc(L.l)+'」裡的最大值':'資料庫目前只有這一項「'+esc(L.l)+'」，所以只列數值、不畫比例')+'</p>':'');
 startSpin();
}
function setFlight(f){fl=f;stage();drawShip();rail();gauges();timeline();render()}
function timeline(){
 const X=n=>((n-51)/(140-51)*940+30),bands=[['I',51,71],['II',72,78],['IIA',79,124],['III',125,140]];
 const marks=[[81,'Mod 4'],[85,'CIWS 1'],[91,'SPY-1D(V)'],[113,'TB-37U'],[119,'SPQ-9B']];
 $('tl').innerHTML=bands.map(([f,a,b])=>'<g class="band2" data-f="'+f+'"><rect x="'+X(a)+'" y="34" width="'+(X(b+1)-X(a)-3)+'" height="26" rx="6" fill="'+(f===fl?'#b8562a':'#e3d3bd')+'"/><text x="'+(X(a)+8)+'" y="52" font-weight="700" font-size="15" fill="'+(f===fl?'#fff8f0':'#2a1d14')+'">'+f+'</text></g>').join('')+
 marks.map(([n,l],i)=>'<path d="M'+X(n)+',62 v'+(i%2?30:14)+'" stroke="#86695a"/><circle cx="'+X(n)+'" cy="62" r="3" fill="#2a1d14"/><text x="'+(X(n)+4)+'" y="'+(i%2?102:86)+'" font-size="13" fill="#86695a">'+l+'</text>').join('')+
 [51,79,125].map(n=>'<text x="'+X(n)+'" y="24" font-size="13" fill="#86695a">DDG-'+n+'</text>').join('')+'<text x="'+X(134)+'" y="24" font-size="13" fill="#86695a">建造中 →</text>';
 $('mini').innerHTML=Object.keys(F).map(k=>'<button data-f="'+k+'" aria-pressed="'+(k===fl)+'"><svg viewBox="20 40 980 220">'+parts(k).replace(/data-c="/g,'data-x="')+'</svg><b>'+k+'</b><div class="chg">'+CHG[k].map(([t,m])=>'<span class="'+(m?'':'o')+'">'+esc(t)+'</span>').join('')+'</div></button>').join('');
}
function ops(){
 $('der').innerHTML=['tico','kongo','atago','maya','sejong','alvaro','hobart','nansen'].map(k=>'<button data-e="'+k+'"><b>'+esc(E[k].zh)+'</b><span class="sq">'+Array.from({length:E[k].n||0},()=>'<i class="s"></i>').join('')+'</span></button>').join('');
}
// palette
let hit=[],hi=0;
let idx=[];
/** Search text; built again when newer records change the tables. */
const reindex=()=>{idx=Object.keys(E).map(k=>({k,s:(E[k].zh+' '+E[k].en+' '+shortName(k)+' '+(CAT[E[k].cat]||'')+' '+typeOf(k)+' '+E[k].mk+' '+(E[k].cc||[]).join(' ')).toLowerCase()}))};reindex();
function palShow(){$('palOv').classList.add('show');$('q').value='';find();setTimeout(()=>$('q').focus(),30)}
function palHide(){$('palOv').classList.remove('show')}
function find(){
 const q=$('q').value.trim().toLowerCase();
 hit=(q?idx.filter(x=>q.split(/\s+/).every(w=>x.s.includes(w))):idx).map(x=>x.k);hi=0;
 const grp=[['元件','sys'],['彈藥','mun'],['載台','plat']];let n=0;
 $('pres').innerHTML=grp.map(([g,t])=>{const ks=hit.filter(k=>E[k].t===t);if(!ks.length)return '';return '<div class="gh">'+g+'</div>'+ks.map(k=>'<button data-i="'+(n++)+'" data-e="'+k+'">'+sil(k,34,20)+esc(E[k].zh)+'<small>'+esc(E[k].en)+'</small></button>').join('')}).join('')||'<div class="gh">找不到</div>';
 hit=[...$('pres').querySelectorAll('button')].map(b=>b.dataset.e);mark();
}
function mark(){$('pres').querySelectorAll('button').forEach((b,i)=>b.classList.toggle('on',i===hi));const b=$('pres').querySelector('button.on');if(b&&b.scrollIntoView)b.scrollIntoView({block:'nearest'})}
$('q').addEventListener('input',find);
$('q').addEventListener('keydown',e=>{
 if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();if(!hit.length)return;hi=(hi+(e.key==='ArrowDown'?1:hit.length-1))%hit.length;mark()}
 if(e.key==='Enter'&&hit[hi]){e.preventDefault();palHide();open(hit[hi])}
 if(e.key==='Escape')palHide()});
$('openPal').addEventListener('click',palShow);
$('palOv').addEventListener('click',e=>{if(e.target===$('palOv'))palHide()});
addEventListener('keydown',e=>{
 if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'||e.key==='/'&&!/INPUT|TEXTAREA/.test(document.activeElement.tagName)){e.preventDefault();palShow()}
 if(e.key==='Escape'){palHide();$('cmpOv').classList.remove('show');rankClose();vsClose();mkClose();simClose()}
 if(e.key==='Backspace'&&e.altKey)back();
});

// full same-type comparison
let vsId=null,vsEra='all',vsKey=null,rkId=null,rkKey=null,rkAll=false;
const TOP=20;
const ranked=(ks,lb,u)=>ks.map(k=>[k,valOf(k,lb,u)]).filter(x=>x[1]!=null).sort((a,b)=>b[1]-a[1]);
/** Highest value first, equal values share a place. Only the first 20 show until 「顯示全部」; the weapon being read always shows. */
function rankList(vk,id,lb,u){
 const ks=vk.map(x=>x[0]),mx=vk.length?vk[0][1]:1,row=([k,v])=>{const s=E[k].st.find(x=>x[0]===lb&&x[2]===u),pr=prOf(k,ks,lb,u);return '<div class="rk'+(k===id?' cur':'')+'" data-e="'+k+'"><span class="n">'+(1+vk.filter(x=>x[1]>v).length)+'</span><div class="nmw">'+flagBtn((E[k].cc||[])[0],12)+'<button class="nm">'+esc(shortName(k))+'<small>'+(E[k].yt||'—')+' · '+esc((E[k].cc||[]).map(c=>CC[c]||c).slice(0,4).join('、'))+((E[k].cc||[]).length>4?' 等':'')+'</small></button></div><div class="trk"><i class="fill" style="background:'+(DIR[lb]?prCol(pr,1):'#a99886')+'" data-w="'+(mx?v/mx*100:0).toFixed(1)+'"></i></div><b>'+fmt(v)+' <small>'+esc(u)+'</small>'+tag(s[3])+'</b></div>'};
 const top=rkAll?vk:vk.slice(0,TOP),me=vk.find(x=>x[0]===id);
 return top.map(row).join('')+(me&&!top.includes(me)?'<div class="rkgap">⋯</div>'+row(me):'')+(vk.length>TOP?'<button class="rkall" data-rkall>'+(rkAll?'只看前 '+TOP+' 名':'顯示全部 '+vk.length+' 名')+'</button>':'');
}
/** 性能 PR → one spec, everybody in the chosen range. */
function rankOpen(id,key,keep){
 if(!keep)rkAll=false;rkId=id;rkKey=key;const [lb,u]=key.split('|'),vk=ranked(cohort(lb,u,id),lb,u),v=valOf(id,lb,u),at=1+vk.filter(x=>x[1]>v).length,n=lvNote(id),L=levelAt(id);
 $('rkBody').innerHTML='<div class="vsh"><div><small>'+esc(L.l)+' · 性能排名</small><h3>'+esc(lb)+(u?' <span class="vsx">'+esc(u)+'</span>':'')+'</h3></div><div class="vsa"><button class="ib" id="rkX" aria-label="關閉">✕</button></div></div>'
  +'<p class="rksum">'+esc(E[id].zh)+' 排第 <b>'+at+'</b> 名，共 '+vk.length+' 項有這個數字'+(vk.length>2?'（PR '+prOf(id,vk.map(x=>x[0]),lb,u)+'）':'')+'。'+(DIR[lb]?'':'數值大小不分好壞，只由大排到小。')+'</p>'
  +'<div class="vsl"><div class="rg"><b>比較範圍</b><div class="coh lvs">'+lvBar(id)+(E[id].yr?'<button data-coh="'+(coh==='era'?'all':'era')+'" aria-pressed="'+(coh==='era')+'">只看同年代 '+era(id)+'</button>':'')+'</div></div>'+(n?'<p>'+n+'</p>':'')+'</div>'+rankList(vk,id,lb,u);
 $('rkOv').classList.add('show');document.body.classList.add('noscroll');grow($('rkBody'));
}
function rankClose(){if(!$('rkOv').classList.contains('show'))return;$('rkOv').classList.remove('show');document.body.classList.remove('noscroll')}
const grow=el=>requestAnimationFrame(()=>requestAnimationFrame(()=>el.querySelectorAll('.fill').forEach(f=>f.style.width=f.dataset.w+'%')));
const eraOf=k=>E[k].yr==null?null:E[k].yr<=1991?'cold':'mod';
function dimOf(k){const st=E[k].st||[],g=lb=>{const s=st.find(x=>x[0]===lb);return s?s[1]:null};
 const L=g('長度')||g('艦長')||g('機長'),D=g('彈徑');return {L,D:D!=null?D/100:null}}
function shapeSvg(k,L,D,x,y,sc){const e=E[k],w=L*sc,cl=k===vsId?'cur':'';
 if(e.t==='mun'){const est=D==null,d=Math.max((est?L*.07:D)*sc,3),fin=d*1.15,nose=Math.min(d*2.2,w*.18);
  return '<g class="shp '+cl+(est?' est':'')+'"><path d="M'+x+','+(y-d/2)+' H'+(x+w-nose)+' Q'+(x+w)+','+y+' '+(x+w-nose)+','+(y+d/2)+' H'+x+' Z"/><path d="M'+x+','+(y-d/2)+' l'+(w*.02)+','+(-fin)+' h'+(w*.06)+' l'+(w*.03)+','+fin+' Z M'+x+','+(y+d/2)+' l'+(w*.02)+','+fin+' h'+(w*.06)+' l'+(w*.03)+','+(-fin)+' Z"/>'+(e.cat==='sam'?'<path d="M'+(x+w*.42)+','+(y-d/2)+' l'+(w*.03)+','+(-fin*.7)+' h'+(w*.06)+' l'+(w*.02)+','+(fin*.7)+' Z M'+(x+w*.42)+','+(y+d/2)+' l'+(w*.03)+','+(fin*.7)+' h'+(w*.06)+' l'+(w*.02)+','+(-fin*.7)+' Z"/>':'')+'</g>'}
 const P=pts=>pts.map((p,i)=>(i?'L':'M')+(x+p[0]*w).toFixed(1)+','+(y+p[1]*w).toFixed(1)).join(' ')+' Z';
 const wheel=(c,dy,r)=>{const R=(r*w).toFixed(1);return '<path d="M'+(x+(c-r)*w).toFixed(1)+','+(y+dy*w).toFixed(1)+' a'+R+','+R+' 0 1,0 '+(2*R)+',0 a'+R+','+R+' 0 1,0 '+(-2*R)+',0 Z"/>'};
 const G=(...ps)=>'<g class="shp '+cl+'">'+ps.map(p=>typeof p==='string'?p:'<path d="'+P(p)+'"/>').join('')+'</g>',ro=(e.rec||{}).role;
 if(e.cat==='carrier')return G([[.03,0],[.97,0],[.93,.07],[.06,.07]],[[0,-.025],[.94,-.025],[ro==='stovl'||ro==='stobar'?1:.99,ro==='stovl'||ro==='stobar'?-.05:-.025],[.97,0],[.03,0]],[[.56,-.025],[.7,-.025],[.69,-.075],[.57,-.075]],[[.625,-.075],[.645,-.075],[.638,-.125],[.632,-.125]]);
 if(e.cat==='drone')return ro==='loitering'?G([[0,.0],[.16,-.02],[.8,-.045],[.95,-.03],[1,0],[.95,.03],[.8,.045],[.16,.02]],[[.03,-.02],[.03,-.09],[.16,-.07],[.62,-.035]],[[-.03,-.04],[-.01,-.04],[-.01,.04],[-.03,.04]]):G([[.03,-.03],[.45,-.045],[.8,-.075],[.95,-.06],[1,-.02],[.94,.02],[.4,.03],[.05,.01]],[[.04,-.02],[0,-.14],[.07,-.14],[.15,-.035]],[[.42,-.01],[.6,-.01],[.58,.012],[.44,.012]],[[.86,.018],[.92,.018],[.915,.05],[.865,.05]],[[-.02,-.09],[-.008,-.09],[-.008,.07],[-.02,.07]]);
 if(e.cat==='artillery'&&(ro==='mlrs'||/輪式|卡車/.test(((e.rec.specs||{}).mobility||{}).value||'')))return G([[0,-.02],[1,-.02],[1,.05],[0,.05]],[[.76,-.02],[.76,-.2],[.93,-.2],[.985,-.12],[1,-.02]],[[.82,-.18],[.92,-.18],[.955,-.12],[.82,-.12]],...(ro==='mlrs'?[[[.02,-.06],[.58,-.27],[.62,-.15],[.06,-.03]]]:[[[.05,-.02],[.08,-.1],[.24,-.12],[.3,-.02]],[[.12,-.1],[.98,-.27],[.985,-.25],[.14,-.07]]]),[.12,.3,.84].map(c=>wheel(c,.05,.055)).join(''));
 if(e.cat==='heli')return G([[.34,-.02],[.4,-.065],[.62,-.075],[.74,-.055],[.84,-.005],[.86,.03],[.78,.06],[.42,.06],[.35,.03]],[[.66,-.045],[.735,-.045],[.81,-.002],[.68,0]],[[0,-.035],[.36,-.03],[.36,.01],[.02,-.012]],[[0,-.035],[.045,-.03],[0,-.13],[-.03,-.13]],[[.52,-.075],[.56,-.075],[.555,-.105],[.525,-.105]],[[.08,-.115],[1,-.115],[1,-.104],[.08,-.104]],[[.46,.06],[.48,.06],[.46,.095],[.44,.095]],[[.68,.06],[.7,.06],[.72,.095],[.7,.095]],wheel(.445,.1,.018),wheel(.715,.1,.018));
 if(e.cat==='aircraft')return '<g class="shp '+cl+'"><path d="'+P([[0,-.01],[.2,-.04],[.75,-.05],[.92,-.035],[1,0],[.9,.03],[.7,.04],[.05,.035]])+'"/><path d="'+P([[.02,-.02],[.09,-.2],[.17,-.2],[.22,-.03]])+'"/><path d="'+P([[.3,.02],[.58,.0],[.62,.05],[.28,.09]])+'"/></g>';
 if(['vehicle','artillery'].includes(e.cat))return '<g class="shp '+cl+'"><path d="'+P([[0,-.06],[.06,-.1],[.7,-.1],[.81,-.05],[.78,0],[.7,.055],[.08,.055],[.01,0]])+'"/><path d="'+P([[.16,-.1],[.2,-.2],[.46,-.21],[.56,-.17],[.58,-.1]])+'"/><path d="'+P([[.57,-.165],[.985,-.16],[.985,-.146],[.57,-.142]])+'"/>'+[.12,.23,.34,.45,.56,.67].map(c=>wheel(c,.01,.04)).join('')+'</g>';
 if(e.cat==='airdefense')return '<g class="shp '+cl+'"><path d="'+P([[0,-.02],[.74,-.02],[.74,-.14],[.92,-.14],[1,-.04],[1,.05],[0,.05]])+'"/><path d="'+P([[.05,-.04],[.6,-.26],[.64,-.17],[.1,-.02]])+'"/>'+[.12,.26,.62,.86].map(c=>wheel(c,.06,.045)).join('')+'</g>';
 if(e.cat==='sub')return '<g class="shp '+cl+'"><path d="'+P([[0,0],[.12,-.035],[.3,-.05],[.9,-.05],[.98,-.03],[1,0],[.98,.035],[.9,.055],[.3,.055],[.12,.035]])+'"/><path d="'+P([[.55,-.05],[.565,-.125],[.68,-.125],[.7,-.05]])+'"/><path d="'+P([[.03,-.01],[0,-.08],[.04,-.08],[.1,-.03]])+'"/><path d="'+P([[.03,.01],[0,.08],[.04,.08],[.1,.03]])+'"/></g>';
 return '<g class="shp '+cl+'"><path d="'+P([[0,0],[1,0],[.97,.07],[.05,.07]])+'"/><path d="'+P([[.3,0],[.62,0],[.6,-.07],[.33,-.07]])+'"/><path d="'+P([[.45,-.07],[.47,-.07],[.465,-.13],[.455,-.13]])+'"/></g>'}
/** Top view stretched to the real 機長 × 翼展 (nose right), or null when either is unknown. */
const PLAN={fighter:'fighter',tanker:'kc130h',transport:'kc130h',patrol:'neptune',aew:'neptune',bizjet:'bizjet'};
function plan(k){const e=E[k];if(e.cat!=='aircraft')return null;
 const im=SHAPE(k);if(im){const g=lb=>(e.st.find(s=>s[0]===lb)||[])[1],L=g('機長'),B=g('翼展');if(L&&B)return {L,B,own:true,inner:'viewBox="0 0 '+im.w+' '+im.h+'" preserveAspectRatio="none" overflow="visible"><image href="'+im.src+'" width="'+im.w+'" height="'+im.h+'" preserveAspectRatio="none"/></svg>'}}
 const own=DRAW[DRAWN[k]],d=own&&own.v==='俯視'?own:DRAW[PLAN[e.rec.role]||'seaharrier'],v=lb=>(e.st.find(s=>s[0]===lb)||[])[1],L=v('機長'),B=v('翼展');if(!L||!B)return null;
 const n=[...d.svg().matchAll(/points="([^"]+)"/g)].flatMap(m=>m[1].split(' ').map(p=>p.split(',').map(Number))),xs=n.map(p=>p[0]),ys=n.map(p=>p[1]),a=Math.min(...xs),b=Math.max(...xs),c=Math.min(...ys),f=Math.max(...ys);
 return {L,B,own:d===own,inner:'viewBox="'+[a,c,b-a,f-c].join(' ')+'" preserveAspectRatio="none" overflow="visible">'+d.svg()+'</svg>'}}
/** Aircraft: parked side by side, nose up, one scale. */
function fleet(ks){
 const ps=ks.map(k=>[k,plan(k)]).filter(x=>x[1]);if(!ps.length)return '<div class="vs">這一類沒有機長與翼展資料，暫時無法按比例畫外型。</div>';
 const mL=Math.max(...ps.map(x=>x[1].L)),mB=Math.max(...ps.map(x=>x[1].B));
 return '<div class="fleetw"><div class="fleet" style="--m:min('+(270/mL).toFixed(2)+'px,calc(88cqw / '+mB+'))">'+ps.map(([k,p])=>'<div class="fl'+(k===vsId?' cur':'')+'" data-e="'+k+'"><span class="fp" style="width:calc('+p.B+' * var(--m));height:calc('+p.L+' * var(--m))"><svg class="plan" style="width:calc('+p.L+' * var(--m));height:calc('+p.B+' * var(--m))" '+p.inner+'</span><b>'+flagBtn((E[k].cc||[])[0],12)+'<button class="nm">'+esc(shortName(k))+'</button></b><small>機長 '+fmt(p.L)+' m · 翼展 '+fmt(p.B)+' m</small></div>').join('')+'</div></div><div class="vs">全部用同一比例尺，長寬照機長與翼展畫</div>'}
function vsShapes(ks){
 if(E[ks[0]].cat==='aircraft')return fleet(ks);
 const ds=ks.map(k=>[k,dimOf(k)]).filter(([,d])=>d.L);if(!ds.length)return '<div class="vs">這一類沒有長度資料，暫時無法按比例畫外型。</div>';
 const mx=Math.max(...ds.map(([,d])=>d.L)),W=760,sc=W/mx,step=mx>150?50:mx>60?20:mx>12?5:1,tick=[];for(let m=0;m<=mx;m+=step)tick.push('<i style="left:'+(m/mx*100).toFixed(2)+'%">'+m+'</i>');
 return '<div class="shapes">'+ds.map(([k,d])=>{const e=E[k],w=d.L*sc,dd=Math.max((d.D||d.L*.07)*sc,3),ex=e.t==='mun'?[dd*1.8,dd*1.8]:e.cat==='heli'?[w*.07,w*.1]:['vehicle','artillery','airdefense'].includes(e.cat)?[w*.27,w*.11]:e.cat==='sub'?[w*.13,w*.09]:[w*.14,w*.08];
  const sh=SHAPE(k),ih=sh?w*sh.h/sh.w:0;return '<div class="sr'+(k===vsId?' cur':'')+'" data-e="'+k+'"><span class="sl"><b>'+flagBtn((e.cc||[])[0],12)+'<button class="nm">'+esc(shortName(k))+'</button></b><small>'+fmt(d.L)+' m'+(d.D?' × '+fmt(+(d.D*100).toFixed(1))+' cm':'')+'</small></span><svg viewBox="0 0 '+W+' '+(sh?ih:ex[0]+ex[1]+4).toFixed(1)+'" aria-hidden="true">'+(sh?'<image href="'+sh.src+'" width="'+w.toFixed(1)+'" height="'+ih.toFixed(1)+'" preserveAspectRatio="none"/>':shapeSvg(k,d.L,d.D,0,ex[0]+2,sc))+'</svg></div>'}).join('')+'<div class="ax"><span></span><div>'+tick.join('')+'<em>m</em></div></div></div><div class="vs">同一比例尺'+(E[ks[0]].t==='mun'?'；彈體粗細為示意':'')+'</div>'}
function vsOpen(id,keep){id=rid(id);if(!id)return;vsId=id;if(!keep)rkAll=false;
 const L=levelAt(id);let ks=L.ks;const all=ks.length;if(vsEra!=='all')ks=ks.filter(k=>eraOf(k)===vsEra||k===id);
 ks.sort((a,b)=>(E[a].yr||9999)-(E[b].yr||9999));
 const labels=[];ks.forEach(k=>E[k].st.forEach(s=>{const key=s[0]+'|'+s[2];if(!labels.includes(key))labels.push(key)}));
 labels.sort((a,b)=>ks.filter(k=>E[k].st.some(s=>s[0]+'|'+s[2]===b)).length-ks.filter(k=>E[k].st.some(s=>s[0]+'|'+s[2]===a)).length);
 if(!vsKey||!labels.includes(vsKey))vsKey=labels[0];
 let h='<div class="vsh"><div><small>'+esc(L.l)+' · 同類完整比較</small><h3>'+esc(E[id].zh)+(all>1?' 與 '+(all-1)+' 項'+(Math.min(lv,levels(id).length-1)?esc(L.l):'同類'):'')+'</h3></div><div class="vsa"><a class="ib" href="#vs-'+id+'" target="_blank" rel="noopener" title="新分頁開啟" aria-label="新分頁開啟">↗</a><button class="ib" id="vsX" aria-label="關閉">✕</button></div></div>';
 {const n=lvNote(id);h+='<div class="vsl"><div class="rg"><b>比較範圍</b><div class="coh lvs">'+lvBar(id)+'</div></div>'+(all>1?'<div class="rg"><b>年代</b><div class="coh">'+[['all','全部'],['cold','冷戰'],['mod','現代']].map(([v,l])=>'<button data-vera="'+v+'" aria-pressed="'+(vsEra===v)+'">'+l+'</button>').join('')+'</div></div>':'')+(n?'<p>'+n+'</p>':'')+(all<2?'<button class="lnk" data-addrole="'+id+'">請 agent 新增其他「'+esc(L.l)+'」</button>':'')+'</div>'}
 h+='<div class="vsec"><h4>外型 · 同比例</h4>'+vsShapes(ks)+'</div>';
 // ranking for chosen key
 const [lb,u]=vsKey?vsKey.split('|'):['',''];const vk=ranked(ks,lb,u);
 if(ks.length>1)h+='<div class="vsec"><h4>排行</h4><div class="keys">'+labels.map(k=>{const [l,uu]=k.split('|');return '<button data-vkey="'+esc(k)+'" aria-pressed="'+(k===vsKey)+'">'+esc(l)+'</button>'}).join('')+'</div>'+rankList(vk,id,lb,u)+'</div>';
 // full table
 h+='<div class="vsec"><h4>全部參數</h4><div class="vtw"><table class="vt"><thead><tr><th></th>'+ks.map(k=>'<th class="'+(k===id?'cur':'')+'"><button data-e="'+k+'">'+sil(k,48,24)+'<b>'+esc(shortName(k))+'</b><small>'+(E[k].yt||'—')+'</small></button>'+flags(E[k].cc,12,3)+'</th>').join('')+'</tr></thead><tbody>'+labels.map(key=>{const [l,uu]=key.split('|'),vals=ks.map(k=>valOf(k,l,uu)),m=Math.max(...vals.filter(v=>v!=null));
  return '<tr><td class="lb">'+esc(l)+'<small>'+esc(uu)+'</small></td>'+ks.map((k,i)=>{const v=vals[i];if(v==null)return '<td class="'+(k===id?'cur':'')+'"><span class="na">—</span></td>';const s=E[k].st.find(x=>x[0]===l&&x[2]===uu),best=DIR[l]&&v===m;return '<td class="'+(k===id?'cur':'')+(best?' best':'')+'"><span>'+fmt(v)+'</span>'+tag(s[3])+'<div class="trk"><i class="fill" data-w="'+(v/m*100).toFixed(1)+'"></i></div></td>'}).join('')+'</tr>'}).join('')+'</tbody></table></div><div class="vs">— 代表沒有可查證的數字；欄位依服役年排序；點名稱進入該項</div></div>';
 $('vsBody').innerHTML=h;fold($('vsBody'),'.vsec');$('vsOv').classList.add('show');document.body.classList.add('noscroll');
 try{history.replaceState(null,'','#vs-'+id)}catch(_){}
 grow($('vsBody'));
}
function vsClose(keep){if(!$('vsOv').classList.contains('show'))return;$('vsOv').classList.remove('show');document.body.classList.remove('noscroll');if(!keep)try{history.replaceState(null,'','#'+cur)}catch(_){}}
// manufacturers: every company name is a link to everything of theirs in the database
let mkId=null,mkTab='own',mkSvc=null,ORG=null;const setOrg=o=>{ORG=o};
const mkHtml=s=>MK.split(s).map(([x,m])=>m?'<button class="mkl" data-mk="'+m+'">'+esc(x)+'</button>':esc(x)).join('');
const mkName=m=>{const x=MK.all[m];return x.zh&&x.zh!==x.en?x.zh+' '+x.en:x.en};
function mkCards(l){return '<div class="mkc">'+l.map(({id,main,parts,badge})=>{const e=E[id];return '<button class="mki" data-e="'+id+'"><span class="sp">'+picture(id)[0]+'</span><b>'+esc(e.zh)+'</b><small>'+esc(typeOf(id))+(e.yt?' · '+esc(String(e.yt)):'')+'</small>'+(badge?'<em class="mkb">'+esc(badge)+'</em>':'')+(main?'':'<small class="pt">負責：'+esc(parts.join('、'))+'</small>')+'</button>'}).join('')+'</div>'}
/** One grid, in catalogue order then by year; each card already names its type. */
function mkList(l){const o=Object.keys(NAMES),g=x=>o.indexOf(GRP[E[x.id].cat]);return mkCards([...l].sort((a,b)=>g(a)-g(b)||(E[a.id].yr||9999)-(E[b.id].yr||9999)))}
/** Opened from a weapon's page, a maker first shows what its home service flies, sails and fires; otherwise its own products. */
function mkOpen(m,from){const M=MK.all[m];if(!M)return;mkId=m;const C=M.country,sv=C&&ORG&&ORG.has(C)?ORG.home(C,from):null;mkSvc=sv?[C,sv]:null;mkTab=from&&sv?'svc':'own';mkDraw()}
function mkDraw(){const m=mkId,M=MK.all[m];
 const own=MK.of[m]||[],main=own.filter(x=>x.main),part=own.filter(x=>!x.main),kids=Object.keys(MK.all).filter(k=>MK.all[k].into===m);
 const chip=k=>'<button class="chipb" data-mk="'+k+'">'+esc(mkName(k))+'<small>'+(MK.of[k]||[]).length+'</small></button>';
 const seen=new Set(own.map(x=>x.id)),kin=[];
 const walk=k=>Object.keys(MK.all).filter(c=>MK.all[c].into===k).forEach(c=>{const l=(MK.of[c]||[]).filter(x=>!seen.has(x.id));l.forEach(x=>seen.add(x.id));if(l.length)kin.push([c,l]);walk(c)});walk(m);
 const P=M.products||[],nrm=s=>s.toLowerCase().replace(/[^a-z0-9]/g,''),todo=P.map((p,i)=>[p,i]).filter(([p])=>!Object.keys(E).some(k=>nrm(E[k].en).startsWith(nrm(p.en))));
 let h='<div class="vsh"><div><small>廠商'+(M.country?' · '+esc(CC[M.country]||M.country_zh||M.country):'')+'</small><h3>'+(M.country?flagBtn(M.country,18)+' ':'')+esc(mkName(m))+'</h3></div><div class="vsa"><button class="ib" id="mkX" aria-label="關閉">✕</button></div></div>';
 if(mkSvc){const [c,k]=mkSvc;h+='<div class="mkt" role="group" aria-label="切換清單"><button data-mkt="svc" aria-pressed="'+(mkTab==='svc')+'">'+esc(ORG.name(c,k))+'的裝備<small>'+ORG.count(c,k)+'</small></button><button data-mkt="own" aria-pressed="'+(mkTab==='own')+'">這家公司的武器<small>'+own.length+'</small></button></div>'}
 if(mkTab==='svc'){const [c,k]=mkSvc;h+='<div class="mksv">'+ORG.svcChips(c,k)+'<button class="ogo" data-org="'+c+'" data-svc="'+k+'">在「國家與單位」頁看 →</button></div>'+ORG.sections(c,k,new Set(own.map(x=>x.id)),'這家公司製造或參與');return mkShow(h)}
 if(M.about)h+='<p class="mka">'+esc(M.about)+'</p>';
 if(M.into||kids.length)h+='<div class="mkk">'+(M.into?'<span>現在屬於</span>'+chip(M.into):'')+(kids.length?'<span>併入或旗下</span>'+kids.map(chip).join(''):'')+'</div>';
 h+='<div class="vsec"><h4>資料庫裡的武器 '+(main.length+part.length)+'</h4>'+(main.length?mkList(main):part.length?'':'<p class="vs">資料庫還沒有直接掛這家名字的武器。</p>')+(part.length?'<div class="mkg pt2"><h5>參與的子系統<small>'+part.length+'</small></h5>'+mkCards(part)+'</div>':'')+'</div>';
 kin.forEach(([k,l])=>{h+='<div class="vsec"><h4>'+esc(mkName(k))+' 時期 '+l.length+'</h4>'+mkList(l)+'</div>'});
 if(todo.length)h+='<div class="vsec"><h4>其他主要產品，尚未收錄 '+todo.length+'</h4><div class="mkn">'+todo.map(([p,i])=>'<button data-mknew="'+i+'"><b>'+esc(p.zh)+'</b><small>'+esc(p.en)+'</small><i>'+esc(p.type)+'</i></button>').join('')+'</div><div class="vs">按一下會產生請 agent 新增的指令。</div></div>';
 if(M.url)h+='<p class="vs mks">公司資料'+(P.length?'與產品清單':'')+'來源：<a href="'+esc(M.url)+'" target="_blank" rel="noopener">'+esc(M.url_title||'Wikipedia')+'</a></p>';
 mkShow(h);
}
function mkShow(h){const m=mkId;
 $('mkBody').innerHTML=h;fold($('mkBody'),'.vsec');$('mkOv').classList.add('show');$('mkOv').firstElementChild.scrollTop=0;document.body.classList.add('noscroll');
 try{history.replaceState(null,'','#maker-'+m)}catch(_){}
}
function mkClose(keep){if(!$('mkOv').classList.contains('show'))return;$('mkOv').classList.remove('show');document.body.classList.remove('noscroll');if(!keep)try{history.replaceState(null,'','#'+cur)}catch(_){}}
// collapsible sections
const folded=new Set();
function fold(root,sel){root.querySelectorAll(sel||'.sec').forEach(sec=>{const h=sec.querySelector(':scope>h4');if(!h)return;const k=h.dataset.fold||h.textContent.replace(/[\d·\s]+$/,'').trim();h.dataset.fold=k;h.setAttribute('role','button');h.tabIndex=0;h.setAttribute('aria-expanded',!folded.has(k));if(!h.querySelector('.chev'))h.insertAdjacentHTML('beforeend','<i class="chev">⌄</i>');sec.classList.toggle('fold',folded.has(k))})}
// ---------- interception model ----------
const isDef=k=>GRP[E[k].cat]==='sam';
const THR=()=>Object.keys(SIM).filter(k=>!isDef(k)),DEF=()=>Object.keys(SIM).filter(isDef);
let sm={t:'moskit',d:'sm2',p:{}};
const MACH=340;
const stv=(k,lb)=>{const s=(E[k].st||[]).find(x=>x[0]===lb);return s?[s[1],s[3]]:null};
function simDefaults(t,d){const T=SIM[t],D=SIM[d],rng=stv(d,'射程')||[20,'Q'];
 return {tv:T.v,talt:T.alt,tta:T.ta,tg:T.g,dv:D.v,dr:rng,drmin:D.rmin,dg:D.g,hr:[20,'Q'],rt:[8,'Q'],ch:[2,'Q'],salvo:[2,'Q'],n:[1,'Q'],pk0:[0.7,'Q'],term:[t==='moskit'?9:10,t==='moskit'?'WM':'Q']}}
const SL={tv:['速度','Mach',0.5,4,0.01],talt:['巡航高度','m',1,300,1],tta:['末段高度','m',1,100,1],tg:['末段機動','g',1,20,0.5],term:['末段距離','km',2,30,1],
 dv:['速度','Mach',0.5,5,0.1],dr:['最大射程','km',3,400,1],drmin:['最小射程','km',0.3,10,0.1],dg:['可承受過載','g',5,60,1],
 hr:['雷達天線高度','m',5,60,1],rt:['反應時間','秒',2,30,1],ch:['同時導引通道','個',1,8,1],salvo:['每次齊射','枚',1,4,1],n:['來襲數量','枚',1,8,1],pk0:['基準單發命中率','',0.1,0.95,0.05]};
function horizon(hr,ht){return 4.12*(Math.sqrt(hr)+Math.sqrt(ht))}
function simCalc(){const P=sm.p,v=k=>P[k][0],D=SIM[sm.d];
 const Vt=v('tv')*MACH/1000,Vm=v('dv')*MACH/1000*0.75,Rd=Math.min(horizon(v('hr'),v('talt')),300),Rmax=v('dr'),Rmin=v('drmin');
 const opp=[];let t=v('rt');
 for(let i=0;i<60;i++){const r=Rd-Vt*t;if(r<=0)break;let ri=r*Vm/(Vm+Vt);
  if(ri>Rmax){t+=(ri-Rmax)*(Vm+Vt)/Vm/Vt;continue}
  if(ri<Rmin)break;const tau=r/(Vm+Vt);
  const inTerm=ri<=v('term'),gt=inTerm?v('tg'):1.5,alt=inTerm?v('tta'):v('talt');
  const fG=Math.min(1,Math.max(.15,v('dg')/(3*gt))),fV=Math.min(1,Math.max(.3,1.2-.6*Vt/(v('dv')*MACH/1000)));
  let fA=1,why=[];if(D.minAlt&&alt<D.minAlt[0]){fA=.25;why.push('低於最低接戰高度')}else if(alt<10&&/SARH|CLOS/.test(D.gd)&&D.gd!=='ACLOS'){fA=.85;why.push('貼海多路徑')}
  if(D.gd==='CLOS'&&Vt*1000/MACH>1){fA*=.5;why.push('人工指令導引追不上超音速')}
  const pk=Math.max(.01,Math.min(.99,v('pk0')*fG*fV*fA));
  opp.push({tl:t,ti:t+tau,ri,pk,gt,why,fG,fV,fA});t+=tau+2}
 return {Vt,Vm,Rd,warn:Rd/Vt,opp}}
function mc(c,N){const P=sm.p,ch=P.ch[0],s=P.salvo[0],n=P.n[0];let all=0,leak=0,fired=0,kill=0;const hist=new Array(n+1).fill(0);
 for(let it=0;it<N;it++){const alive=new Array(n).fill(true);let f=0;
  for(const o of c.opp){let used=0;for(let j=0;j<n&&used<ch;j++){if(!alive[j])continue;used++;f+=s;for(let m=0;m<s;m++){if(Math.random()<o.pk){alive[j]=false;break}}}}
  const left=alive.filter(Boolean).length;hist[left]++;leak+=left;kill+=n-left;if(!left)all++;fired+=f}
 return {pAll:all/N,leak:leak/N,fired:fired/N,ratio:kill?fired/kill:Infinity,hist}}
function simRow(k){const [lb,u,a,b,st]=SL[k],[v,src]=sm.p[k];return '<label class="sr2"><span>'+lb+'</span><input type="range" min="'+a+'" max="'+b+'" step="'+st+'" value="'+v+'" data-sp="'+k+'"><b><span id="sv-'+k+'">'+fmt(+(+v).toFixed(2))+'</span> <small>'+u+'</small></b>'+(src==='Q'?'<em class="asm" title="資料查不到，這是假設值，可以拖動">假設</em>':tag(src))+'</label>'}
function simOpen(k,other){k=rid(k)||k;if(SIM[k]){if(isDef(k)){sm.d=k;if(other&&SIM[other])sm.t=other}else{sm.t=k;if(other&&SIM[other])sm.d=other}}sm.p=simDefaults(sm.t,sm.d);simDraw(true)}
function simFromHash(h){const m=h.slice(4).split('--');const a=rid(m[0]),b=rid(m[1]);if(a&&SIM[a]){if(!isDef(a))sm.t=a;else sm.d=a}if(b&&SIM[b]){if(isDef(b))sm.d=b;else sm.t=b}sm.p=simDefaults(sm.t,sm.d);simDraw(true)}
function simDraw(full){const c=simCalc(),r=mc(c,3000),P=sm.p;
 const pkAvg=c.opp.length?c.opp.reduce((a,o)=>a+o.pk,0)/c.opp.length:0,pk1=c.opp[0]?c.opp[0].pk:0;
 const need=p=>{let left=1,n=0;for(const o of c.opp){for(let m=0;m<P.salvo[0];m++){n++;left*=1-o.pk;if(1-left>=p)return n}}return null};
 const n90=need(.9),n99=need(.99),maxShots=c.opp.length*P.salvo[0];
 const opt=(ks,sel)=>ks.map(k=>'<option value="'+k+'"'+(k===sel?' selected':'')+'>'+esc(E[k].zh)+'</option>').join('');
 let h='';
 if(full){h+='<div class="vsh"><div><small>攔截模擬 · 單一武器對武器</small><h3><select id="simT" aria-label="來襲飛彈">'+opt(THR(),sm.t)+'</select> <span class="vsx">對</span> <select id="simD" aria-label="攔截飛彈">'+opt(DEF(),sm.d)+'</select></h3></div><div class="vsa"><button class="ib" id="simX" aria-label="關閉">✕</button></div></div><div id="simLive"></div>';
  $('simBody').innerHTML=h;$('simOv').classList.add('show');document.body.classList.add('noscroll');try{history.replaceState(null,'','#sim-'+sm.t+'--'+sm.d)}catch(_){}}
 const pc=x=>Math.round(x*100)+'%';
 let L='<div class="simk"><div class="kp big"><small>全部攔下的機率</small><b>'+pc(r.pAll)+'</b><small>'+P.n[0]+' 枚來襲</small></div><div class="kp"><small>平均耗彈</small><b>'+r.fired.toFixed(1)+'</b><small>枚</small></div><div class="kp"><small>交換比</small><b>'+(isFinite(r.ratio)?r.ratio.toFixed(1)+' : 1':'—')+'</b><small>擊落 1 枚要射幾枚</small></div><div class="kp"><small>90% 擊落 1 枚要</small><b>'+(n90||'做不到')+'</b><small>'+(n90?'枚':'時間內最多射 '+maxShots+' 枚')+'</small></div><div class="kp"><small>預警時間</small><b>'+c.warn.toFixed(0)+'</b><small>秒 · '+c.Rd.toFixed(0)+' km 雷達地平線</small></div><div class="kp"><small>可射機會</small><b>'+c.opp.length+'</b><small>輪 · 單發 '+pc(pkAvg)+'</small></div></div>';
 L+=simSvg(c);
 L+='<div class="simc"><div class="sc"><h4>'+esc(E[sm.t].zh)+' <i>來襲</i></h4>'+['tv','talt','tta','tg','term'].map(simRow).join('')+'</div><div class="sc"><h4>'+esc(E[sm.d].zh)+' <i>攔截</i></h4>'+['dv','dr','drmin','dg','pk0'].map(simRow).join('')+'</div><div class="sc"><h4>艦上條件</h4>'+['hr','rt','ch','salvo','n'].map(simRow).join('')+'</div></div>';
 L+='<div class="vsec"><h4>每一輪攔截</h4><div class="opps">'+(c.opp.length?c.opp.map((o,i)=>'<div class="op"><b>第 '+(i+1)+' 輪</b><span>'+o.ri.toFixed(1)+' km</span><span>單發 '+pc(o.pk)+'</span><small>'+(o.gt>1.5?'對方末段 '+o.gt+' g':'對方巡航中')+(o.why.length?' · '+o.why.join('、'):'')+'</small></div>').join(''):'<div class="vs">在射程內來不及攔截：雷達地平線太近，或對方太快。</div>')+'</div></div>';
 L+='<details class="simm"><summary>怎麼算的</summary><p>雷達地平線 = 4.12 ×（√天線高 + √目標高）km，決定多早看到對方。攔截彈平均速度取最高速的 75%，算出每一輪在多遠相遇；每輪之間留 2 秒判斷是否擊中（射後觀察再射）。</p><p>單發命中率 = 基準 × 機動係數（攔截彈過載 ÷ 3 倍目標過載）× 速度係數 × 高度係數。目標低於最低接戰高度時大幅降低，半主動導引貼海時略降。最後用 3,000 次蒙地卡羅模擬算出結果。</p><p>標「假設」的數值查不到公開資料，真實命中率屬機密。這是讓你比較量級的示意模型，不是真實戰力評估。</p></details>';
 $('simLive').innerHTML=L;fold($('simLive'),'.vsec')}
function simSvg(c){const W=1000,H=230,X0=40,X1=940,maxR=Math.max(c.Rd,1)*1.05,sx=r=>X1-(r/maxR)*(X1-X0),P=sm.p,ay=a=>H-40-Math.log10(1+a)/Math.log10(1+Math.max(400,P.talt[0]*1.3))*(H-80);
 let s='<svg class="simv" viewBox="0 0 '+W+' '+H+'" id="simSvg"><rect x="'+X0+'" y="20" width="'+(X1-X0)+'" height="'+(H-60)+'" fill="#fffaf3" rx="10"/><path d="M'+X0+','+(H-40)+' H'+X1+'" stroke="#b9a48c"/>';
 for(let k=0;k<=maxR;k+=maxR>100?50:maxR>40?10:5)s+='<text x="'+sx(k)+'" y="'+(H-22)+'" text-anchor="middle" class="sv">'+k+' km</text>';
 const term=P.term[0];s+='<rect x="'+sx(Math.min(term,maxR))+'" y="20" width="'+(X1-sx(Math.min(term,maxR)))+'" height="'+(H-60)+'" fill="#b8562a" fill-opacity=".08"/><text x="'+(sx(Math.min(term,maxR))+6)+'" y="36" class="sv">末段機動區</text>';
 s+='<path d="M'+sx(c.Rd)+',22 V'+(H-40)+'" stroke="#3f6585" stroke-dasharray="4 4"/><text x="'+(sx(c.Rd)+6)+'" y="50" class="sv" fill="#3f6585">雷達看到</text>';
 const dr=P.dr[0];if(dr<maxR)s+='<path d="M'+sx(dr)+',22 V'+(H-40)+'" stroke="#86695a" stroke-dasharray="2 4"/><text x="'+(sx(dr)-4)+'" y="64" text-anchor="end" class="sv">最大射程</text>';
 // threat path
 const pts=[];for(let r=c.Rd;r>=0;r-=c.Rd/60)pts.push(sx(r).toFixed(1)+','+ay(r<=term?P.tta[0]:P.talt[0]).toFixed(1));pts.push(sx(0)+','+ay(P.tta[0]));
 s+='<polyline points="'+pts.join(' ')+'" fill="none" stroke="#b8562a" stroke-width="2"/>';
 c.opp.forEach((o,i)=>{const x=sx(o.ri),y=ay(o.ri<=term?P.tta[0]:P.talt[0]);s+='<path d="M'+X1+','+(H-46)+' Q'+((x+X1)/2)+','+(y-40)+' '+x+','+y+'" fill="none" stroke="#3f6585" stroke-width="1.2" stroke-dasharray="3 3"/><circle cx="'+x+'" cy="'+y+'" r="'+(4+o.pk*6)+'" fill="#3f6585" fill-opacity=".18" stroke="#3f6585"/><text x="'+x+'" y="'+(y-12-o.pk*6)+'" text-anchor="middle" class="sv">'+Math.round(o.pk*100)+'%</text>'});
 s+='<g transform="translate('+(X1-14)+','+(H-52)+')"><path d="M-30,12 H26 L22,18 H-26Z M-8,12 V4 H8 V12 M0,4 V-4" fill="#2a1d14"/></g><text x="'+(X1-10)+'" y="'+(H-60)+'" text-anchor="end" class="sl">本艦</text>';
 s+='<g id="simAn"></g></svg><div class="simbar"><button class="go" id="simPlay">▶ 播放一次</button><span id="simRes" class="vs">高度為對數刻度；圓圈越大單發命中率越高</span></div>';
 return s}
let simRaf=0;
function simPlay(){const c=simCalc(),P=sm.p,svg=$('simSvg');if(!svg||!c.opp.length)return;cancelAnimationFrame(simRaf);
 const W=1000,H=230,X0=40,X1=940,maxR=Math.max(c.Rd,1)*1.05,sx=r=>X1-(r/maxR)*(X1-X0),term=P.term[0],ay=a=>H-40-Math.log10(1+a)/Math.log10(1+Math.max(400,P.talt[0]*1.3))*(H-80);
 // decide outcome of one run (single threat)
 const shots=[];let dead=null;for(const o of c.opp){for(let m=0;m<P.salvo[0];m++){const hit=Math.random()<o.pk;shots.push({o,m,hit:hit&&dead==null});if(hit&&dead==null)dead=o}if(dead)break}
 const tEnd=dead?dead.ti:c.Rd/c.Vt,dur=Math.min(9000,Math.max(3500,tEnd*120)),k=tEnd/dur,t0=performance.now(),g=$('simAn');
 const step=now=>{const t=(now-t0)*k,r=Math.max(0,c.Rd-c.Vt*t),y=ay(r<=term?P.tta[0]:P.talt[0]);let h='';
  if(!(dead&&t>=dead.ti))h+='<circle cx="'+sx(r)+'" cy="'+y+'" r="6" fill="#b8562a"/>';
  shots.forEach(s=>{const o=s.o,tl=o.tl+s.m*0.6,ti=o.ti+s.m*0.6;if(t<tl)return;const ix=sx(o.ri),iy=ay(o.ri<=term?P.tta[0]:P.talt[0]);
   if(t<ti){const f=(t-tl)/(ti-tl),x=X1+(ix-X1)*f,yy=(H-46)+(iy-(H-46))*f-Math.sin(f*Math.PI)*40;h+='<circle cx="'+x+'" cy="'+yy+'" r="3.5" fill="#3f6585"/>'}
   else if(t<ti+1.5)h+=s.hit?'<circle cx="'+ix+'" cy="'+iy+'" r="'+(10+(t-ti)*12)+'" fill="#f0a04b" opacity="'+(1-(t-ti)/1.5)+'"/>':'<text x="'+ix+'" y="'+(iy+22)+'" text-anchor="middle" class="sv">未中</text>'});
  g.innerHTML=h;
  if(t<tEnd+1.5)simRaf=requestAnimationFrame(step);else $('simRes').textContent=dead?'這一次：第 '+(c.opp.indexOf(dead)+1)+' 輪擊落，共射 '+shots.length+' 枚':'這一次：沒攔下，飛彈命中本艦（共射 '+shots.length+' 枚）'};
 simRaf=requestAnimationFrame(step)}
function simClose(keep){if(!$('simOv').classList.contains('show'))return;cancelAnimationFrame(simRaf);$('simOv').classList.remove('show');document.body.classList.remove('noscroll');if(!keep)try{history.replaceState(null,'','#'+cur)}catch(_){}}
document.addEventListener('input',e=>{const k=e.target.dataset&&e.target.dataset.sp;if(!k)return;sm.p[k]=[+e.target.value,'Q'];simDraw(false);const el=document.querySelector('[data-sp="'+k+'"]');if(el)el.focus()});
document.addEventListener('change',e=>{if(e.target.id==='simT'||e.target.id==='simD'){if(e.target.id==='simT')sm.t=e.target.value;else sm.d=e.target.value;sm.p=simDefaults(sm.t,sm.d);simDraw(true)}});
document.addEventListener('keydown',e=>{const h=e.target.closest&&e.target.closest('[data-fold]');if(h&&(e.key==='Enter'||e.key===' ')){e.preventDefault();h.click()}});
// ---------- flight-profile animation ----------
let pv=0,pRaf=0;
function profSec(id){const P=PROF[id];if(!P)return '';const vs=P.v;if(pv>=vs.length)pv=0;
 let h='<div class="sec"><h4>飛行與導引</h4>';
 if(vs.length>1)h+='<div class="keys">'+vs.map((v,i)=>'<button data-pv="'+i+'" aria-pressed="'+(i===pv)+'">'+esc(v.n)+'</button>').join('')+'</div>';
 h+='<div class="pfw"><svg class="pf" id="pf" viewBox="0 0 640 260" role="img" aria-label="'+esc(E[id].zh+'飛行剖面')+'"></svg><div class="pfcap" id="pfcap"></div><button class="ib pfp" id="pfPlay" aria-label="重播">↻</button></div>';
 h+='<div class="vs">高度為對數刻度、水平距離不按比例'+(vs[pv].src&&vs[pv].src!=='Q'?'，剖面依'+tag(vs[pv].src):'，剖面為示意')+'</div>';
 if(P.alt&&P.alt.length)h+='<div class="alts">'+P.alt.map(([l,t,sr])=>'<div><small>'+esc(l)+'</small><span>'+esc(t)+tag(sr)+'</span></div>').join('')+'</div>';
 const G=GUIDE[id];
 if(G)h+='<div class="gd">'+G.map(([ph,m,t,sr])=>{const term=Object.keys(GTERM).find(k=>m.includes(k));return '<div class="gr"><span class="ph">'+esc(ph)+'</span><div><b>'+esc(m)+'</b>'+tag(sr)+(t?'<p>'+esc(t)+'</p>':'')+(term?'<p class="gt">'+esc(term)+'：'+esc(GTERM[term])+'</p>':'')+'</div></div>'}).join('')+'</div>';
 return h+'</div>'}
function profPlay(id){cancelAnimationFrame(pRaf);const P=PROF[id],svg=$('pf');if(!P||!svg)return;const V=P.v[pv],pts=V.pts,sam=P.k==='sam';
 const W=640,Hh=260,X0=sam?70:40,X1=sam?530:570,base=Hh-46,maxA=Math.max(...pts.map(p=>p[1]))*1.6;
 const ay=a=>base-Math.log10(1+Math.max(0,a))/Math.log10(1+maxA)*(base-24),ax=f=>X0+f*(X1-X0);
 const at=f=>{let i=0;while(i<pts.length-2&&pts[i+1][0]<f)i++;const a=pts[i],b=pts[i+1],u=b[0]===a[0]?1:(f-a[0])/(b[0]-a[0]),e=u<.5?2*u*u:1-Math.pow(-2*u+2,2)/2;return [ax(f),ay(a[1]+(b[1]-a[1])*(a[1]>b[1]&&b[1]<20?u:e)),i]};
 const mk=t=>pts.findIndex(p=>p[3]===t),sI=mk('s'),wI=mk('w'),aI=mk('a'),cI=mk('c'),bI=mk('b');
 const ticks=[1,10,100,1000,10000].filter(t=>t<=maxA);
 let st='<defs><linearGradient id="pfsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffaf3"/><stop offset="1" stop-color="#f3e6d3"/></linearGradient></defs><rect width="'+W+'" height="'+base+'" fill="url(#pfsky)"/><rect y="'+base+'" width="'+W+'" height="'+(Hh-base)+'" fill="#c9d6dc"/><path d="M0,'+base+' H'+W+'" stroke="#7a95a3"/>';
 st+=ticks.map(t=>'<path d="M30,'+ay(t)+' H'+W+'" stroke="#e7d9c6" stroke-dasharray="2 4"/><text x="4" y="'+(ay(t)+4)+'" class="pt">'+(t>=1000?t/1000+' km':t+' m')+'</text>').join('');
 // key altitude labels from profile
 const seen=new Set();pts.forEach(p=>{if(p[1]>0&&!seen.has(p[1])&&p[1]!==8){seen.add(p[1]);st+='<text x="'+(ax(p[0])+4)+'" y="'+(ay(p[1])-6)+'" class="pa">'+(p[1]>=1000?(p[1]/1000).toFixed(1)+' km':p[1]+' m')+'</text>'}});
 const ship=(x,s)=>'<g transform="translate('+x+','+(base-2)+') scale('+s+')"><path d="M-26,0 H26 L22,8 H-22Z" fill="#2a1d14"/><path d="M-10,0 V-8 H8 V0 M0,-8 V-16" stroke="#2a1d14" stroke-width="3" fill="none"/></g>';
 const land='<path d="M'+(X1-20)+','+base+' L'+(X1-6)+','+(base-14)+' H'+(X1+40)+' V'+base+'Z" fill="#b39b7a"/><rect x="'+(X1-2)+'" y="'+(base-26)+'" width="18" height="12" fill="#6d5644"/>';
 if(sam){st+=ship(X0-30,1);if(P.low)st+='<g id="pfTgt"></g>';else st+='<g id="pfTgt"></g>'}
 else{st+=(P.air?'<g transform="translate('+(X0-14)+','+(ay(pts[0][1])+2)+')"><path d="M-14,0 L14,-2 L18,0 L14,2Z M-2,-1 L-8,-8 H-4 L4,-1Z" fill="#2a1d14"/></g>':ship(X0-6,.7))+(P.k==='land'?land:ship(X1+22,1))}
 // path ghost
 const path=[];for(let f=0;f<=1.0001;f+=.01)path.push(at(Math.min(f,1)).slice(0,2).map(v=>v.toFixed(1)).join(','));
 st+='<polyline points="'+path.join(' ')+'" fill="none" stroke="#b9a48c" stroke-dasharray="3 4"/><polyline id="pfTrail" fill="none" stroke="'+(sam?'#3f6585':'#b8562a')+'" stroke-width="2.4"/><g id="pfFx"></g><g id="pfM"></g>';
 svg.innerHTML=st;const trail=$('pf').querySelector('#pfTrail'),fx=$('pf').querySelector('#pfFx'),mg=$('pf').querySelector('#pfM'),cap=$('pfcap');
 const dur=matchMedia('(prefers-reduced-motion:reduce)').matches?1:6500,t0=performance.now(),done=[];
 const tgtPos=f=>{if(!sam)return null;const end=at(1);const tx=end[0]+(1-f)*60,ty=end[1]+(P.low?0:(1-f)*-10);return [tx,ty]};
 const step=now=>{const f=Math.min(1,(now-t0)/dur);let [x,y,i]=at(f);
  if(wI>=0&&i>=wI&&f<1)y+=Math.sin(f*90)*6;
  const [x2,y2]=at(Math.min(1,f+.01)),ang=Math.atan2(y2-y,x2-x)*180/Math.PI;
  const tr=[];for(let g=0;g<=f;g+=.01){const q=at(g);tr.push(q[0].toFixed(1)+','+(q[1]+(wI>=0&&q[2]>=wI?Math.sin(g*90)*6:0)).toFixed(1))}trail.setAttribute('points',tr.join(' '));
  let fxh='';const tp=tgtPos(f);
  if(tp){fxh+='<g transform="translate('+tp[0]+','+tp[1]+')">'+(P.low?'<path d="M-10,0 H8 L12,0 L8,1.5 H-10Z" fill="#b8562a"/>':'<path d="M-12,0 L12,-2 L16,0 L12,2Z M-2,-1 L-8,-8 H-4 L4,-1Z" fill="#b8562a"/>')+'</g>'}
  if(aI>=0&&i>=aI&&(sI<0||i<sI||P.k==='land')&&f<1)fxh+='<path d="M'+x+','+(y+4)+' V'+base+'" stroke="#3f6585" stroke-dasharray="1 3" opacity="'+(.4+.4*Math.sin(now/90))+'"/>';
  if(sI>=0&&i>=sI&&f<1){const ill=P.ill!=null;
   if(!sam&&ill){const sx0=X0-14,sy0=ay(pts[0][1]);fxh+='<path d="M'+sx0+','+sy0+' L'+(X1+22)+','+(base-8)+'" stroke="#d98a2b" stroke-width="2" opacity=".5"/><path d="M'+(X1+22)+','+(base-8)+' L'+x+','+y+'" stroke="#d98a2b" stroke-dasharray="3 3"/>'}
   else if(sam&&ill&&tp){fxh+='<path d="M'+(X0-30)+','+(base-18)+' L'+tp[0]+','+tp[1]+'" stroke="#d98a2b" stroke-width="2" opacity=".55"/><path d="M'+tp[0]+','+tp[1]+' L'+x+','+y+'" stroke="#d98a2b" stroke-dasharray="3 3"/>'}
   else{const tgt=sam?tp:[X1+22,base-6];const a2=Math.atan2(tgt[1]-y,tgt[0]-x),L=70,sp=.28;fxh+='<path d="M'+x+','+y+' L'+(x+L*Math.cos(a2-sp))+','+(y+L*Math.sin(a2-sp))+' L'+(x+L*Math.cos(a2+sp))+','+(y+L*Math.sin(a2+sp))+'Z" fill="#d98a2b" opacity="'+(.18+.1*Math.sin(now/120))+'"/>'}}
  if(cI>=0&&i>=cI&&f<1)fxh+='<path d="M'+(X0-30)+','+(base-18)+' L'+x+','+y+'" stroke="#3f6585" stroke-dasharray="5 3"/>'+(tp?'<path d="M'+(X0-30)+','+(base-18)+' L'+tp[0]+','+tp[1]+'" stroke="#3f6585" opacity=".35"/>':'');
  if(bI>=0&&i>=bI&&tp&&f<1)fxh+='<path d="M'+(X0-30)+','+(base-18)+' L'+(tp[0]+20)+','+(tp[1]-(tp[1]-base)*.05)+'" stroke="#3f6585" stroke-width="7" opacity=".12"/>';
  if(f>=1){fxh+='<circle cx="'+x+'" cy="'+y+'" r="'+(14+((now-t0-dur)/40))+'" fill="#f0a04b" opacity="'+Math.max(0,1-(now-t0-dur)/700)+'"/>'}
  fx.innerHTML=fxh;
  mg.innerHTML=f<1?'<g transform="translate('+x+','+y+') rotate('+ang+') scale(1.6)"><path d="M-9,-1.6 H6 Q10,0 6,1.6 H-9Z M-9,-1.6 l-2,-3 h3 l2,3Z M-9,1.6 l-2,3 h3 l2,-3Z" fill="'+(sam?'#3f6585':'#b8562a')+'"/></g>':'';
  const lab=pts[i][2]||(i>0?pts[i-1][2]:'');if(lab&&!done.includes(i)){done.push(i);cap.innerHTML='<b>'+(done.length)+'</b> '+esc(lab)}
  if(f<1||now-t0<dur+700)pRaf=requestAnimationFrame(step);else cap.innerHTML='<b>✓</b> '+esc(pts[pts.length-1][2])};
 pRaf=requestAnimationFrame(step)}
// compare
function tray(){
 $('tray').classList.toggle('show',pins.length>0);
 $('tray').innerHTML=pins.map(k=>'<span class="pin">'+esc(shortName(k))+'<button data-unpin="'+k+'" aria-label="移除">✕</button></span>').join('')+(pins.length>1?'<button class="go" id="cmpGo">並排比較 '+pins.length+'</button>':'<span style="font-size:13px;color:var(--mut)">再選一項來比較</span>');
}
function compare(){
 const ks=pins,cols='minmax(6em,9em) '+ks.map(()=>'minmax(0,1fr)').join(' ');
 const labels=[];ks.forEach(k=>(E[k].st||[]).forEach(s=>{const key=s[0]+'|'+s[2];if(!labels.includes(key))labels.push(key)}));
 let h='<div class="cmph" style="grid-template-columns:'+cols+'"><span></span>'+ks.map(k=>'<div><button class="tile" data-e="'+k+'" style="width:100%"><span class="row">'+sil(k,48,24)+'<b>'+esc(E[k].zh)+'</b></span><small>'+esc(typeOf(k))+'</small></button>'+flags(E[k].cc,12,4)+'</div>').join('')+'</div>';
 h+=labels.map(key=>{const [lb,u]=key.split('|'),vals=ks.map(k=>{const s=(E[k].st||[]).find(x=>x[0]===lb&&x[2]===u);return s?s[1]:null}),mx=Math.max(...vals.filter(v=>v!=null));
  return '<div class="cr" style="grid-template-columns:'+cols+'"><span class="lb">'+esc(lb)+' · '+esc(u)+'</span>'+vals.map(v=>'<div class="cb">'+(v==null?'<span style="color:var(--mut)">—</span>':'<span>'+fmt(v)+'</span><div class="trk"><i class="fill" data-w="'+(v/mx*100).toFixed(1)+'"></i></div>')+'</div>').join('')+'</div>'}).join('');
 if(!labels.length)h+='<p class="vs">這幾項沒有共同的數字參數。</p>';
 $('cmpBody').innerHTML=h;$('cmpOv').classList.add('show');
 requestAnimationFrame(()=>requestAnimationFrame(()=>$('cmpBody').querySelectorAll('.fill').forEach(f=>f.style.width=f.dataset.w+'%')));
}
$('vsOv').addEventListener('click',e=>{if(e.target===$('vsOv'))vsClose()});
$('mkOv').addEventListener('click',e=>{if(e.target===$('mkOv'))mkClose();const tb=e.target.closest('[data-mkt]');if(tb){mkTab=tb.dataset.mkt;mkDraw();return}const sb=e.target.closest('.osvc [data-svc]');if(sb){e.stopPropagation();mkSvc=[sb.dataset.org,sb.dataset.svc];mkDraw()}});
$('rkOv').addEventListener('click',e=>{if(e.target===$('rkOv'))rankClose()});
$('cmpX').addEventListener('click',()=>$('cmpOv').classList.remove('show'));
$('cmpOv').addEventListener('click',e=>{if(e.target===$('cmpOv'))$('cmpOv').classList.remove('show')});
function back(){if(hist.length>1){hist.pop();open(hist[hist.length-1],false)}}
// clicks
document.addEventListener('click',e=>{
 const t=e.target;
 if(t.closest('#back')){back();return}
 if(t.closest('#pin')){pins=pins.includes(cur)?pins.filter(k=>k!==cur):[...pins,cur].slice(-3);tray();render();return}
 const up=t.closest('[data-unpin]');if(up){pins=pins.filter(k=>k!==up.dataset.unpin);tray();render();return}
 if(t.closest('#cmpGo')){compare();return}
 const pvb=t.closest('[data-pv]');if(pvb){pv=+pvb.dataset.pv;render();return}
 if(t.closest('#pfPlay')){profPlay(cur);return}
 const fh=t.closest('[data-fold]');if(fh){const k=fh.dataset.fold;folded.has(k)?folded.delete(k):folded.add(k);fh.parentElement.classList.toggle('fold',folded.has(k));fh.setAttribute('aria-expanded',!folded.has(k));return}
 if(t.closest('#foldAll')){const ks=[...$('panel').querySelectorAll('[data-fold]')].map(x=>x.dataset.fold);const all=ks.every(k=>folded.has(k));ks.forEach(k=>all?folded.delete(k):folded.add(k));fold($('panel'));return}
 const sb=t.closest('[data-sim]');if(sb){simOpen(sb.dataset.sim);return}
 if(t.closest('#simX')){simClose();return}
 if(t.closest('#simPlay')){simPlay();return}
 const lb=t.closest('[data-lv]');if(lb){lv=+lb.dataset.lv;if(lb.closest('#vsOv'))vsOpen(vsId);render();if(lb.closest('#rkOv'))rankOpen(rkId,rkKey);return}
 if(t.closest('#rkX')){rankClose();return}
 const ra=t.closest('[data-rkall]');if(ra){rkAll=!rkAll;ra.closest('#rkOv')?rankOpen(rkId,rkKey,true):vsOpen(vsId,true);return}
 if(t.closest('.si'))return;
 const rr=t.closest('[data-rank]');if(rr){rankOpen(cur,rr.dataset.rank);return}
 const ar=t.closest('[data-addrole]');if(ar){vsClose();onAdd({category:E[ar.dataset.addrole].cat,role:E[ar.dataset.addrole].rec.role});return}
 const mb=t.closest('[data-mk]');if(mb){vsClose(true);mkOpen(mb.dataset.mk,mb.closest('#panel,#rec')?cur:null);return}
 if(t.closest('#mkX')){mkClose();return}
 const mn=t.closest('[data-mknew]');if(mn){const p=MK.all[mkId].products[+mn.dataset.mknew];mkClose();onAdd({zh:p.zh,en:p.en,category:p.category,role:p.role});return}
 const vb=t.closest('[data-vs]');if(vb){vsOpen(vb.dataset.vs);return}
 if(t.closest('#vsX')){vsClose();return}
 const ve=t.closest('[data-vera]');if(ve){vsEra=ve.dataset.vera;vsOpen(vsId);return}
 const vk=t.closest('[data-vkey]');if(vk){vsKey=vk.dataset.vkey;vsOpen(vsId);return}
 if(t.closest('[data-scroll]')){scrollTo({top:0,behavior:'smooth'});return}
 const cr=t.closest('[data-crumb]');if(cr){hist=hist.slice(0,+cr.dataset.crumb+1);open(cr.dataset.e,false);return}
 const nd=t.closest('.nd');if(nd){vsel=+nd.dataset.v===vsel?null:+nd.dataset.v;render();return}
 const f=t.closest('[data-f]');if(f){setFlight(f.dataset.f);return}
 const h=t.closest('[data-h]');if(h){open(HS2E[h.dataset.h]);return}
 const ch=t.closest('[data-coh]');if(ch){coh=ch.dataset.coh;render();if(ch.closest('#rkOv'))rankOpen(rkId,rkKey);return}
 if(t.closest('#to3d')){cut=!cut;stage();return}
 if(t.closest('[data-org]'))return;   // main.js opens the country
 const en=t.closest('[data-e]');if(en){if(t.closest('#palOv'))palHide();if(t.closest('#cmpOv'))$('cmpOv').classList.remove('show');if(t.closest('#rkOv'))rankClose();if(t.closest('#vsOv'))vsClose(true);if(t.closest('#mkOv'))mkClose(true);if(t.closest('#simOv'))simClose(true);fromPanel=!!t.closest('#panel');open(en.dataset.e);fromPanel=false;return}
});
document.addEventListener('keydown',e=>{const g=e.target.closest&&e.target.closest('[data-h],.nd');if(g&&(e.key==='Enter'||e.key===' ')){e.preventDefault();g.click?g.click():g.dispatchEvent(new MouseEvent('click',{bubbles:true}))}});
// hover link hotspot <-> part
$('ship').addEventListener('mouseover',e=>{const h=e.target.closest('[data-h]');$('ship').querySelectorAll('.zone.hov').forEach(p=>p.classList.remove('hov'));if(h)$('ship').querySelectorAll('.zone[data-c="'+h.dataset.h+'"]').forEach(p=>p.classList.add('hov'))});
$('ship').addEventListener('click',e=>{const p=e.target.closest('.zone[data-c]');if(p&&HS2E[p.dataset.c])open(HS2E[p.dataset.c])});
const srcList=()=>{$('srcs').innerHTML=Object.keys(SRC).filter(k=>SRC[k][2]).map(k=>'<li>'+tag(k)+' <a href="'+SRC[k][2]+'">'+esc(SRC[k][1])+'</a></li>').join('')};
$('srcs').closest('details').addEventListener('toggle',srcList,{once:true});
addEventListener('hashchange',()=>{const h=location.hash.slice(1);if(/^sim-/.test(h)){simFromHash(h);return}if(/^maker-/.test(h)){mkOpen(h.slice(6));return}mkClose(true);if(/^org(-|$)|^quiz$/.test(h))return;const k=rid(h);if(!k)return;if(/^vs-/.test(h)){if(k!==cur)open(k);vsOpen(k);return}vsClose(true);if(k!==cur)open(k)});

const start=d=>{const hk=location.hash.slice(1);if(d&&F[d.fl])fl=d.fl;if(d&&Array.isArray(d.pins))pins=d.pins.filter(k=>E[k]);if(d&&d.coh==='era')coh='era';if(d&&Array.isArray(d.folded))d.folded.forEach(k=>folded.add(k));const c=rid(hk.replace(/^add$/,''))||(d&&E[d.cur]?d.cur:'burke');gauges();timeline();ops();tray();open(c);if(/^vs-/.test(hk))vsOpen(c);if(/^sim-/.test(hk))simFromHash(hk);if(/^maker-/.test(hk))mkOpen(hk.slice(6))};
const snapshot=()=>({fl,cur,pins,coh,folded:[...folded]});
/** Shut whatever is open over the page, before the page itself changes. */
const leave=()=>{vsClose(true);rankClose();mkClose(true);simClose(true);$('cmpOv').classList.remove('show');palHide()};
return {start,open,leave,reindex,refresh:()=>render(true),snapshot,flag,flagBtn,pic,ico,shortName,tag,mkHtml,mkOpen,mkClose,mkCards,mkName,setOrg};
}
