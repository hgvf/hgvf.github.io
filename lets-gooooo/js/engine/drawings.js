// drawings.js — built-in line drawings. Any of them can be replaced by a file in art/ (docs/ART_GUIDE.md).
const HL='var(--ink)',HF='var(--card2)';
const poly=(pts,f,st)=>`<polygon points="${pts}" fill="${f||HF}" stroke="${st||HL}" stroke-width="1.3" stroke-linejoin="round"/>`;
const rr=(x,y,w,h,f)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="2" fill="${f||HF}" stroke="${HL}" stroke-width="1.2"/>`;
const ln=(x1,y1,x2,y2,w)=>`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${HL}" stroke-width="${w||1.6}" stroke-linecap="round"/>`;
const sea=`<path d="M0 101 ${Array.from({length:20},(_,i)=>`Q${i*20+10} ${i%2?98:104} ${i*20+20} 101`).join(' ')}" fill="none" stroke="var(--b)" opacity=".35"/>`;
const hull=(bowY=72)=>poly(`20,80 360,${bowY+2} 384,${bowY} 366,100 36,100 22,94`);
const dome=(x,y,r)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="var(--card)" stroke="${HL}" stroke-width="1.2"/>`;
/** Platform drawings for unit cards. Side views are 400×112, top views 400×130. */
export const DRAW = {
 type42:{v:'側視',svg:()=>sea+hull()+rr(70,58,52,22)+poly('132,79 132,52 250,52 250,79')+poly('240,52 244,42 282,42 290,77 250,77')+poly('182,52 206,52 212,32 192,32','var(--mut)')+ln(232,52,232,18,2)+`<rect x="212" y="8" width="40" height="11" fill="none" stroke="${HL}" stroke-width="1.6"/>`+ln(150,52,150,30)+rr(142,26,16,4)+ln(270,42,270,34)+dome(270,30,6)+ln(98,58,98,50)+dome(98,45,6)+rr(296,70,16,6)+ln(300,70,310,62,2.4)+poly('330,73 333,64 348,64 351,72')+ln(348,66,366,64,2)},
 type22:{v:'側視',svg:()=>sea+hull(70)+rr(66,56,60,24)+poly('134,79 134,50 262,50 262,79')+poly('250,50 254,40 292,40 300,76 262,76')+poly('184,50 210,50 214,30 194,30','var(--mut)')+ln(240,50,240,18,2)+rr(228,14,24,6)+ln(160,50,160,26)+rr(152,22,16,5)+rr(296,66,18,8)+rr(80,48,16,8)+rr(326,66,28,6)+rr(326,60,28,6)},
 county:{v:'側視',svg:()=>sea+hull(70)+rr(26,66,30,12)+ln(32,66,48,58,2.4)+ln(38,66,54,58,2.4)+poly('70,79 70,54 250,54 250,79')+poly('240,54 244,42 286,42 292,76 250,76')+poly('120,54 140,54 144,34 124,34','var(--mut)')+poly('178,54 198,54 202,34 182,34','var(--mut)')+ln(230,54,230,16,2)+rr(216,12,28,6)+rr(290,66,26,8)+poly('326,73 329,62 350,62 354,72')+ln(350,64,370,61,2)+ln(350,68,370,66,2)},
 type21:{v:'側視',svg:()=>sea+hull(70)+rr(62,58,56,22)+poly('126,79 126,52 250,52 250,79')+poly('240,52 244,42 280,42 288,76 250,76')+poly('170,52 200,52 204,32 176,32','var(--mut)')+ln(225,52,225,20,2)+rr(214,16,22,5)+rr(296,66,26,8)+poly('334,73 337,64 352,64 355,72')+ln(352,66,370,64,2)+rr(80,50,14,8)},
 rothesay:{v:'側視',svg:()=>sea+hull(70)+rr(70,70,24,8)+poly('110,79 110,54 240,54 240,79')+poly('230,54 234,44 270,44 276,76 240,76')+poly('150,54 176,54 180,34 156,34','var(--mut)')+ln(210,54,210,20,2)+rr(198,16,24,5)+rr(120,48,14,6)+poly('316,73 320,62 340,62 344,72')+ln(340,64,360,61,2)+ln(340,68,360,66,2)},
 hermes:{v:'側視',svg:()=>sea+poly('16,82 352,82 384,60 370,100 30,100 18,94')+poly('16,74 350,74 382,56 352,82 16,82','var(--card)')+poly('210,74 210,40 262,40 266,74')+ln(236,40,236,14,2)+rr(226,10,20,5)+`${[60,100,140,300].map(x=>`<path d="M${x} 70l10 -3 8 0 4 3z" fill="var(--b)"/>`).join('')}`},
 invincible:{v:'側視',svg:()=>sea+poly('16,82 352,82 384,64 370,100 30,100 18,94')+poly('16,74 330,74 362,60 352,82 16,82','var(--card)')+poly('180,74 180,40 252,40 256,74')+poly('200,40 222,40 226,22 204,22','var(--mut)')+ln(240,40,240,14,2)+rr(230,10,20,5)+rr(318,66,18,8)+`${[60,100,140].map(x=>`<path d="M${x} 70l10 -3 8 0 4 3z" fill="var(--b)"/>`).join('')}`},
 superetendard:{v:'俯視',svg:()=>poly('60,59 330,58 372,65 330,72 60,71')+poly('235,62 150,12 128,12 175,62')+poly('235,68 150,118 128,118 175,68')+poly('86,62 52,36 40,36 58,62')+poly('86,68 52,94 40,94 58,68')+`<rect x="160" y="28" width="58" height="9" rx="4.5" fill="var(--hit)" opacity=".85"/><rect x="164" y="92" width="50" height="11" rx="5.5" fill="var(--mut)" opacity=".6"/>`},
 seaharrier:{v:'俯視',svg:()=>poly('70,60 320,59 360,65 320,71 70,70')+poly('230,62 170,20 152,20 186,62')+poly('230,68 170,110 152,110 186,68')+poly('96,62 66,40 56,40 74,62')+poly('96,68 66,90 56,90 74,68')+`<rect x="150" y="22" width="30" height="5" rx="2.5" fill="var(--b)"/><rect x="150" y="103" width="30" height="5" rx="2.5" fill="var(--b)"/>`},
 fighter:{v:'俯視',svg:()=>poly('52,57 250,56 318,58 368,65 318,72 250,74 52,73')+poly('262,57 226,46 178,8 150,8 146,57')+poly('262,73 226,84 178,122 150,122 146,73')+poly('98,57 66,34 48,34 56,57')+poly('98,73 66,96 48,96 56,73')+`<ellipse cx="290" cy="65" rx="24" ry="4.6" fill="var(--card)" stroke="${HL}"/>`+ln(60,65,130,65)},
 neptune:{v:'俯視',svg:()=>poly('40,61 340,60 368,65 340,70 40,69')+poly('230,61 230,6 214,6 206,61')+poly('230,69 230,124 214,124 206,69')+rr(226,32,40,10)+rr(226,88,40,10)+poly('70,62 46,38 38,38 50,62')+poly('70,68 46,92 38,92 50,68')+`<ellipse cx="200" cy="65" rx="16" ry="7" fill="var(--card)" stroke="${HL}"/>`},
 kc130h:{v:'俯視',svg:()=>poly('40,58 330,57 364,65 330,73 40,72')+poly('232,60 228,4 210,4 196,60')+poly('232,70 228,126 210,126 196,70')+rr(226,20,30,7)+rr(226,38,30,7)+rr(226,85,30,7)+rr(226,103,30,7)+poly('70,60 46,36 36,36 50,60')+poly('70,70 46,94 36,94 50,70')+`<rect x="200" y="8" width="22" height="6" rx="3" fill="var(--a)"/><rect x="200" y="116" width="22" height="6" rx="3" fill="var(--a)"/>`},
 bizjet:{v:'俯視',svg:()=>poly('50,58 330,57 366,65 330,73 50,72')+poly('232,60 176,10 158,10 176,60')+poly('232,70 176,120 158,120 176,70')+rr(146,4,52,8)+rr(146,118,52,8)+rr(104,42,48,13)+rr(104,75,48,13)+poly('66,60 40,30 28,30 44,60')+poly('66,70 40,100 28,100 44,70')},
 delta:{v:'俯視',svg:()=>poly('46,59 320,58 376,65 320,72 46,71')+poly('250,60 92,8 74,8 78,60')+poly('250,70 92,122 74,122 78,70')+poly('262,56 244,50 224,50 224,58')+poly('262,74 244,80 224,80 224,72')},
 am39:{v:'側視剖面',svg:()=>`<rect x="40" y="56" width="300" height="20" rx="10" fill="${HF}" stroke="${HL}"/><path d="M340 56 Q380 66 340 76Z" fill="${HF}" stroke="${HL}"/>`+[[300,'尋標頭'],[240,'導引'],[170,'彈頭 165 kg'],[80,'火箭發動機']].map(([x,l],i)=>`<line x1="${x-30}" y1="56" x2="${x-30}" y2="76" stroke="${HL}" stroke-dasharray="2 2"/><text x="${x+5}" y="${i%2?96:46}" font-size="11" text-anchor="middle" fill="var(--mut)">${l}</text>`).join('')+poly('70,56 54,34 44,34 50,56')+poly('70,76 54,98 44,98 50,76')+poly('230,56 220,44 210,44 212,56')},
 sub:{v:'側視',svg:()=>sea+poly('20,92 40,84 340,84 372,90 384,96 366,104 60,106 22,100')+poly('190,84 196,62 236,62 242,84')+ln(212,62,212,44)+ln(222,62,222,50)+poly('22,96 10,84 18,84 34,92')},
 heli:{v:'側視',svg:()=>ln(60,26,340,26,2.4)+ln(200,26,200,44,3)+poly('140,46 250,46 278,66 270,84 160,88 136,72')+poly('140,54 30,50 20,34 30,34 40,46 140,48')+ln(160,98,260,98)+ln(176,88,172,98)+ln(240,86,246,98)},
 drone:{v:'俯視',svg:()=>poly('80,60 300,60 330,65 300,70 80,70')+poly('200,60 180,6 166,6 176,60')+poly('200,70 180,124 166,124 176,70')+poly('92,60 74,44 66,44 78,60')+poly('92,70 74,86 66,86 78,70')},
 tank:{v:'側視',svg:()=>poly('60,72 330,72 344,84 320,100 78,100 52,86')+poly('130,72 146,48 246,48 268,72')+ln(262,58,380,52,5)+[90,130,170,210,250,300].map(x=>dome(x,94,8)).join('')},
 samsite:{v:'側視',svg:()=>poly('80,84 320,84 330,96 70,96')+poly('130,84 250,20 262,38 156,92')+[110,150,250,290].map(x=>dome(x,98,8)).join('')},
 inf:{v:'示意',svg:()=>rr(130,30,140,64)+ln(130,30,270,94)+ln(270,30,130,94)},
 base:{v:'示意',svg:()=>poly('60,96 60,60 130,40 200,60 200,96')+rr(214,60,120,36)+ln(270,60,270,24)},
};
export const GENERIC = { ship: 'type42', sub: 'sub', jet: 'seaharrier', prop: 'neptune', heli: 'heli', drone: 'drone', msl: 'am39', tank: 'tank', sam: 'samsite', inf: 'inf', base: 'base' };
export const PATH = {
 jet: 'M10 0L6 -1.6L1 -2L-3 -9L-6 -9L-4 -2L-8 -2L-10 -5.5L-12 -5.5L-11 0L-12 5.5L-10 5.5L-8 2L-4 2L-6 9L-3 9L1 2L6 1.6Z',
 prop: 'M11 0L8 -1.6L2 -1.6L2 -12L-1 -12L-1 -1.6L-8 -1.6L-10 -5L-12 -5L-11 0L-12 5L-10 5L-8 1.6L-1 1.6L-1 12L2 12L2 1.6L8 1.6Z M0 -7h4v2.4h-4z M0 4.6h4V7h-4z',
 msl: 'M8 0L4 -1.4L-6 -1.4L-8 -3.4L-8 3.4L-6 1.4L4 1.4Z',
 heli: 'M7 0A4 3 0 0 1 -1 2.2L-11 .8L-12 3L-13 3L-13 -3L-12 -3L-11 -.8L-1 -2.2A4 3 0 0 1 7 0Z M-6 -9L10 8L9 9L-7 -8Z M9 -9L10 -8L-6 9L-7 8Z',
 drone: 'M9 0L5 -1.2L1 -1.2L-1 -11L-3 -11L-3 -1.2L-9 -1L-11 -3.5L-11 3.5L-9 1L-3 1.2L-3 11L-1 11L1 1.2L5 1.2Z',
 sub: 'M12 0C10 -2.6 6 -3 0 -3C-6 -3 -9 -2 -12 0C-9 2 -6 3 0 3C6 3 10 2.6 12 0Z',
 tank: 'M-8 -5H8V5H-8Z M0 -1H13V1H0Z', sam: 'M-7 -5H7V5H-7Z M-5 0L6 -8L7 -7L-3 1Z', inf: 'M-7 -5H7V5H-7Z', base: 'M0 -8L8 0L0 8L-8 0Z',
};
export const VBOX = { jet: '-12 -12 24 24', prop: '-12 -12 24 24', heli: '-13 -10 26 20', drone: '-12 -12 24 24', msl: '-9 -6 18 12', sub: '-13 -6 26 12', tank: '-9 -9 23 18', sam: '-9 -9 18 18', inf: '-9 -9 18 18', base: '-9 -9 18 18', ship: '-12 -6 24 12' };
export const KIND_ZH = { ship: '水面艦', sub: '潛艦', jet: '戰鬥／攻擊機', prop: '慢速機', heli: '直升機', drone: '無人機', msl: '飛彈', tank: '裝甲', sam: '防空陣地', inf: '地面部隊', base: '基地' };
const LEN = { CV: 22, CG: 15, DD: 14, FF: 12, PC: 9, AUX: 14 };
export const shipLen = u => LEN[u.size] || 13;
export function shipPath(size, L) { const cv = size === 'CV', w = cv ? L * .28 : L * .2; return cv ? `M${L} ${-w * .5}L${L * .75} ${-w}L${-L} ${-w}L${-L} ${w}L${L * .75} ${w}Z` : `M${L} 0L${L * .45} ${-w}L${-L} ${-w * .85}L${-L} ${w * .85}L${L * .45} ${w}Z`; }
export function shipDeco(size, L) {
 if (size === 'CV') return `<rect x="${L * .05}" y="${L * .12}" width="${L * .3}" height="${L * .14}" fill="var(--card)"/><line x1="${-L * .8}" y1="0" x2="${L * .6}" y2="0" stroke="var(--card)" stroke-width="1" stroke-dasharray="3 3"/>`;
 if (size === 'FF' || size === 'PC') return `<circle cx="${L * .1}" cy="0" r="${L * .12}" fill="var(--card)"/>`;
 return `<rect x="${-L * .3}" y="${-L * .09}" width="${L * .5}" height="${L * .18}" fill="var(--card)"/><circle cx="${L * .55}" cy="0" r="${L * .08}" fill="var(--card)"/>`;
}
/** UI symbols, used as #i-<name>. */
export const SYMBOLS = `
<symbol id="i-msl" viewBox="0 0 24 24"><path d="M3 12h14l4-2v4l-4-2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M6 12l-3-3M6 12l-3 3M14 12l-2-3M14 12l-2 3" stroke="currentColor" stroke-width="1.6"/></symbol>
<symbol id="i-gun" viewBox="0 0 24 24"><rect x="4" y="12" width="9" height="6" rx="2" fill="currentColor"/><path d="M11 14l10-5" stroke="currentColor" stroke-width="2.4"/></symbol>
<symbol id="i-sam" viewBox="0 0 24 24"><path d="M5 20l12-14" stroke="currentColor" stroke-width="2.2"/><path d="M17 6l2-2 1 3z" fill="currentColor"/><rect x="3" y="18" width="7" height="3" fill="currentColor"/></symbol>
<symbol id="i-heli" viewBox="0 0 24 24"><path d="M3 6h18M12 6v3" stroke="currentColor" stroke-width="1.8"/><ellipse cx="10" cy="13" rx="5" ry="3.5" fill="currentColor"/><path d="M14 13h7l1-2" stroke="currentColor" stroke-width="1.8" fill="none"/></symbol>
<symbol id="i-rad" viewBox="0 0 24 24"><path d="M4 18a10 10 0 0 1 16-8" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 18l4-6" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="19" r="2" fill="currentColor"/></symbol>
<symbol id="i-esm" viewBox="0 0 24 24"><path d="M12 4v16M7 8c-2 2-2 6 0 8M17 8c2 2 2 6 0 8M4 5c-4 4-4 10 0 14M20 5c4 4 4 10 0 14" fill="none" stroke="currentColor" stroke-width="1.8"/></symbol>
<symbol id="i-chaff" viewBox="0 0 24 24"><g fill="currentColor"><circle cx="6" cy="8" r="1.6"/><circle cx="12" cy="5" r="1.6"/><circle cx="17" cy="9" r="1.6"/><circle cx="9" cy="13" r="1.6"/><circle cx="15" cy="15" r="1.6"/><circle cx="7" cy="18" r="1.6"/><circle cx="19" cy="18" r="1.6"/></g></symbol>
<symbol id="i-tor" viewBox="0 0 24 24"><rect x="3" y="10" width="15" height="4" rx="2" fill="currentColor"/><path d="M18 12h3M19 9v6" stroke="currentColor" stroke-width="1.8"/></symbol>
<symbol id="i-tank" viewBox="0 0 24 24"><ellipse cx="12" cy="12" rx="9" ry="3.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 8.5v-3" stroke="currentColor" stroke-width="2"/></symbol>
<symbol id="i-cannon" viewBox="0 0 24 24"><path d="M3 10h14M3 14h14" stroke="currentColor" stroke-width="2.2"/><rect x="15" y="8" width="5" height="8" rx="1" fill="currentColor"/></symbol>
<symbol id="i-jet" viewBox="0 0 24 24"><path d="M2 12l8-1 3-7h2l-1 7 6 0 2-3h1l-1 4 1 4h-1l-2-3-6 0 1 7h-2l-3-7z" fill="currentColor"/></symbol>
<symbol id="i-ship" viewBox="0 0 24 24"><path d="M2 15h20l-3 4H5z" fill="currentColor"/><path d="M7 15v-4h6v4M10 11V6M15 15v-3h3v3" stroke="currentColor" stroke-width="1.8" fill="none"/></symbol>
<symbol id="i-skull" viewBox="0 0 24 24"><path d="M12 3a8 8 0 0 0-8 8c0 3 2 5 3 6v3h10v-3c1-1 3-3 3-6a8 8 0 0 0-8-8z" fill="currentColor"/><circle cx="9" cy="11" r="2" fill="#f8f0e3"/><circle cx="15" cy="11" r="2" fill="#f8f0e3"/></symbol>
<symbol id="i-boom" viewBox="0 0 24 24"><path d="M12 2l2 6 6-3-3 6 5 2-6 2 3 6-6-3-2 6-2-6-6 3 3-6-6-2 5-2-3-6 6 3z" fill="currentColor"/></symbol>
<symbol id="i-sat" viewBox="0 0 24 24"><rect x="9" y="9" width="6" height="6" fill="currentColor"/><path d="M2 6l6 6M22 18l-6-6M4 4l3 3M20 20l-3-3" stroke="currentColor" stroke-width="2"/></symbol>
`;
