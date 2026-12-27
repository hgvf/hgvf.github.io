// catalog.js — every battle, reachable by map, country, period, war or weapon. Filters combine and live in the URL.
import { loadBattleIndex, getJSON, esc, country, ROOT } from '../js/store.js';
import { artReady, artTag } from '../js/art.js';
import { flag, flagLink } from '../js/flags.js';
import { openAdd } from '../js/add.js';
import { shapes, project, VIEW } from '../js/worldmap.js';

const $ = i => document.getElementById(i), clamp = (v, a, b) => Math.max(a, Math.min(b, v)), ATLAS = '../../war-atlas/';
const svgEl = $('map');
try {
  const [map, topo, iso, names, wish, atlasIx] = await Promise.all([
    loadBattleIndex(), fetch(ROOT + '../war-atlas/assets/countries-50m.json').then(r => r.json()), getJSON('data/spec/iso.json'),
    getJSON('data/generated/weapon-ids.json'), getJSON('data/spec/battle-backlog.json'),
    fetch(ROOT + '../war-atlas/data/index.json', { cache: 'no-cache' }).then(r => r.json()).catch(() => ({ battles: [] })), artReady]);
  const WN = Object.fromEntries(names.map(w => [w.id, w.zh])), modern = c => iso.former[c] || c;
  const B = Object.values(map).map(b => ({ ...b, type: 'battle', y: +b.date.slice(0, 4), cc: [...new Set(Object.values(b.sides).flatMap(s => s.countries))] })).sort((a, b) => a.date.localeCompare(b.date));
  const A = (atlasIx.battles || []).map(b => ({ id: b.id, type: 'atlas', title: { zh: b.title, en: b.title_en }, y: +String(b.date?.start).slice(0, 4), date_label: b.date?.label || b.date?.start || '', location: { lat: b.lat, lng: b.lng }, summary: b.summary, sides: b.sides || [] })).filter(b => b.y && b.location.lat != null);
  const TODO = wish.filter(w => !map[w.id]).map(w => ({ ...w, type: 'todo', y: +w.date.slice(0, 4), cc: w.countries, date_label: w.date }));
  const F = { c: '', w: '', war: '', q: '', y0: null, y1: null }, show = { battle: true, atlas: true, todo: true }; let tab = 'country', sel = null;

  // ---- filter state ↔ URL
  const read = () => { const p = new URLSearchParams(location.hash.slice(1)); for (const k of ['c', 'w', 'war', 'q']) F[k] = p.get(k) || ''; const y = (p.get('y') || '').split('-').map(Number); F.y0 = y[0] || null; F.y1 = y[1] || y[0] || null; if (p.get('by')) tab = p.get('by'); };
  const write = () => { const p = new URLSearchParams(); for (const k of ['c', 'w', 'war', 'q']) if (F[k]) p.set(k, F[k]); if (F.y0) p.set('y', `${F.y0}-${F.y1}`); if (tab !== 'country') p.set('by', tab); history.replaceState(null, '', p.size ? '#' + p : location.pathname + location.search); };
  const hay = b => [b.title.zh, b.title.en, b.war?.zh, b.war?.en, b.location.name, ...(b.cc || []).map(country), ...(b.weapons || []).map(w => WN[w]), b.summary, ...(Array.isArray(b.sides) ? b.sides.map(s => s.name) : [])].join(' ').toLowerCase();
  function ok(b, skip) {
    if (skip !== 'c' && F.c && !(b.cc ? b.cc.some(c => modern(c) === modern(F.c)) : b.sides.some(s => s.name.includes(country(F.c))))) return false;
    if (skip !== 'w' && F.w && !b.weapons?.includes(F.w)) return false;
    if (skip !== 'war' && F.war && b.war?.id !== F.war) return false;
    if (skip !== 'y' && F.y0 && (b.y < F.y0 || b.y > F.y1)) return false;
    return !F.q || F.q.toLowerCase().split(/\s+/).every(x => hay(b).includes(x));
  }
  const set = o => { Object.assign(F, o); sel = null; write(); draw(); };

  // ---- map
  const G = shapes(topo), byIso = {}; for (const g of G) { g.iso = iso.num[g.num]; if (g.iso) byIso[g.iso] = g; }
  svgEl.innerHTML = `<g id="land">${G.map(g => `<path d="${g.d}"${g.iso ? ` data-c="${g.iso}"` : ''}/>`).join('')}</g><g id="arcs"></g><g id="pins"></g>`;
  const land = svgEl.querySelector('#land'), z = { ...VIEW }; let anim = 0;
  const scale = () => z.w / (svgEl.clientWidth || 1000);
  function apply() { z.w = clamp(z.w, 40, VIEW.w); z.h = z.w * svgEl.clientHeight / (svgEl.clientWidth || 1); const mh = Math.max(z.h, VIEW.h); z.x = clamp(z.x, VIEW.x, VIEW.x + VIEW.w - z.w); z.y = z.h >= VIEW.h ? VIEW.y + (VIEW.h - z.h) / 2 : clamp(z.y, VIEW.y, VIEW.y + mh - z.h); svgEl.setAttribute('viewBox', [z.x, z.y, z.w, z.h].map(n => n.toFixed(2)).join(' ')); pins(); }
  function fly(cx, cy, w) { cancelAnimationFrame(anim); const a = { x: z.x + z.w / 2, y: z.y + z.h / 2, w: z.w }, t0 = performance.now(), D = matchMedia('(prefers-reduced-motion:reduce)').matches ? 1 : 650; const f = n => { const p = clamp((n - t0) / D, 0, 1), e = 1 - (1 - p) ** 3, k = svgEl.clientHeight / svgEl.clientWidth; z.w = a.w + (w - a.w) * e; z.h = z.w * k; z.x = a.x + (cx - a.x) * e - z.w / 2; z.y = a.y + (cy - a.y) * e - z.h / 2; apply(); if (p < 1) anim = requestAnimationFrame(f); }; anim = requestAnimationFrame(f); }
  const zoomAt = (f, px, py) => { const r = svgEl.getBoundingClientRect(), k = scale(), x = z.x + ((px ?? r.left + r.width / 2) - r.left) * k, y = z.y + ((py ?? r.top + r.height / 2) - r.top) * k, w = clamp(z.w / f, 40, VIEW.w), q = w / z.w; z.x = x - (x - z.x) * q; z.y = y - (y - z.y) * q; z.w = w; apply(); };
  const home = () => fly(VIEW.x + VIEW.w / 2, VIEW.y + VIEW.h / 2, VIEW.w);
  let shown = [], groups = [];
  function pins() {
    const k = scale(), R = 15 * k; groups = [];
    for (const b of shown) { const [x, y] = project(b.location.lng, b.location.lat), g = groups.find(g => Math.hypot(g.x - x, g.y - y) < R * 1.5); if (g) g.items.push(b); else groups.push({ x, y, items: [b] }); }
    svgEl.querySelector('#pins').innerHTML = groups.map((g, i) => { const t = g.items.some(b => b.type === 'battle') ? 'battle' : g.items.some(b => b.type === 'atlas') ? 'atlas' : 'todo', r = (t === 'battle' ? 11 : 8) * k, on = sel && g.items.includes(sel); return `<g class="pin ${t}${on ? ' on' : ''}" data-g="${i}" tabindex="0" role="button" aria-label="${esc(g.items.map(b => b.title.zh).join('、'))}" transform="translate(${g.x} ${g.y})"><circle r="${20 * k}" class="hit"/>${t === 'battle' ? `<circle r="${r * 1.7}" class="halo"/>` : ''}<circle r="${r}" stroke-width="${2 * k}"/>${g.items.length > 1 ? `<text font-size="${11 * k}" y="${4 * k}">${g.items.length}</text>` : ''}</g>`; }).join('');
    const arcs = svgEl.querySelector('#arcs'); arcs.innerHTML = '';
    if (sel?.cc) { const [bx, by] = project(sel.location.lng, sel.location.lat); arcs.innerHTML = sel.cc.map((c, i) => { const g = byIso[modern(c)]; if (!g) return ''; const [x, y] = project(...g.center), mx = (x + bx) / 2, my = (y + by) / 2 - Math.hypot(x - bx, y - by) * .22; return `<path class="arc s${i % 2}" d="M${x} ${y}Q${mx} ${my} ${bx} ${by}" stroke-width="${2 * k}" stroke-dasharray="${6 * k} ${5 * k}"/><circle class="s${i % 2}" cx="${x}" cy="${y}" r="${3.5 * k}"/>`; }).join(''); }
  }
  const count = {}; for (const b of B) for (const c of b.cc) count[modern(c)] = (count[modern(c)] || 0) + 1;

  // ---- preview card
  const sidesOf = b => b.cc ? Object.values(b.sides).map(s => `<span>${s.countries.map(c => flagLink(c, 13)).join('')} ${esc(s.zh)}</span>`).join('<i>對</i>') : b.sides.map(s => `<span>${esc(s.name)}</span>`).join('<i>對</i>');
  function cardHTML(b) {
    if (b.type === 'todo') return `<b>${esc(b.title.zh)}</b><small>${b.date} · ${esc(b.location.name)}</small><p>${esc(b.why)}</p><button class="btn pri" data-todo="${b.id}">請 agent 新增</button>`;
    const atlas = b.type === 'atlas';
    return `<em class="${b.type}">${atlas ? '戰役地圖集' : '戰例重播'}</em><b>${esc(b.title.zh)}</b><small>${esc(b.date_label)}</small><div class="vs">${sidesOf(b)}</div><p>${esc((b.summary || '').slice(0, 90))}${(b.summary || '').length > 90 ? '…' : ''}</p><a class="btn pri" href="${atlas ? `${ATLAS}index.html#${b.id}` : `battle.html?id=${b.id}`}">${atlas ? '開啟戰役' : '播放'}</a>`;
  }
  function pickPin(g) {
    const c = $('card'); if (g.items.length === 1) { sel = g.items[0]; c.innerHTML = `<button class="x" aria-label="關閉">✕</button>${cardHTML(sel)}`; } else { sel = null; if (z.w > 90) { fly(g.x, g.y, Math.max(40, z.w / 3)); } c.innerHTML = `<button class="x" aria-label="關閉">✕</button><b>這一帶有 ${g.items.length} 筆</b><div class="many">${g.items.map(b => `<button data-pick="${b.type}:${b.id}"><i class="${b.type}"></i>${esc(b.title.zh)}<small>${b.y}</small></button>`).join('')}</div>`; }
    c.hidden = false; pins();
  }
  const focus = b => { const [x, y] = project(b.location.lng, b.location.lat); sel = b; $('card').innerHTML = `<button class="x" aria-label="關閉">✕</button>${cardHTML(b)}`; $('card').hidden = false; fly(x, y, Math.min(z.w, 420)); pins(); };
  $('card').addEventListener('click', e => { if (e.target.closest('.x')) { $('card').hidden = true; sel = null; pins(); } const p = e.target.closest('[data-pick]'); if (p) { const [t, id] = p.dataset.pick.split(':'); focus([...B, ...A, ...TODO].find(b => b.type === t && b.id === id)); } });

  // ---- facets
  const TABS = { country: '國家', war: '戰爭', weapon: '武器' };
  const tally = (list, f) => { const o = {}; for (const b of list) for (const k of f(b)) (o[k] ??= []).push(b); return Object.entries(o).sort((a, b) => b[1].length - a[1].length); };
  function facets() {
    $('tabs').innerHTML = Object.entries(TABS).map(([k, l]) => `<button data-tab="${k}" aria-pressed="${k === tab}">依${l}</button>`).join('');
    let h = '';
    if (tab === 'country') h = tally(B.filter(b => ok(b, 'c')), b => [...new Set(b.cc.map(modern))]).map(([c, l]) => `<button class="fc" data-set="c" data-v="${c}" aria-pressed="${!!F.c && modern(F.c) === c}">${flag(c, 26)}<span><b>${esc(country(c))}</b><small>${l.length} 場</small></span></button>`).join('');
    if (tab === 'war') h = tally(B.filter(b => ok(b, 'war')), b => [b.war.id]).map(([w, l]) => `<button class="fc" data-set="war" data-v="${w}" aria-pressed="${F.war === w}"><span><b>${esc(l[0].war.zh)}</b><small>${l.length} 場 · ${Math.min(...l.map(b => b.y))}${l.length > 1 ? '–' + Math.max(...l.map(b => b.y)) : ''}</small></span></button>`).join('');
    if (tab === 'weapon') h = tally(B.filter(b => ok(b, 'w')), b => b.weapons.filter(w => WN[w])).map(([w, l]) => `<button class="fc sm" data-set="w" data-v="${w}" aria-pressed="${F.w === w}"><b>${esc(WN[w])}</b><small>${l.length}</small></button>`).join('');
    $('facets').innerHTML = h || '<p class="mut">目前的篩選沒有對應項目</p>';
    const act = [F.c && ['c', country(F.c)], F.war && ['war', B.find(b => b.war.id === F.war)?.war.zh || F.war], F.w && ['w', WN[F.w] || F.w], F.y0 && ['y', F.y0 === 1 ? `${F.y1} 年以前` : `${F.y0}–${F.y1}`], F.q && ['q', `「${F.q}」`]].filter(Boolean);
    $('active').innerHTML = act.map(([k, l]) => `<button class="btn" data-clear="${k}">${esc(l)} ✕</button>`).join('') + (act.length > 1 ? '<button class="btn" data-clear="all">全部清除</button>' : '');
  }
  // ---- decades: click one, or drag across several
  const DEC = [[1, 1899, '1900 前'], ...Array.from({ length: 13 }, (_, i) => [1900 + i * 10, 1909 + i * 10, `${1900 + i * 10}s`])]; let d0 = null, moved = false;
  function years() {
    const on = [...(show.battle ? B : []), ...(show.atlas ? A : [])].filter(b => ok(b, 'y')), n = DEC.map(([a, b]) => on.filter(x => x.y >= a && x.y <= b)), mx = Math.max(1, ...n.map(l => l.length));
    $('years').innerHTML = DEC.map(([a, b, l], i) => { const p = n[i].filter(x => x.type === 'battle').length, q = n[i].length - p, in_ = F.y0 && a >= F.y0 && b <= F.y1; return `<button data-d="${i}" aria-pressed="${!!in_}" aria-label="${l}，戰例 ${p}，戰役 ${q}"><span class="col"><i class="atlas" style="height:${q / mx * 46}px"></i><i class="battle" style="height:${p ? Math.max(6, p / mx * 46) : 0}px"></i></span>${l}</button>`; }).join('');
  }
  const paint = i => document.querySelectorAll('#years button').forEach((b, k) => b.setAttribute('aria-pressed', k >= Math.min(d0, i) && k <= Math.max(d0, i)));
  $('years').addEventListener('pointerdown', e => { const b = e.target.closest('[data-d]'); if (b) { d0 = +b.dataset.d; moved = false; } });
  $('years').addEventListener('pointermove', e => { if (d0 == null) return; const b = document.elementFromPoint(e.clientX, e.clientY)?.closest?.('#years [data-d]'); if (b && +b.dataset.d !== d0) moved = true; if (b && moved) paint(+b.dataset.d); });
  const span = (a, b) => { const [i, j] = [Math.min(a, b), Math.max(a, b)], y0 = DEC[i][0], y1 = DEC[j][1]; set(F.y0 === y0 && F.y1 === y1 ? { y0: null, y1: null } : { y0, y1 }); };
  addEventListener('pointerup', e => { if (d0 == null) return; const b = document.elementFromPoint(e.clientX, e.clientY)?.closest?.('#years [data-d]'), a = d0; d0 = null; if (moved) span(a, b ? +b.dataset.d : a); });
  addEventListener('pointercancel', () => { d0 = null; });
  $('years').addEventListener('click', e => { const b = e.target.closest('[data-d]'); if (b && !moved) span(+b.dataset.d, +b.dataset.d); moved = false; });

  // ---- results
  function draw() {
    const list = B.filter(b => ok(b)), at = A.filter(b => !F.w && !F.war && ok(b)), td = TODO.filter(b => !F.w && !F.war && ok(b));
    shown = [...(show.todo ? td : []), ...(show.atlas ? at : []), ...(show.battle ? list : [])];
    $('layers').innerHTML = [['battle', '戰例重播', list.length], ['atlas', '戰役地圖集', at.length], ['todo', '待新增', td.length]].map(([k, l, n]) => `<button data-layer="${k}" aria-pressed="${show[k]}"><i class="${k}"></i>${l} ${n}</button>`).join('');
    const mx = Math.max(1, ...Object.values(count)), hot = new Set(F.c ? [modern(F.c)] : []);
    land.querySelectorAll('[data-c]').forEach(p => { const n = count[p.dataset.c]; p.style.fill = n ? `color-mix(in srgb, var(--acc) ${Math.round(25 + n / mx * 40)}%, var(--land))` : ''; p.classList.toggle('sel', hot.has(p.dataset.c)); });
    $('grid').innerHTML = list.map(b => `<article class="bc" data-id="${b.id}"><a href="battle.html?id=${b.id}" class="pic" aria-label="播放 ${esc(b.title.zh)}">${artTag(`battles/${b.id}/cover`, b.title.zh) || artTag(`battles/${b.id}/hit`, b.title.zh) || mini(b)}<span class="go">▶ 播放</span></a><div class="tx"><h2><a href="battle.html?id=${b.id}">${esc(b.title.zh)}</a></h2><small>${esc(b.date_label)} · ${esc(b.war.zh)}</small><div class="vs">${sidesOf(b)}</div><p>${esc(b.result)}</p><div class="nums">${b.tiles.slice(0, 4).map(t => `<span><b>${esc(t.value)}</b>${esc(t.label.split(' ')[0])}</span>`).join('')}</div><button class="btn" data-map="${b.id}">在地圖上看</button></div></article>`).join('') + `<button class="bc new" id="add2"><b>＋</b>新增戰例<small>複製指令給 agent，或貼上 JSON</small></button>`;
    $('wish').innerHTML = td.length ? `<h2>待新增</h2><div class="wish">${td.map(b => `<div class="wi"><b>${esc(b.title.zh)}</b><small>${b.date} · ${b.countries.map(country).join(' 對 ')}</small><p>${esc(b.why)}</p><button class="btn" data-todo="${b.id}">請 agent 新增</button></div>`).join('')}</div>` : '';
    if ($('q').value !== F.q) $('q').value = F.q;
    if (sel && !shown.includes(sel)) sel = null; if (!sel) $('card').hidden = true;
    facets(); years(); pins();
  }
  function mini(b) { const [x, y] = project(b.location.lng, b.location.lat); return `<svg viewBox="${x - 60} ${y - 34} 120 68"><rect x="${x - 60}" y="${y - 34}" width="120" height="68" fill="var(--sea)"/>${G.filter(g => g.box[0] < x + 60 && g.box[2] > x - 60 && g.box[1] < y + 34 && g.box[3] > y - 34).map(g => `<path d="${g.d}" fill="var(--land)"/>`).join('')}<circle cx="${x}" cy="${y}" r="3" fill="var(--acc)"/></svg>`; }

  // ---- events
  document.addEventListener('click', e => {
    const t = s => e.target.closest(s); let b;
    if ((b = t('[data-todo]'))) { const w = TODO.find(x => x.id === b.dataset.todo); return openAdd('battles', { preset: { id: w.id, zh: w.title.zh, en: w.title.en, date: w.date } }); }
    if (t('#add,#add2')) return openAdd('battles');
    if ((b = t('[data-tab]'))) { tab = b.dataset.tab; write(); return facets(); }
    if ((b = t('[data-set]'))) { const k = b.dataset.set, v = b.dataset.v; set({ [k]: F[k] === v ? '' : v }); if (k === 'c') F.c ? toCountry(F.c) : home(); return; }
    if ((b = t('[data-clear]'))) { const k = b.dataset.clear; set(k === 'all' ? { c: '', w: '', war: '', q: '', y0: null, y1: null } : k === 'y' ? { y0: null, y1: null } : { [k]: '' }); if (k === 'c' || k === 'all') home(); return; }
    if ((b = t('[data-layer]'))) { show[b.dataset.layer] = !show[b.dataset.layer]; return draw(); }
    if ((b = t('[data-map]'))) { focus(B.find(x => x.id === b.dataset.map)); svgEl.scrollIntoView({ block: 'center', behavior: 'smooth' }); return; }
    if ((b = t('.zb [data-z]'))) return b.dataset.z === '0' ? home() : zoomAt(b.dataset.z === 'in' ? 1.6 : 1 / 1.6);
    if (t('#rand') && B.length) location.href = `battle.html?id=${B[Math.floor(Math.random() * B.length)].id}`;
  });
  const toCountry = c => { const g = byIso[modern(c)]; if (g) fly((g.box[0] + g.box[2]) / 2, (g.box[1] + g.box[3]) / 2, clamp(Math.max(g.box[2] - g.box[0], (g.box[3] - g.box[1]) * 2) * 2.6, 160, VIEW.w)); };
  let qt; $('q').addEventListener('input', e => { clearTimeout(qt); qt = setTimeout(() => set({ q: e.target.value.trim() }), 150); });
  svgEl.addEventListener('wheel', e => { e.preventDefault(); zoomAt(e.deltaY < 0 ? 1.2 : 1 / 1.2, e.clientX, e.clientY); }, { passive: false });
  const P = new Map(); let drag = 0, pinch = 0;
  svgEl.addEventListener('pointerdown', e => { cancelAnimationFrame(anim); P.set(e.pointerId, [e.clientX, e.clientY]); if (P.size === 1) drag = 0; });
  svgEl.addEventListener('pointermove', e => {
    const o = P.get(e.pointerId); if (!o) return tip(e); const dx = e.clientX - o[0], dy = e.clientY - o[1]; P.set(e.pointerId, [e.clientX, e.clientY]);
    if (P.size === 2) { const [a, c] = [...P.values()], d = Math.hypot(a[0] - c[0], a[1] - c[1]); if (pinch) zoomAt(d / pinch, (a[0] + c[0]) / 2, (a[1] + c[1]) / 2); pinch = d; drag = 9; return; }
    drag += Math.abs(dx) + Math.abs(dy); if (drag < 5) return; if (!svgEl.hasPointerCapture(e.pointerId)) svgEl.setPointerCapture(e.pointerId); $('tip').hidden = true; const k = scale(); z.x -= dx * k; z.y -= dy * k; apply();
  });
  const press = el => { const g = el.closest?.('[data-g]'), c = el.closest?.('[data-c]'); if (g) pickPin(groups[+g.dataset.g]); else if (c) { const v = c.dataset.c, off = F.c && modern(F.c) === v; set({ c: off ? '' : v }); off ? home() : toCountry(v); } };
  svgEl.addEventListener('pointerup', e => { P.delete(e.pointerId); if (P.size < 2) pinch = 0; if (drag < 5) press(e.target); });
  svgEl.addEventListener('pointercancel', e => { P.delete(e.pointerId); pinch = 0; });
  svgEl.addEventListener('pointerleave', () => { $('tip').hidden = true; });
  svgEl.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); press(e.target); } });
  function tip(e) {
    const g = e.target.closest?.('[data-g]'), c = e.target.closest?.('[data-c]'), el = $('tip'); if (!g && !c) { el.hidden = true; return; }
    if (g) { const it = groups[+g.dataset.g]?.items; if (!it) return; el.innerHTML = it.slice(0, 5).map(b => `<b>${esc(b.title.zh)}</b> ${b.y}`).join('<br>') + (it.length > 5 ? `<br>還有 ${it.length - 5} 筆` : ''); }
    else el.innerHTML = `${flag(c.dataset.c, 12)} <b>${esc(country(c.dataset.c))}</b> ${count[c.dataset.c] ? `參戰 ${count[c.dataset.c]} 場` : '還沒有戰例'}`;
    el.hidden = false; const r = svgEl.parentElement.getBoundingClientRect(); el.style.left = clamp(e.clientX - r.left + 14, 8, r.width - el.offsetWidth - 8) + 'px'; el.style.top = clamp(e.clientY - r.top + 14, 8, r.height - el.offsetHeight - 8) + 'px';
  }
  new ResizeObserver(apply).observe(svgEl);
  const wantAdd = location.hash === '#add'; if (!wantAdd) read();
  addEventListener('hashchange', () => { if (location.hash === '#add') return openAdd('battles'); read(); draw(); });
  apply(); draw(); if (F.c) toCountry(F.c); if (wantAdd) openAdd('battles');
  document.body.dataset.ready = '1';
} catch (e) { console.error(e); $('grid').innerHTML = `<p>資料讀取失敗，請重新整理。<br><small>${esc(e.message)}</small></p>`; }
