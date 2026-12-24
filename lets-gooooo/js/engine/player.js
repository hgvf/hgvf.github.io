// player.js — replay page: clock, tabs, side panel, popups, forces, after-action and report.
import { safe, plain, clock, timeline, phase, fill, clamp, col, unitPos, lerp } from './core.js';
import { DRAW, GENERIC, SYMBOLS, PATH, VBOX, shipPath } from './drawings.js';
import { geoView, profView, hitView } from './plots.js';
import { reportSVG } from './report.js';
import { artFile, artTag, artReady, gearTag } from '../art.js';

const TABS = { map: '全域圖', tac: '戰術俯視', prof: '側視剖面', v3: '3D', hit: '命中特寫' };
const CAT = { msl: '飛彈', sam: '防空飛彈', gun: '艦砲', cannon: '機砲', rad: '雷達', esm: '電子作戰', chaff: '誘餌', tor: '反潛', heli: '直升機', jet: '飛機', tank: '油料', sat: '衛星通訊' };
const icon = n => `<svg viewBox="0 0 24 24"><use href="#i-${n}"/></svg>`;
const http = u => /^https?:\/\//.test(u || '') ? u : '#';
const DB = '../weapons/index.html#';
const BUBBLE = .045;

export async function mount(root, raw) {
  await artReady;
  const B = safe(raw), U = B.units, W = B.weapons || {}, V = B.views, C = clock(B), TL = timeline(B), EV = [...B.events].sort((a, b) => a.t - b.t), ACT = B.actions || [];
  const $ = q => root.querySelector(q), $$ = q => [...root.querySelectorAll(q)];
  const kinds = Object.keys(TABS).filter(k => V[k]), slow = B.time.slowmo, KEYS = EV.filter(e => e.key);
  let s = 0, playing = false, speed = 1, view = kinds[0], flashT = 0, G = null, PS = null, popHTML = '', prev = performance.now();
  const now = () => TL.sToT(s);

  const glyph = (u, c) => u.kind === 'ship' ? `<svg class="ti" viewBox="-12 -6 24 12"><path d="${shipPath(u.size, u.size === 'CV' ? 11 : u.size === 'FF' || u.size === 'PC' ? 7 : 10)}" fill="${c}"/></svg>` : `<svg class="ti" viewBox="${VBOX[u.kind] || VBOX.base}"><path d="${PATH[u.kind] || PATH.base}" fill="${c}"/></svg>`;
  const legend = () => { const seen = {}; for (const u of Object.values(U)) seen[u.kind_zh ? u.kind_zh : u.kind === 'ship' ? { CV: '航艦', FF: '巡防艦', PC: '巡邏艇', AUX: '輔助艦' }[u.size] || '驅逐艦' : { jet: '戰鬥／攻擊機', prop: '慢速機', heli: '直升機', drone: '無人機', msl: '飛彈', sub: '潛艦', tank: '裝甲', sam: '防空陣地', inf: '地面部隊', base: '基地' }[u.kind]] ??= u; return `<div class="legend">${Object.entries(seen).map(([n, u]) => `<span class="chip">${glyph(u, '#2b1f14')} ${n}</span>`).join('')}<span class="chip">位置示意</span></div>`; };
  const wpic = w => gearTag(w) || icon(w.icon);
  const cover = artTag(`battles/${B.id}/cover`, plain(B.title.zh)).replace('<img', '<img class="cover"').replace('<video', '<video class="cover"');

  root.innerHTML = `<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>${SYMBOLS}</defs></svg><div class="wrap">
<header><nav class="top"><a href="index.html">← 所有戰例</a><a href="../weapons/index.html">武器資料庫</a></nav><div class="head${cover ? ' pic' : ''}">${cover}<div>
<h1>${B.title.zh}</h1><p class="sub">${B.subtitle || `${B.title.en || ''} · ${B.date} · ${B.war.zh}`}</p>
<div class="tiles">${(B.tiles || []).map(t => `<div class="tile" style="color:${col(t.side)}">${icon(t.icon)}<div><b>${t.value}</b><span>${t.label}</span></div></div>`).join('')}</div></div></div></header>
<section class="stage"><div class="card viewbox"><div class="tabs" role="group" aria-label="視角">${kinds.map(k => `<button class="tab" data-v="${k}" aria-pressed="false">${TABS[k]}</button>`).join('')}<label class="auto"><input type="checkbox" id="auto" checked>自動切換視角</label></div>
${kinds.map(k => `<div class="view" data-view="${k}"${k === 'prof' || k === 'hit' ? ' style="background:var(--card)"' : ''}>${k === 'v3' ? `<div class="three"></div><div class="cam" role="group" aria-label="鏡頭"><button class="tab" data-c="chase" aria-pressed="true">追蹤</button>${V.v3.bridge ? `<button class="tab" data-c="bridge" aria-pressed="false">${U[V.v3.bridge].zh}${U[V.v3.bridge].kind === 'ship' ? '艦橋' : '視角'}</button>` : ''}<button class="tab" data-c="free" aria-pressed="false">自由旋轉</button></div><div id="b3d"></div><span class="badge3d">${V.v3.note || '高度 ×4 · 模型放大'}</span>` : `<svg role="img" aria-label="${TABS[k]}"></svg>${k === 'map' || k === 'tac' ? legend() : ''}`}<div class="zb" role="group" aria-label="縮放"><button data-z="in" aria-label="放大">+</button><button data-z="out" aria-label="縮小">−</button><button data-z="0" aria-label="重設">⤢</button></div></div>`).join('')}
<div id="flash"></div></div>
<div class="card tl" role="group" aria-label="時間軸"><div class="ctrl"><button class="btn play" id="play" aria-label="播放">▶</button><button class="btn" id="back" aria-label="上一事件">⏮</button><button class="btn" id="fwd" aria-label="下一事件">⏭</button><span style="width:8px"></span>${[1, 2.5, 6].map(v => `<button class="btn sp" data-s="${v}" aria-pressed="${v === 1}">${v}×</button>`).join('')}<span class="slow" id="slow">慢動作</span></div>
<div class="track"><input type="range" id="scrub" min="0" max="1000" value="0" step="1" aria-label="時間">${(B.time.segments || TL.K.filter((_, i, a) => i % Math.ceil(a.length / 7) === 0).map(k => [k[0], C.fmt(k[1])])).map(g => `<span class="seg${g[2] ? ' m' : ''}" style="left:${g[0] * 100}%">${g[1]}</span>`).join('')}${KEYS.map(e => `<button class="tick" style="left:${TL.tToS(e.t) * 100}%;background:${col(e.side)}" data-t="${e.t}" data-l="${C.fmt(e.t)} ${e.text}" aria-label="${C.fmt(e.t)} ${e.text}"></button>`).join('')}</div></div>
<aside class="card side"><div class="clock"><b id="clk"></b><span id="clk2"></span></div><div class="now"><i id="nowdot"></i><span id="nowtxt"></span></div><div class="wx2">${(B.conditions || []).map(c => `<span title="${c[0]}">${c[1]}</span>`).join('')}</div><div class="units" id="units"></div></aside></section>
<h2>交戰雙方</h2><div class="oob" id="oob"></div>${B.aar?.length ? '<h2>戰報</h2><div class="aar" id="aar"></div>' : ''}
<footer>${B.disputes?.length ? `<details style="margin-bottom:12px"><summary style="cursor:pointer">各來源記載不同的地方</summary><div class="disp" style="margin-top:10px">${B.disputes.map(d => `<div class="d"><b>${d.topic}</b><div class="vs">${d.versions.map(v => `<span class="chip">${v}</span>`).join('')}</div></div>`).join('')}</div></details>` : ''}
<div>來源（非商用參考，事實自行整理）：${(B.sources || []).map(x => `<a href="${http(x.url)}" target="_blank" rel="noopener">${x.title}</a>`).join(' ')}</div><div style="margin-top:6px">點任何單位、武器或命中特寫上的模組，看當下武裝並連到武器資料庫。${B.note || ''}</div></footer></div>
<div id="pop" role="dialog" aria-label="詳細資料" hidden></div>`;

  // ---- state of units
  const stateOf = (id, t) => { const p = phase(U[id].states, t); return p ? [fill(p[1], t), !!p[2]] : ['', false]; };
  const loadOf = (id, t) => (U[id].loadout || []).map(l => { const p = phase(l.phases, t) || [0, '']; return [l.w, fill(p[1], t), !!p[2]]; }).filter(l => W[l[0]]);
  const S = {
    active(t, ids) { const q = TL.tToS(t), o = {}; for (const a of ACT) { if (ids && !ids.includes(a[1]) || a[0] > t + 1e-6) continue; if (q - TL.tToS(a[0]) <= BUBBLE) o[a[1]] = a; } return Object.values(o); },
    pick: (id, x, y) => openPop('u', id, x, y),
    onCam: c => $$('.cam .tab').forEach(b => b.setAttribute('aria-pressed', b.dataset.c === c)),
  };
  const DR = {}, MAKE = { map: q => geoView(B, 'map', q, S), tac: q => geoView(B, 'tac', q, S), prof: q => profView(B, q, S), hit: q => hitView(B, q, S) }, Z = {};
  for (const k of kinds) if (MAKE[k]) { const svg = $(`[data-view=${k}] svg[role=img]`); DR[k] = MAKE[k](svg); Z[k] = zoomable(svg); hook(svg); }
  const file3d = () => import('./view3d.js').then(m => m.create3d(B, $('.three'), $('#b3d'), S)).then(g => { G = g; render(); }).catch(e => { console.error(e); G = { failed: true, draw() {}, zoom() {}, setCam() {} }; $('.three').innerHTML = '<p style="padding:20px">3D 無法在這台裝置開啟，其他視角仍可用。</p>'; });
  let asked3d = false;
  function setView(v) { if (!kinds.includes(v)) return; view = v; $$('.tabs .tab').forEach(b => b.setAttribute('aria-pressed', b.dataset.v === v)); $$('.view').forEach(d => d.classList.toggle('on', d.dataset.view === v)); if (v === 'v3' && !asked3d) { asked3d = true; file3d(); } render(); }

  // ---- side panel and forces
  const sideName = k => B.sides[k]?.zh || '';
  const order = Object.keys(B.sides), groups = order.map(k => [k, Object.keys(U).filter(id => U[id].side === k)]).filter(g => g[1].length);
  $('#units').innerHTML = groups.map(([k, ids]) => `<details class="ug" open><summary><i style="background:${col(k)}"></i>${sideName(k)}<span>${ids.length}</span></summary>${ids.map(id => `<button class="u" data-u="${id}">${glyph(U[id], col(k))}<span>${U[id].short || U[id].zh}</span><em data-st="${id}"></em></button>`).join('')}</details>`).join('');
  const stEl = Object.fromEntries($$('[data-st]').map(e => [e.dataset.st, e]));
  const drawKey = u => DRAW[B.drawings?.[u.drawing]?.base || u.drawing] ? B.drawings?.[u.drawing]?.base || u.drawing : GENERIC[u.kind];
  const picture = (u, marks = '', cls = '') => { const k = drawKey(u), d = DRAW[k], art = artFile(`platforms/${u.drawing || k}`), h = d.v === '俯視' ? 130 : 112; return /\.(mp4|webm)$/.test(art || '') && !marks ? artTag(`platforms/${u.drawing || k}`) : `<svg viewBox="0 0 400 ${h}"${cls}>${art ? `<image href="${art}" width="400" height="${h}"/>` : d.svg()}${marks}</svg>`; };
  const F = B.forces || groups.map(([k, ids]) => ({ side: k, title: sideName(k), units: ids, platforms: ids.map(id => ({ unit: id, name: U[id].zh, sub: U[id].en })) }));
  $('#oob').innerHTML = F.map(f => {
    const by = {}; for (const u of f.units) for (const l of U[u]?.loadout || []) if (W[l.w]) (by[l.w] ??= []).push(u); const c = col(f.side);
    return `<details class="fs" style="--c:${c}"><summary><i></i><div><b>${f.title}</b><small>${[f.sub, `${f.platforms.length} 類平台`, `${Object.keys(by).length} 種武器與裝備`].filter(Boolean).join(' · ')}</small></div><span class="strip">${f.units.slice(0, 8).map(u => glyph(U[u], c)).join('')}</span><span class="chev">▾</span></summary><p class="fh">平台</p><div class="plats">${f.platforms.map(p => p.unit ? `<button class="pl" data-u="${p.unit}"><div class="pd">${picture(U[p.unit])}</div><b>${p.name}</b><small>${p.sub || ''}</small></button>` : `<a class="pl" href="${DB}${p.ref || ''}" target="_blank" rel="noopener"><div class="pd">${(p.ref && artTag(`weapons/${p.ref}`, p.name)) || `<svg viewBox="${VBOX[p.kind] || VBOX.base}" class="pj"><path d="${PATH[p.kind] || PATH.base}" fill="${c}"/></svg>`}</div><b>${p.name}</b><small>${p.sub || ''}</small></a>`).join('')}</div><p class="fh">武器與裝備</p><div class="wtiles">${Object.keys(by).map(w => `<button class="wt" data-w="${w}"><span class="wi">${wpic(W[w])}</span><b>${W[w].zh}</b><small>${W[w].en || ''}</small><em>${by[w].length} 個單位</em></button>`).join('') || '<p class="fnote">沒有列出武器</p>'}</div></details>`;
  }).join('') + (B.forces_note ? `<p class="fnote">${B.forces_note}</p>` : '');

  if (B.aar?.length) $('#aar').innerHTML = B.aar.map(a => {
    const head = `<p class="h3">${a.title}</p>`, note = a.note ? `<p class="fnote" style="margin-top:10px">${a.note}</p>` : '';
    if (a.kind === 'stats') return `<div class="card">${head}<div class="big">${a.items.map(i => `<div><b style="color:${col(i[2])}">${i[0]}</b><span>${i[1]}</span></div>`).join('')}</div>${note}</div>`;
    if (a.kind === 'bars') return `<div class="card">${head}<div class="bars">${a.rows.map(r => `<div class="bar"><span>${r[0]}</span><span class="b">${r[1].map(([w, c]) => `<i style="width:${clamp(+w, 0, 100)}%;background:${col(c)}"></i>`).join('')}</span><em>${r[2]}</em></div>`).join('')}</div>${note}</div>`;
    if (a.kind === 'people') { const n = Math.min(300, a.total), k = n / a.total; return `<div class="card">${head}<div class="people">${a.parts.map(p => `<i style="--c:${col(p[2])}"></i>`.repeat(Math.round(p[0] * k))).join('')}</div><div class="wx">${a.parts.map(p => `<span class="chip"><b style="color:${col(p[2])}">●</b> ${p[1]}</span>`).join('')}</div>${note}</div>`; }
    if (a.kind === 'chain') return `<div class="card">${head}<div class="chain">${a.steps.map((x, i) => `${i ? '<i>→</i>' : ''}<span class="${a.hot?.includes(i) ? 'hot' : ''}">${x}</span>`).join('')}</div>${a.sub ? `<p class="h3" style="margin:14px 0 8px">${a.sub.title}</p><div class="wx">${a.sub.chips.map(x => `<span class="chip" style="white-space:normal">${x}</span>`).join('')}</div>` : ''}${note}</div>`;
    return '';
  }).join('');

  // ---- popup
  const pop = $('#pop');
  function diagram(u, id, ld) {
    const D = B.drawings?.[u.drawing]; if (!u.drawing && u.kind !== 'ship') return ''; const idx = Object.fromEntries(ld.map(([w], i) => [w, i + 1]));
    const mk = ld.map(([w, v, hot]) => (D?.points?.[w] || []).map(([x, y, c]) => `<a href="${DB}${W[w].ref || ''}" target="_blank" rel="noopener" class="mk" data-k="${w}"><circle cx="${x}" cy="${y}" r="10" fill="${hot ? 'var(--hit)' : 'var(--acc)'}" stroke="var(--card)" stroke-width="2"/><text x="${x}" y="${y + 4}" font-size="11" font-weight="800" text-anchor="middle" fill="#fff8ee">${idx[w]}</text>${c ? `<text x="${x}" y="${y > 60 ? y + 22 : y - 14}" font-size="10.5" font-weight="700" text-anchor="middle" fill="var(--ink)">${c}</text>` : ''}<title>${W[w].zh}${v ? ' · ' + v : ''}</title></a>`).join('')).join('');
    return `<div class="dg"><span>${[D?.label, D?.view || DRAW[drawKey(u)].v, '位置示意'].filter(Boolean).join(' · ')}</span>${picture(u, mk || ' ', u.hit != null && now() >= u.hit ? ' class="dead"' : '')}</div>`;
  }
  const link = (id, t, cls) => id ? `<a class="${cls}" href="${DB}${id}" target="_blank" rel="noopener">${t}</a>` : '';
  function unitCard(id, t) {
    const u = U[id], ld = loadOf(id, t), log = ACT.filter(a => a[1] === id && a[0] <= t + 1e-6).slice(-5).reverse();
    return `<div class="ph" style="--c:${col(u.side)}"><i></i><div><b>${u.zh}</b><small>${u.en || ''}</small></div><button class="px" aria-label="關閉">✕</button></div><div class="pst"><em>${stateOf(id, t)[0]}</em><span>${C.date(t)} ${C.fmt(t)}</span></div>${diagram(u, id, ld)}<p class="pt">當下武裝</p>${ld.map(([w, v, hot], i) => `<a class="pw${hot ? ' hot' : ''}" data-k="${w}" href="${DB}${W[w].ref || ''}" target="_blank" rel="noopener"><b class="n">${i + 1}</b><span>${W[w].zh}</span><em>${v}</em><i>↗</i></a>`).join('') || '<p class="pt">沒有列出武裝</p>'}${log.length ? `<p class="pt">動作紀錄</p><div class="plog">${log.map(a => `<div><span>${C.fmt(a[0])}</span>${a[2]}</div>`).join('')}</div>` : ''}${u.kind === 'ship' ? link(u.ref && 'vs-' + u.ref, '同級艦比較 ↗', 'dbl2') : ''}${link(u.ref, `在武器資料庫開啟 ${u.zh} ↗`, 'dbmain')}`;
  }
  function weaponCard(w, t) {
    const d = W[w], users = Object.keys(U).filter(k => loadOf(k, t).some(x => x[0] === w)), host = users.find(k => B.drawings?.[U[k].drawing]?.points?.[w]);
    return `<div class="ph prev"><span class="wi big">${wpic(d)}</span><div><b>${d.zh}</b><small>${d.en || ''}</small><span class="cat">${CAT[d.icon] || '裝備'}</span></div><button class="px" aria-label="關閉">✕</button></div><div class="pfx">${(d.facts || []).map(f => `<div><small>${f[0]}</small><b>${f[1]}${f[2] ? '<sup title="一般資料，尚未對照來源">?</sup>' : ''}</b></div>`).join('')}</div>${host ? diagram(U[host], host, [[w, '', false]]) : ''}${users.length ? `<p class="pt">本戰搭載 ${users.length}</p><div class="pus">${users.map(k => `<button data-u="${k}" style="border-color:${col(U[k].side)}">${glyph(U[k], col(U[k].side))}${U[k].zh}</button>`).join('')}</div>` : ''}${d.links?.length ? `<div class="sims">${d.links.map(l => `<a href="${DB}${l[1]}" target="_blank" rel="noopener">${l[0]} ↗</a>`).join('')}</div>` : ''}${link(d.ref, '在武器資料庫開啟完整頁面 ↗', 'dbmain')}<p class="pnote">${d.ref ? '完整參數、PR 與改型在資料庫' : '資料庫還沒有這一項'}</p>`;
  }
  function openPop(kind, id, x, y) { if (kind === 'u' ? !U[id] : !W[id]) return; PS = { kind, id, x, y }; popHTML = ''; pop.hidden = false; drawPop(now(), true); }
  function closePop() { PS = null; pop.hidden = true; }
  function drawPop(t, place) {
    const h = PS.kind === 'u' ? unitCard(PS.id, t) : weaponCard(PS.id, t); if (h !== popHTML) { pop.innerHTML = h; popHTML = h; } if (!place) return;
    const st = pop.style; if (innerWidth < 640) { Object.assign(st, { left: '8px', right: '8px', top: 'auto', bottom: '8px' }); return; }
    st.right = st.bottom = 'auto'; const r = pop.getBoundingClientRect(); let x = PS.x + 14, y = PS.y - 20; if (x + r.width > innerWidth - 8) x = PS.x - 14 - r.width; if (y + r.height > innerHeight - 8) y = innerHeight - 8 - r.height; st.left = Math.max(8, x) + 'px'; st.top = Math.max(8, y) + 'px';
  }
  pop.addEventListener('mouseover', e => { const k = e.target.closest('[data-k]'); pop.querySelectorAll('.hl').forEach(x => x.classList.remove('hl')); if (k) pop.querySelectorAll(`[data-k="${k.dataset.k}"]`).forEach(x => x.classList.add('hl')); });
  pop.addEventListener('click', e => { if (e.target.closest('.px')) return closePop(); const b = e.target.closest('[data-u]'); if (b) openPop('u', b.dataset.u, PS.x, PS.y); });
  document.addEventListener('pointerdown', e => { if (PS && !pop.contains(e.target) && !e.target.closest('[data-u],[data-w],.three,.tl')) closePop(); });
  $('.wrap').addEventListener('click', e => { const b = e.target.closest('#units [data-u],#oob [data-u],#oob [data-w]'); if (!b) return; if (b.dataset.w) openPop('w', b.dataset.w, e.clientX, e.clientY); else openPop('u', b.dataset.u, e.clientX, e.clientY); });
  function hook(svg) { svg.addEventListener('pointerup', e => { if (svg.dataset.drag === '1') return; const u = e.target.closest('[data-u]'), w = e.target.closest('[data-w]'); if (w && (!u || u.contains(w))) openPop('w', w.dataset.w, e.clientX, e.clientY); else if (u) openPop('u', u.dataset.u, e.clientX, e.clientY); }); }

  // ---- report
  let rep = null;
  if (B.report) {
    rep = document.createElement('div'); rep.id = 'repov'; rep.hidden = true; root.append(rep);
    const b = document.createElement('button'); b.id = 'repbtn'; b.innerHTML = '<svg viewBox="0 0 24 24"><path d="M4 4h16v16H4z M4 9h16 M9 9v11 M12 13l3 3 4-5" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>戰報圖'; b.addEventListener('click', openReport); root.append(b);
    rep.addEventListener('click', e => { if (e.target === rep || e.target.closest('.px')) rep.hidden = true; });
  }
  function openReport() { if (!rep) return; closePop(); if (!rep.innerHTML) { rep.innerHTML = `<div class="repbox"><div class="rephd"><b>戰報流程圖</b><span>滾輪或雙指縮放 · 拖曳移動</span><button class="px" aria-label="關閉">✕</button></div><div class="repsv">${reportSVG(B)}</div></div>`; zoomable(rep.querySelector('#srep')); } rep.hidden = false; rep.querySelector('.px').focus(); }

  // ---- loop
  function flash(txt, c) { const f = $('#flash'); f.innerHTML = txt; f.style.background = c; f.classList.add('show'); flashT = performance.now() + 1600; }
  function crossed(a, b) { for (const e of EV) if (e.t > a && e.t <= b) { if (e.flash) flash(e.flash, col(e.side)); if ($('#auto').checked && e.view && !(e.view === 'v3' && G?.failed)) setView(e.view); } }
  function render() {
    const t = now(); $('#clk').textContent = C.fmt(t); $('#clk2').textContent = `${C.date(t)} ${plain(B.clock.label || '當地')} · ${C.fmtZ(t)}Z`;
    let e = null; for (const x of EV) if (x.t <= t + 1e-6) e = x; $('#nowtxt').innerHTML = e ? e.text : B.time.idle_text || '開始前'; $('#nowdot').style.background = col((e || EV[0]).side);
    for (const id in stEl) { const [v, hot] = stateOf(id, t), p = plain(v); if (stEl[id].textContent !== p) stEl[id].textContent = p; stEl[id].classList.toggle('hot', hot); }
    if (view === 'v3') G?.draw(t); else DR[view]?.(t); if (PS) drawPop(t);
  }
  const put = v => { s = clamp(v, 0, 1); $('#scrub').value = Math.round(s * 1000); };
  function jump(dir) { const t = now(), ks = KEYS.map(e => e.t), n = (dir > 0 ? ks.find(k => k > t + .01) : ks.filter(k => k < t - .01).at(-1)) ?? (dir > 0 ? B.time.end : B.time.start); put(TL.tToS(n) + (dir > 0 ? 1e-5 : 0)); crossed(dir > 0 ? t - .001 : n - .001, n); render(); }
  const goTo = t => { const a = now(); put(TL.tToS(t) + 1e-5); crossed(Math.min(a, t - .001), t); render(); };
  const play = on => { if (on && s >= 1) put(0); playing = on; $('#play').textContent = on ? '❚❚' : '▶'; $('#play').setAttribute('aria-label', on ? '暫停' : '播放'); };
  $('#scrub').addEventListener('input', e => { s = e.target.value / 1000; render(); });
  $('#play').addEventListener('click', () => play(!playing)); $('#fwd').addEventListener('click', () => jump(1)); $('#back').addEventListener('click', () => jump(-1));
  $$('.sp').forEach(b => b.addEventListener('click', () => { speed = +b.dataset.s; $$('.sp').forEach(x => x.setAttribute('aria-pressed', x === b)); }));
  $$('.tick').forEach(b => b.addEventListener('click', () => goTo(+b.dataset.t)));
  $$('.tabs .tab').forEach(b => b.addEventListener('click', () => setView(b.dataset.v)));
  $$('.cam .tab').forEach(b => b.addEventListener('click', () => G?.setCam(b.dataset.c)));
  $$('.zb').forEach(z => z.addEventListener('click', e => { const k = e.target.closest('[data-z]')?.dataset.z; if (!k) return; const v = z.parentElement.dataset.view; if (v === 'v3') return G?.zoom(k); if (k === '0') Z[v].reset(); else Z[v].zoom(k === 'in' ? 1.4 : 1 / 1.4); }));
  document.addEventListener('keydown', e => { if (e.key === 'Escape') { closePop(); if (rep) rep.hidden = true; } if (e.target.tagName === 'INPUT' && e.target.type !== 'range') return; if (e.code === 'Space' && !['BUTTON', 'SUMMARY', 'A'].includes(e.target.tagName)) { e.preventDefault(); play(!playing); } });
  const dur = B.time.duration_s || 90;
  function loop(n) {
    const dt = Math.min(.1, (n - prev) / 1000); prev = n; let sl = false;
    if (playing) { const t = now(); sl = !!slow && t > slow.from && t < slow.to; put(s + dt / dur * speed * (sl ? slow.rate : 1)); crossed(t, now()); if (s >= 1) { play(false); setTimeout(openReport, 900); } }
    $('#slow').classList.toggle('on', sl); if (flashT && n > flashT) { $('#flash').classList.remove('show'); flashT = 0; }
    render(); requestAnimationFrame(loop);
  }
  setView(view); requestAnimationFrame(loop);
  return { goTo, setView, play, openReport, openPop, get ready3d() { return !!G; } };
}

