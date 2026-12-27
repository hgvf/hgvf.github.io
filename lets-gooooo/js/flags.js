// flags.js — simplified 30×20 SVG flags (Windows has no flag emoji). A country without one shows its ISO code.
import { esc, country, ROOT } from './store.js';
import { more } from './flags-more.js';
export const FLG=(()=>{
 const R=(x,y,w,h,c)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'"/>';
 const H=cs=>{const t=cs.reduce((a,c)=>a+(Array.isArray(c)?c[1]:1),0);let y=0;return cs.map(c=>{const [col,n]=Array.isArray(c)?c:[c,1],h=20*n/t,r=R(0,y,30,h+.05,col);y+=h;return r}).join('')};
 const V=cs=>{const t=cs.reduce((a,c)=>a+(Array.isArray(c)?c[1]:1),0);let x=0;return cs.map(c=>{const [col,n]=Array.isArray(c)?c:[c,1],w=30*n/t,r=R(x,0,w+.05,20,col);x+=w;return r}).join('')};
 const N=(bg,c1,c2)=>R(0,0,30,20,bg)+R(8,0,6,20,c1)+R(0,7,30,6,c1)+(c2?R(9.5,0,3,20,c2)+R(0,8.5,30,3,c2):'');
 const S=(cx,cy,r,c)=>{let p='';for(let i=0;i<10;i++){const a=-Math.PI/2+i*Math.PI/5,rr=i%2?r*.4:r;p+=(i?'L':'M')+(cx+rr*Math.cos(a)).toFixed(2)+','+(cy+rr*Math.sin(a)).toFixed(2)}return '<path d="'+p+'Z" fill="'+c+'"/>'};
 const UJ=(w,h)=>'<g><rect width="'+w+'" height="'+h+'" fill="#012169"/><path d="M0,0L'+w+','+h+'M'+w+',0L0,'+h+'" stroke="#fff" stroke-width="'+h*.2+'"/><path d="M0,0L'+w+','+h+'M'+w+',0L0,'+h+'" stroke="#C8102E" stroke-width="'+h*.07+'"/><path d="M'+w/2+',0V'+h+'M0,'+h/2+'H'+w+'" stroke="#fff" stroke-width="'+h*.33+'"/><path d="M'+w/2+',0V'+h+'M0,'+h/2+'H'+w+'" stroke="#C8102E" stroke-width="'+h*.2+'"/></g>';
 const Cres=(cx,cy,r,bg,c)=>'<circle cx="'+cx+'" cy="'+cy+'" r="'+r+'" fill="'+c+'"/><circle cx="'+(cx+r*.3)+'" cy="'+cy+'" r="'+r*.8+'" fill="'+bg+'"/>';
 const D={
  US:(()=>{let s='';for(let i=0;i<13;i++)s+=R(0,i*20/13,30,20/13+.05,i%2?'#fff':'#B22234');s+=R(0,0,12,20*7/13,'#3C3B6E');for(let r=0;r<4;r++)for(let c=0;c<5;c++)s+='<circle cx="'+(1.4+c*2.3)+'" cy="'+(1.4+r*2.3)+'" r=".45" fill="#fff"/>';return s})(),
  JP:R(0,0,30,20,'#fff')+'<circle cx="15" cy="10" r="6" fill="#BC002D"/>',
  KR:R(0,0,30,20,'#fff')+'<path d="M10,10a5,5 0 0 1 10,0z" fill="#CD2E3A"/><path d="M10,10a5,5 0 0 0 10,0z" fill="#0047A0"/><circle cx="12.5" cy="10" r="2.5" fill="#CD2E3A"/><circle cx="17.5" cy="10" r="2.5" fill="#0047A0"/>'+[[4,3],[26,3],[4,17],[26,17]].map(([x,y])=>'<g transform="rotate('+(x<15==y<10?-34:34)+' '+x+' '+y+')">'+R(x-2.5,y-1.6,5,.7,'#000')+R(x-2.5,y-.35,5,.7,'#000')+R(x-2.5,y+.9,5,.7,'#000')+'</g>').join(''),
  ES:H(['#AA151B',['#F1BF00',2],'#AA151B'])+R(7,8,3,4,'#AA151B'),
  AU:R(0,0,30,20,'#012169')+UJ(15,10)+S(7.5,15.5,2.4,'#fff')+S(23,5,1.2,'#fff')+S(20,10,1.2,'#fff')+S(26,9,1.2,'#fff')+S(23,16.5,1.2,'#fff'),
  NZ:R(0,0,30,20,'#012169')+UJ(15,10)+S(23,5,1.4,'#C8102E')+S(20,10,1.4,'#C8102E')+S(26,9,1.4,'#C8102E')+S(23,16,1.4,'#C8102E'),
  NO:N('#BA0C2F','#fff','#00205B'),DK:N('#C8102E','#fff'),FI:N('#fff','#002F6C'),SE:N('#006AA7','#FECC00'),
  DE:H(['#000','#DD0000','#FFCE00']),GB:UJ(30,20),
  GR:(()=>{let s='';for(let i=0;i<9;i++)s+=R(0,i*20/9,30,20/9+.05,i%2?'#fff':'#0D5EAF');return s+R(0,0,11.1,11.1,'#0D5EAF')+R(4.44,0,2.22,11.1,'#fff')+R(0,4.44,11.1,2.22,'#fff')})(),
  TR:R(0,0,30,20,'#E30A17')+Cres(11,10,5,'#E30A17','#fff')+S(17,10,2.2,'#fff'),
  TH:H(['#A51931','#F4F5F8',['#2D2A4A',2],'#F4F5F8','#A51931']),
  TW:R(0,0,30,20,'#FE0000')+R(0,0,15,10,'#000095')+S(7.5,5,3.4,'#fff')+'<circle cx="7.5" cy="5" r="1.9" fill="#000095"/><circle cx="7.5" cy="5" r="1.5" fill="#fff"/>',
  CA:V(['#D80621',['#fff',2],'#D80621'])+'<path d="M15,4l1.2,2.4l1.6-.6l-.5,3l2-1.4l.4,1.2l1.8-.2l-.8,2l.8.6l-3.4,2.4l.3,1.4l-3-.5v2.7h-.8v-2.7l-3,.5l.3-1.4l-3.4-2.4l.8-.6l-.8-2l1.8.2l.4-1.2l2,1.4l-.5-3l1.6.6z" fill="#D80621"/>',
  FR:V(['#002395','#fff','#ED2939']),IT:V(['#009246','#fff','#CE2B37']),
  IN:H(['#FF9933','#fff','#138808'])+'<circle cx="15" cy="10" r="2.6" fill="none" stroke="#000080" stroke-width=".7"/><circle cx="15" cy="10" r=".6" fill="#000080"/>',
  SG:H(['#EF3340','#fff'])+Cres(6,5,3,'#EF3340','#fff')+[[9.5,3],[8.4,4.6],[10.6,4.6],[8.8,6.5],[10.2,6.5]].map(([x,y])=>S(x,y,.6,'#fff')).join(''),
  CL:H(['#fff','#D52B1E'])+R(0,0,10,10,'#0039A6')+S(5,5,2.6,'#fff'),
  PK:R(0,0,30,20,'#01411C')+R(0,0,7.5,20,'#fff')+'<g transform="rotate(-40 19 10)">'+Cres(19,10,5,'#01411C','#fff')+'</g>'+S(21.5,7.5,1.6,'#fff'),
  MX:V(['#006847','#fff','#CE1126'])+'<circle cx="15" cy="10" r="2.4" fill="#8C5A2B" opacity=".8"/>',
  QA:R(0,0,30,20,'#8A1538')+'<path d="M0,0H8'+Array.from({length:9},(_,i)=>'L11,'+(i*20/9+20/18).toFixed(2)+'L8,'+((i+1)*20/9).toFixed(2)).join('')+'H0Z" fill="#fff"/>',
  SA:R(0,0,30,20,'#006C35')+R(8,6,14,1.2,'#fff')+R(9,8.2,12,.8,'#fff')+R(8,12.5,14,.9,'#fff')+R(21,12,1.5,1.8,'#fff'),
  AE:H(['#00732F','#fff','#000'])+R(0,0,8,20,'#FF0000'),
  NL:H(['#AE1C28','#fff','#21468B']),RU:H(['#fff','#0039A6','#D52B1E']),
  AR:H(['#74ACDF','#fff','#74ACDF'])+'<circle cx="15" cy="10" r="2.2" fill="#F6B40E"/>',
  NG:V(['#008751','#fff','#008751']),BE:V(['#000','#FDDA24','#EF3340']),PE:V(['#D91023','#fff','#D91023']),
  PT:V([['#046A38',2],['#DA291C',3]])+'<circle cx="12" cy="10" r="3.6" fill="#FFE900"/><rect x="10.4" y="8" width="3.2" height="4" rx="1" fill="#DA291C"/><rect x="11.1" y="8.8" width="1.8" height="2.4" fill="#fff"/>',
  CN:R(0,0,30,20,'#EE1C25')+S(5,5,3,'#FFFF00')+S(10,2,1,'#FFFF00')+S(12,4,1,'#FFFF00')+S(12,7,1,'#FFFF00')+S(10,9,1,'#FFFF00'),
  IL:R(0,0,30,20,'#fff')+R(0,2,30,2.6,'#0038B8')+R(0,15.4,30,2.6,'#0038B8')+'<path d="M15,6.4L18.3,12.2H11.7ZM15,13.6L11.7,7.8H18.3Z" fill="none" stroke="#0038B8" stroke-width=".9"/>',
  BR:R(0,0,30,20,'#009C3B')+'<path d="M15,2.4L27.4,10L15,17.6L2.6,10Z" fill="#FEDF00"/><circle cx="15" cy="10" r="4.6" fill="#002776"/><path d="M10.6,9.2Q15,8 19.4,11.4" stroke="#fff" stroke-width=".7" fill="none"/>',
  PL:H(['#fff','#DC143C']),RO:V(['#002B7F','#FCD116','#CE1126']),
  EG:H(['#CE1126','#fff','#000'])+'<path d="M15,7.4l2.6,1v2.6l-1.4-.6v1.8h-2.4v-1.8l-1.4.6V8.4z" fill="#C09300"/>',
  BH:R(0,0,30,20,'#DA291C')+'<path d="M0,0H8'+Array.from({length:5},(_,i)=>'L12,'+(i*4+2)+'L8,'+(i*4+4)).join('')+'H0Z" fill="#fff"/>',
  ZA:R(0,0,30,10,'#E03C31')+R(0,10,30,10,'#001489')+'<path d="M0,0L12.5,10L0,20M12.5,10H30" fill="none" stroke="#fff" stroke-width="6.6"/><path d="M0,3L8.7,10L0,17Z" fill="#000" stroke="#FFB81C" stroke-width="1.6"/><path d="M0,0L12.5,10L0,20M12.5,10H30" fill="none" stroke="#007749" stroke-width="4"/>',
  IR:H(['#239F40','#fff','#DA0000'])+'<circle cx="15" cy="10" r="1.8" fill="none" stroke="#DA0000" stroke-width=".6"/>',
  ID:H(['#CE1126','#fff']),UA:H(['#0057B7','#FFD700']),BG:H(['#fff','#00966E','#D62612']),
  JO:H(['#000','#fff','#007A3D'])+'<path d="M0,0L15,10L0,20Z" fill="#CE1126"/>'+S(5,10,1.6,'#fff'),
  OM:H(['#fff','#DB161B','#008000'])+R(0,0,8,20,'#DB161B')+'<path d="M2.6,2l3,3.4M5.6,2l-3,3.4" stroke="#fff" stroke-width=".8"/>',
  MA:R(0,0,30,20,'#C1272D')+'<path d="M15,5.2L17.9,14.1L10.3,8.6H19.7L12.1,14.1Z" fill="none" stroke="#006233" stroke-width="1"/>',
  IQ:H(['#CE1126','#fff','#000'])+R(9,9,3,2,'#007A3D')+R(13.5,9,3,2,'#007A3D')+R(18,9,3,2,'#007A3D'),
  VE:H(['#FFCC00','#00247D','#CF142B'])+[[9.5,11.6],[11.2,10],[13.6,9],[16.4,9],[18.8,10],[20.5,11.6]].map(([x,y])=>S(x,y,.9,'#fff')).join(''),
  SK:H(['#fff','#0B4EA2','#EE1C25'])+'<path d="M5,5h8v5q0,4-4,6q-4-2-4-6z" fill="#EE1C25" stroke="#fff" stroke-width=".8"/><path d="M9,6.6v6.6M7.2,8.4h3.6M6.6,10.4h4.8" stroke="#fff" stroke-width=".9"/>',
  SY:H(['#007A3D','#fff','#000'])+S(9,10,1.9,'#CE1126')+S(15,10,1.9,'#CE1126')+S(21,10,1.9,'#CE1126'),
  LY:H(['#E70013',['#000',2],'#239E46'])+Cres(14,10,2.8,'#000','#fff')+S(17.4,10,1.2,'#fff'),
  HU:H(['#CE2939','#fff','#477050']),LT:H(['#FDB913','#006A44','#C1272D']),EE:H(['#0072CE','#000','#fff']),LV:H([['#9E3039',2],'#fff',['#9E3039',2]]),
  CZ:H(['#fff','#D7141A'])+'<path d="M0,0L15,10L0,20Z" fill="#11457E"/>',
  HR:H(['#FF0000','#fff','#171796'])+R(12,6,6,7,'#fff')+R(12,6,2,2.3,'#FF0000')+R(16,6,2,2.3,'#FF0000')+R(14,8.3,2,2.4,'#FF0000')+R(12,10.7,2,2.3,'#FF0000')+R(16,10.7,2,2.3,'#FF0000'),
  BY:H([['#CE1720',2],'#007C30'])+R(0,0,3.3,20,'#fff')+R(1.2,1,.9,18,'#CE1720'),
  AZ:H(['#0092BC','#E4002B','#00AF66'])+Cres(14.4,10,2.5,'#E4002B','#fff')+S(17.6,10,1.2,'#fff'),
  DZ:V(['#006633','#fff'])+Cres(15,10,4.4,'#fff','#D21034')+S(17.4,10,2,'#D21034'),
  VN:R(0,0,30,20,'#DA251D')+S(15,10,5.4,'#FFFF00'),
  KP:H([['#024FA2',3],'#fff',['#ED1C27',11],'#fff',['#024FA2',3]])+'<circle cx="10" cy="10" r="4" fill="#fff"/>'+S(10,10,3.8,'#ED1C27'),
  CU:H(['#002A8F','#fff','#002A8F','#fff','#002A8F'])+'<path d="M0,0L16,10L0,20Z" fill="#CB1515"/>'+S(5.6,10,2.8,'#fff'),
  KW:H(['#007A3D','#fff','#CE1126'])+'<path d="M0,0L7.5,6.67V13.33L0,20Z" fill="#000"/>',
  LB:H(['#ED1C24',['#fff',2],'#ED1C24'])+'<path d="M15,5.6l3.8,5h-1.8l2.4,2.6h-3.6v1.4h-1.6v-1.4h-3.6l2.4-2.6h-1.8z" fill="#00A651"/>',
  AM:H(['#D90012','#0033A0','#F2A800']),AT:H(['#ED2939','#fff','#ED2939']),
  CH:R(0,0,30,20,'#D52B1E')+R(13,4,4,12,'#fff')+R(9,8,12,4,'#fff'),
  SU:R(0,0,30,20,'#CC0000')+S(6.5,3.2,1.4,'#FFD700')+'<path d="M8.6,5.6a3,3 0 1 1-4.2,4.2M4.2,10.2l1-1M5,6.6l3.8,3.8" fill="none" stroke="#FFD700" stroke-width="1"/>',
  YU:H(['#003893','#fff','#DE0000'])+S(15,10,5.4,'#FCD115')+S(15,10,4.6,'#DE0000'),RS:H(['#C6363C','#0C4076','#fff'])+'<path d="M8.4,5h4.4v5q0,3-2.2,4.4q-2.2-1.4-2.2-4.4z" fill="#C6363C" stroke="#fff" stroke-width=".7"/>'+R(10.2,6.6,.8,5,'#fff')+R(8.9,8.3,3.4,.8,'#fff'),
  YE:H(['#CE1126','#fff','#000']),
  LK:R(0,0,30,20,'#FFBE29')+R(1.4,1.4,4,17.2,'#00534E')+R(5.4,1.4,4,17.2,'#EB7400')+R(11,1.4,17.6,17.2,'#8D153A')+'<path d="M14.6,14.4v-4l1.6-2.6l2-.6l1,1.4h3.6l1.6-2l.8,1.2l-1.2,2v4.6h-1.6v-3h-4v3z" fill="#FFBE29"/>'
 };return Object.assign(D,more({R,H,V,N,S,UJ,Cres,D}))})();
export const flag = (c, h = 14) => FLG[c] ? `<svg class="flag" width="${h * 1.5}" height="${h}" viewBox="0 0 30 20" role="img" aria-label="${esc(country(c))}">${FLG[c]}</svg>` : `<span class="cc">${esc(c)}</span>`;
/** Outside the weapons page: a flag that opens 「國家與單位」 at that country. */
export const flagLink = (c, h) => `<a class="fla" href="${ROOT}weapons/index.html#org-${c === 'VD' ? 'VN' : c}" title="看${esc(country(c))}的武器">${flag(c, h)}</a>`;