function zoomable(svg) {
  const v = svg.getAttribute('viewBox').split(/[\s,]+/).map(Number), b = { x: v[0], y: v[1], w: v[2], h: v[3] }, z = { ...b };
  const apply = () => { z.w = clamp(z.w, b.w / 10, b.w); z.h = z.w * b.h / b.w; z.x = clamp(z.x, b.x, b.x + b.w - z.w); z.y = clamp(z.y, b.y, b.y + b.h - z.h); svg.setAttribute('viewBox', [z.x, z.y, z.w, z.h].map(n => n.toFixed(2)).join(' ')); svg.classList.toggle('zoomed', z.w < b.w - .5); };
  const toSvg = (cx, cy) => { const r = svg.getBoundingClientRect(), k = Math.max(z.w / r.width, z.h / r.height); return [z.x + (cx - r.left - (r.width - z.w / k) / 2) * k, z.y + (cy - r.top - (r.height - z.h / k) / 2) * k, k]; };
  const zoom = (f, cx, cy) => { const [px, py] = cx == null ? [z.x + z.w / 2, z.y + z.h / 2] : toSvg(cx, cy), nw = clamp(z.w / f, b.w / 10, b.w), k = nw / z.w; z.x = px - (px - z.x) * k; z.y = py - (py - z.y) * k; z.w = nw; apply(); };
  svg.addEventListener('wheel', e => { e.preventDefault(); zoom(e.deltaY < 0 ? 1.2 : 1 / 1.2, e.clientX, e.clientY); }, { passive: false });
  const P = new Map(); let moved = 0, pinch = 0; const gap = () => { const [a, c] = [...P.values()]; return [Math.hypot(a[0] - c[0], a[1] - c[1]), (a[0] + c[0]) / 2, (a[1] + c[1]) / 2]; };
  svg.addEventListener('pointerdown', e => { P.set(e.pointerId, [e.clientX, e.clientY]); moved = 0; svg.dataset.drag = ''; if (P.size === 2) pinch = gap()[0]; });
  svg.addEventListener('pointermove', e => {
    const o = P.get(e.pointerId); if (!o) return; const dx = e.clientX - o[0], dy = e.clientY - o[1]; P.set(e.pointerId, [e.clientX, e.clientY]);
    if (P.size === 2) { const [d, x, y] = gap(); if (pinch) zoom(d / pinch, x, y); pinch = d; svg.dataset.drag = '1'; return; }
    moved += Math.abs(dx) + Math.abs(dy); if (moved < 5 || z.w >= b.w - .5) return; if (!svg.hasPointerCapture(e.pointerId)) svg.setPointerCapture(e.pointerId); svg.dataset.drag = '1'; const k = toSvg(0, 0)[2]; z.x -= dx * k; z.y -= dy * k; apply();
  });
  const up = e => { P.delete(e.pointerId); if (P.size < 2) pinch = 0; setTimeout(() => { svg.dataset.drag = ''; }, 0); };
  svg.addEventListener('pointerup', up); svg.addEventListener('pointercancel', up);
  svg.addEventListener('dblclick', e => { if (!e.target.closest('[data-u],[data-w]')) zoom(1.8, e.clientX, e.clientY); });
  return { zoom, reset() { Object.assign(z, b); apply(); } };
}
