// 看盤 tab: controls, candles, attribution, and the plate appearances behind one candle.
import './scene.js';
const {sign, num, el, day, svg: canvas} = KL, P = () => dash.params(), all = (q) => document.querySelectorAll(q);
const FAC = [['tal', '實力'], ['opp_', '對手'], ['plt', '左右手'], ['rol', '輪次'], ['pk', '球場'], ['hom', '主客場'], ['wea', '天氣'], ['dfn', '守備'], ['form', '狀態'], ['luck', '手氣']], FLOW = ['idx', 'brl', 'xw', 'disc'];
const PRICE = {idx: (v) => num(v, 2), brl: (v) => `${num(v, 1)}%`, xw: (v) => num(v, 3), raw: (v) => num(v, 3), v: (v) => num(v, 1), ev: (v) => num(v, 1), disc: (v) => sign(v, 1)};
const TICK = {idx: (v) => d3.format('~f')(v), brl: (v) => `${v}%`, xw: (v) => v.toFixed(2), raw: (v) => v.toFixed(1), v: (v) => `${v}`, ev: (v) => `${v}`, disc: (v) => sign(v, v % 1 ? 1 : 0)};
const move = (v) => sign(v, {idx: 2, xw: 3, raw: 3}[P().metric] ?? 1);
const span = (c) => (c.from === c.to ? day(c.from) : `${day(c.from)}–${day(c.to)}`);
const versus = (c) => (c.games > 1 ? `${c.games} 場` : c.opp ? `${c.home ? '主場' : '客場'}對${c.opp}` : '');
const names = (p) => (p.zh ? `${p.zh} ${p.name}` : p.name);
const cell = (n, source, field, where) => { n.dataset.source = source; n.dataset.field = field; n.dataset.where = where; return n; };
const PICKED = ['kchart', 'q', 'oneh', 'steps', 'parts', 'prewind', 'pas'];

// ---------- controls
const go = (patch, keep) => { if (!keep) KL.pick = null; KL.win = null; dash.setParams(patch); };
all('[data-side]').forEach((b) => b.addEventListener('click', () => {
  const g = dash.data('players'), side = b.dataset.side, id = Number(P().player); if (side === P().side) return;
  const same = g.status === 'ok' && g.data.some((r) => r.key === `${side}-${id}`); 
  const m = P().tag ? KL.members(P().tag) : null, fit = m && [...m].some((k) => k.startsWith(side)), B = dash.data('boardmeta'), has = B.status === 'ok' && B.data.some((r) => r.id === `${side}-${P().board}`);
  go({side, player: same ? id : side === 'bat' ? 660271 : 808967, ...(P().tag && !fit ? {tag: ''} : {}), ...(has ? {} : {board: 'luck'})});
}));
all('[data-metric]').forEach((s) => s.addEventListener('change', () => go({metric: s.value, ...(s.value === 'idx' ? {} : {pat: 'none'})}, true)));
all('[data-only]').forEach((b) => b.addEventListener('click', () => go(P().only ? {only: ''} : {only: b.dataset.only, pat: 'none'})));
all('[data-period]').forEach((b) => b.addEventListener('click', () => go({period: b.dataset.period, ...(b.dataset.period === 'd' ? {} : {pat: 'none'})})));
all('[data-range]').forEach((b) => b.addEventListener('click', () => go({range: b.dataset.range}, true)));
all('[data-pat]').forEach((s) => s.addEventListener('change', () => go({pat: s.value}, true)));
all('[data-preset]').forEach((b) => b.addEventListener('click', () => go({fac: b.dataset.preset, metric: 'idx'}, true)));
all('[data-fac]').forEach((c) => c.addEventListener('change', () => { const on = [...all('[data-fac]')].filter((x) => x.checked).map((x) => x.dataset.fac).join(''); go({fac: on || '-', metric: 'idx'}, true); }));
all('[data-season]').forEach((s) => { s.replaceChildren(...dash.seasons.map((y) => { const o = el('option', '', `${y} 年`); o.value = y; return o; })); s.hidden = dash.seasons.length < 2; s.addEventListener('change', () => go({season: Number(s.value), sit: ''})); });
const press = (q, on) => all(q).forEach((b) => b.setAttribute('aria-pressed', String(on(b))));
dash.onData(() => {
  const p = P(), daily = p.period === 'd', index = p.metric === 'idx', wide = (document.querySelector('.kl')?.clientWidth || 1000) >= 640, pl = KL.player();
  press('[data-side]', (b) => b.dataset.side === p.side); press('[data-period]', (b) => b.dataset.period === p.period); press('[data-only]', (b) => b.dataset.only === p.only);
  press('[data-range]', (b) => !KL.win && b.dataset.range === (p.range === 'auto' ? (wide ? 'all' : '60') : String(p.range)));
  press('[data-preset]', (b) => index && b.dataset.preset === String(p.fac));
  all('[data-metric]').forEach((s) => { s.hidden = s.dataset.metric !== p.side; s.value = p.metric; });
  all('[data-season]').forEach((s) => { s.value = p.season; });
  all('[data-pat]').forEach((s) => { s.disabled = !(daily && index && !p.only); s.value = p.pat; });
  all('[data-fac]').forEach((c) => { c.checked = String(p.fac).includes(c.dataset.fac); });
  all('[data-for]').forEach((n) => { n.hidden = n.dataset.for !== p.side; });
  const when = {pattern: daily && index && !p.only && p.pat !== 'none', daily, index, other: !index, weekly: p.period === 'w', monthly: p.period === 'm'}; all('[data-when]').forEach((n) => { if (n.dataset.when in when) n.hidden = !when[n.dataset.when]; });
  all('#kl-q').forEach((q) => { if (document.activeElement !== q && pl) q.value = names(pl); });
});

dash.draw('asof', (n) => { const g = dash.data('season'), r = g.status === 'ok' ? g.data[0] : null; n.textContent = r ? `updated: ${r.through.replaceAll('-', '/')}` : ''; });

// ---------- player search
const hits = (q) => {
  const g = dash.data('players'); if (g.status !== 'ok') return []; const s = q.trim().toLowerCase(), pool = g.data.filter((r) => r.side === P().side);
  const rank = (r) => { const en = r.name.toLowerCase(); return !s ? (r.zh ? 0 : 1) : r.zh.startsWith(s) || en.startsWith(s) ? 0 : en.split(' ').some((w) => w.startsWith(s)) ? 1 : r.team.toLowerCase() === s || r.team_zh.includes(s) ? 2 : [r.zh, en].some((x) => x.includes(s)) ? 3 : 9; };
  return pool.map((r) => [rank(r), r]).filter((x) => x[0] < 9).sort((a, b) => a[0] - b[0] || b[1].pa - a[1].pa).map((x) => x[1]);
};
let typed = '', cursor = 0;
const openHits = (on) => all('#kl-hits').forEach((u) => { u.hidden = !on; all('#kl-q').forEach((q) => { q.setAttribute('aria-expanded', String(on)); if (on) q.setAttribute('aria-activedescendant', `kl-hit-${cursor}`); else q.removeAttribute('aria-activedescendant'); }); if (on) dash.draw('hits'); });
const choose = (r) => { if (!r) return; openHits(false); all('#kl-q').forEach((q) => { q.value = names(r); q.blur(); }); go({player: r.id}); };
all('#kl-q').forEach((q) => {
  q.addEventListener('focus', () => { typed = ''; cursor = 0; q.select(); openHits(true); });
  q.addEventListener('input', () => { typed = q.value; cursor = 0; openHits(true); });
  q.addEventListener('blur', () => setTimeout(() => { openHits(false); const p = KL.player(); if (p) q.value = names(p); }, 180));
  q.addEventListener('keydown', (e) => {
    const n = hits(typed).length;
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); cursor = Math.max(0, Math.min(n - 1, cursor + (e.key === 'ArrowDown' ? 1 : -1))); openHits(true); } else if (e.key === 'Enter') { e.preventDefault(); choose(hits(typed)[cursor]); } else if (e.key === 'Escape') q.blur();
  });
});
dash.draw('hits', (ul) => {
  const list = hits(typed), count = el('li', 'kl-hitn', `${typed.trim() ? '符合' : '全部'} ${list.length} 位${P().side === 'bat' ? '打者' : '投手'}`); count.setAttribute('role', 'presentation');
  ul.replaceChildren(...(list.length ? [count, ...list.map((r, i) => {
    const li = el('li', `kl-hit${i === cursor ? ' is-on' : ''}`); li.id = `kl-hit-${i}`; li.setAttribute('role', 'option'); li.setAttribute('aria-selected', String(i === cursor));
    li.append(KL.badge(r.team, 'is-s'), el('span', '', names(r)), el('small', '', KL.pos(r.pos))); li.addEventListener('pointerdown', (e) => { e.preventDefault(); choose(r); }); return li;
  })] : [el('li', 'kl-hit', `找不到。本季打席不到 ${dash.data('season').data[0]?.need ?? 50} 的球員沒有收錄，也可以試試英文名或球隊`)]));
  const on = ul.querySelector('.is-on'); if (on) { const top = on.offsetTop - count.offsetHeight; if (top < ul.scrollTop) ul.scrollTop = top; else if (on.offsetTop + on.offsetHeight > ul.scrollTop + ul.clientHeight) ul.scrollTop = on.offsetTop + on.offsetHeight - ul.clientHeight; }
});
KL.open = (side, id, only = '') => { go({side, player: id, metric: 'idx', period: 'd', only, ...(only ? {pat: 'none'} : {})}); KL.tab('chart'); };

// ---------- quote strip
dash.draw('q', (n) => {
  const k = n.dataset.k, p = KL.player(), c = KL.focus(), f = KL.file(); n.classList.remove('is-up', 'is-dn'); if (!p) { n.textContent = '—'; return; }
  if (k === 'label') { n.textContent = p.label; return; } if (k === 'logo') { n.replaceChildren(KL.badge(p.team)); return; }
  if (!c) { n.textContent = '—'; return; }
  if (k === 'change') n.classList.add(c.change > 0 ? 'is-up' : c.change < 0 ? 'is-dn' : 'is-flat'); const s = cell(el('span', '', k === 'change' ? move(c.change) : PRICE[P().metric](c[k])), `k_${f}`, k, `key=${c.key}`); n.replaceChildren(...(k === 'change' ? [c.change > 0 ? '▲ ' : c.change < 0 ? '▼ ' : '', s] : [s]));
});

// ---------- tags of the player, and everyone else who carries the chosen one
dash.draw('ptags', (box) => { const p = KL.player(), D = KL.tagDefs(), T = p ? KL.tagsOf()?.get(p.key) : null; box.replaceChildren(); if (!D || !T) return; T.map((r) => r.tag).sort((a, b) => D.get(a).ord - D.get(b).ord).forEach((t) => box.append(KL.tag(t))); if (p.pa < KL.least()) box.append(el('span', 'kl-chip', '打席較少'), KL.help(`這一季只有 ${p.pa} 個打席，數字容易大起大落，僅供參考，也不列入排行榜。`)); });
let peerBy = 'all';
all('[data-peer]').forEach((b) => b.addEventListener('click', () => { peerBy = b.dataset.peer; press('[data-peer]', (n) => n === b); dash.draw('peers'); }));
const peerTag = () => { const p = KL.player(); if (!p) return ''; const t = String(P().tag ?? ''), m = t ? KL.members(t) : null; return m && [...m].some((k) => k.startsWith(p.side)) ? t : `team-${p.team}`; };
dash.draw('peertag', (box) => { const t = peerTag(), d = t ? KL.tagDefs()?.get(t) : null; box.replaceChildren(); if (d) box.append(KL.tag(t, d[P().side])); });
KL.spark = (text, w = 64, h = 20) => { const v = text.split(' ').map(Number), up = v.at(-1) >= 100, x = d3.scaleLinear([0, v.length - 1], [1, w - 1]), y = d3.scaleLinear(d3.extent([...v, 100]), [h - 2, 2]), s = d3.create('svg').attr('width', w).attr('height', h).attr('class', `kl-sparkbox ${up ? 'is-up' : 'is-dn'}`).attr('aria-hidden', 'true'); s.append('line').attr('class', 'kl-grid-l').attr('x2', w).attr('y1', y(100)).attr('y2', y(100)); s.append('path').attr('class', 'kl-spark').attr('d', d3.line().x((d, i) => x(i)).y(y)(v)); return s.node(); };
dash.draw('peers', (ol) => {
  const p = KL.player(), g = dash.data('boards'), m = KL.members(peerTag()); ol.replaceChildren(); if (!p || g.status !== 'ok' || !m) return;
  const R = g.data.filter((r) => r.side === p.side && m.has(r.key)).sort((a, b) => b[peerBy] - a[peerBy]), at = R.findIndex((r) => r.key === p.key), show = R.slice(0, 40); if (at >= 40) show.push(R[at]);
  let cur = null; show.forEach((r) => { const li = el('li', r.key === p.key ? 'is-cur' : ''), b = el('button', 'kl-link', r.label); if (r.key === p.key) cur = li; b.type = 'button'; b.addEventListener('click', () => go({player: r.id})); li.append(el('span', 'kl-no', String(R.indexOf(r) + 1)), b, KL.spark(r.spark), cell(el('b', r[peerBy] >= .05 ? 'is-up' : r[peerBy] <= -.05 ? 'is-dn' : '', sign(r[peerBy], 1)), 'boards', peerBy, `key=${r.key}`)); ol.append(li); });
  if (R.length > show.length) ol.append(el('li', 'kl-more', `共 ${R.length} 位，只列前 40 位`));
  if (cur) ol.scrollTop = Math.max(0, cur.offsetTop - ol.offsetTop - ol.clientHeight / 2);
});

// ---------- the candle chart
const SUB = {
  bat: [['wind', '盤前風向', 1, '領先', '開打前就知道的順逆風：對手先發與牛棚、左右手、球場、主客場、天氣、守備，各有權重。正數代表這場收紅 K 的機率比平常高幾個百分點。'], ['tension', '場面張力', 0, '當下', '越高，代表那場的打席越左右勝負。'], ['luck_recent', '手氣', 1, '落後', '近 10 場的手氣相加，單位是分，負的就是手背。它猜不到下一場。'], ['mind', '急躁', 1, '落後', '近 10 場追打率和聯盟打者的差距，單位是百分點。為正，代表比聯盟打者更會追壞球。它猜不到下一場。'], ['body', '揮棒速度', 1, '落後', '近 5 場揮棒速度和本季之前的差距，單位是 mph。測過了，猜不到下一場。']],
  pit: [['wind', '盤前風向', 1, '領先', '開打前就知道的順逆風：對手打線、左右手、球場、主客場、天氣、守備，加上自己上一場的球速和近 5 場狀態，各有權重。正數代表這場收紅 K 的機率比平常高幾個百分點。'], ['body', '球速', 1, '領先', '這場速球和本季之前的差距，單位是 mph。慢 1.1 以上用實心標出：之後消失 20 天以上的比率是平常的兩倍多。'], ['tension', '場面張力', 0, '當下', '越高，代表那場面對的打席越左右勝負。'], ['luck_recent', '手氣', 1, '落後', '近 5 場的手氣相加，單位是分，負的就是手背。它猜不到下一場。'], ['mind', '躲閃', 1, '落後', '近 5 場好球帶率和聯盟投手的差距，單位是百分點。為正，代表同樣球數下更不敢投進好球帶。它猜不到下一場。']],
};
const BULL = ['hammer', 'bull_engulf', 'morning', 'soldiers', 'golden', 'rsi_lo', 'hi20', 'bb_lo', 'long_red'];
dash.draw('kchart', (box) => {
  if (KL.wait(box, 'players')) return; const f = KL.file(); if (!f || KL.wait(box, `k_${f}`)) return;
  const k = dash.data(`k_${f}`).data, p = P(), pl = KL.player(); box.replaceChildren(); if (!k.length) { box.append(el('p', 'kl-empty', '這位球員在這個指標上的資料不夠畫線。')); return; }
  const wrap = el('div', 'kl-plot'); wrap.dataset.source = `k_${f}`; box.append(wrap);
  const [a, b] = KL.view(k.length), D = k.slice(a, b), W = Math.max(280, box.clientWidth), small = W < 560, mr = small ? 46 : 54, main = small ? 240 : 320, sub = small ? 28 : 34, head = 18, gap = 10, top = 8;
  const H = top + main + 5 * (head + sub + gap) + 20, step = (W - mr) / D.length, bw = Math.max(1.6, Math.min(16, step * .68)), cx = (i) => step * (i + .5), fmt = PRICE[p.metric];
  const lo = d3.min(D, (d) => Math.min(d.low, d.ma_short ?? d.low, d.ma_long ?? d.low)), hi = d3.max(D, (d) => Math.max(d.high, d.ma_short ?? d.high, d.ma_long ?? d.high)), pad = (hi - lo || 1) * .06, y = d3.scaleLinear([lo - pad, hi + pad], [top + main, top]);
  const s = canvas(W, H, `${pl.label} 的 K 線，${D[0].from} 到 ${D.at(-1).to} 共 ${D.length} 根，收在 ${fmt(D.at(-1).close)}，區間最高 ${fmt(d3.max(D, (d) => d.high))}、最低 ${fmt(d3.min(D, (d) => d.low))}。左右方向鍵可換一根。`).attr('tabindex', 0);
  const pick = KL.picked(), pi = D.indexOf(pick), last = D.at(-1);
  if (pi >= 0) s.append('rect').attr('class', 'kl-band').attr('x', cx(pi) - Math.max(step, 7) / 2).attr('width', Math.max(step, 7)).attr('y', 0).attr('height', H - 18).attr('rx', 2);
  y.ticks(small ? 5 : 7).forEach((v) => { s.append('line').attr('class', 'kl-grid-l').attr('x2', W - mr).attr('y1', y(v)).attr('y2', y(v)); if (Math.abs(y(v) - y(last.close)) > 15) s.append('text').attr('class', 'kl-tick').attr('x', W - mr + 6).attr('y', y(v)).attr('dy', '.32em').text(TICK[p.metric](v)); });
  if (p.metric === 'idx' && lo < 100 && hi > 100) s.append('line').attr('class', 'kl-ref').attr('x2', W - mr).attr('y1', y(100)).attr('y2', y(100));
  const months = D.flatMap((d, i) => (i && d.from.slice(0, 7) === D[i - 1].from.slice(0, 7) ? [] : [[cx(i) - step / 2, +d.from.slice(5, 7)]]));
  months.forEach(([x, m], j) => { if (j) s.append('line').attr('class', 'kl-grid-l').attr('x1', x).attr('x2', x).attr('y1', top).attr('y2', H - 18); if ((months[j + 1]?.[0] ?? W - mr + 20) - x > 34) s.append('text').attr('class', 'kl-tick').attr('x', x + 3).attr('y', H - 4).text(`${m} 月`); });
  // candles
  const col = (d) => (d.close > d.open ? 'is-up' : d.close < d.open ? 'is-dn' : 'is-flat'), g = s.append('g').selectAll('g').data(D).join('g').attr('class', col).attr('transform', (d, i) => `translate(${cx(i)},0)`), ht = (d) => Math.abs(y(d.open) - y(d.close));
  g.append('line').attr('class', 'kl-wick').attr('y1', (d) => y(d.high)).attr('y2', (d) => y(d.low));
  g.append('rect').attr('class', (d) => (d.close > d.open && ht(d) >= 5 && bw >= 4 ? 'kl-body is-open' : 'kl-body')).attr('x', -bw / 2).attr('width', bw).attr('y', (d) => y(Math.max(d.open, d.close))).attr('height', (d) => Math.max(1.4, ht(d)));
  [['ma_short', 'kl-ma1'], ['ma_long', 'kl-ma2']].forEach(([key, cls]) => s.append('path').attr('class', `kl-ma ${cls}`).attr('d', d3.line().defined((d) => d[key] != null).x((d, i) => cx(i)).y((d) => y(d[key]))(D)));
  const ly = y(last.close); s.append('rect').attr('class', `kl-tag ${col(last)}`).attr('x', W - mr + 1).attr('y', ly - 9).attr('width', mr - 2).attr('height', 18).attr('rx', 3); s.append('text').attr('class', 'kl-tagt').attr('x', W - mr / 2).attr('y', ly).attr('dy', '.34em').attr('text-anchor', 'middle').text(p.metric === 'idx' ? num(last.close, 1) : fmt(last.close));
  if (p.pat !== 'none') D.forEach((d, i) => { if (!d.pats.split(' ').includes(p.pat)) return; const bull = BULL.includes(p.pat), v = bull ? y(d.low) + 5 : y(d.high) - 5; s.append('path').attr('class', 'kl-flag').attr('d', `M${cx(i)},${v}l-5,${bull ? 9 : -9}h10z`); });
  // five small panels under the price: the leading ones first
  let py = top + main; const heads = [];
  SUB[p.side].forEach(([key, label, signed, kind, why]) => {
    py += gap; const y0 = py + head, y1 = y0 + sub, m = d3.max(D, (d) => (d[key] == null ? 0 : Math.abs(d[key]))) || 1, v = signed ? d3.scaleLinear([-m, m], [y1, y0]) : d3.scaleLinear([0, m], [y1, y0]), z = v(0), slow = key === 'body' && p.side === 'pit';
    const h = el('div', 'kl-shead'), v0 = el('b'); h.style.top = `${py - 2}px`; h.append(el('span', '', label), v0, KL.mark({領先: 'lead', 當下: 'now', 落後: 'lag'}[kind], `${kind}指標`, `kl-kind${kind === '領先' ? ' is-lead' : ''}`, 11), KL.help(`${kind}指標：${why}`)); heads.push([key, v0, signed, h]);
    s.append('line').attr('class', 'kl-axis').attr('x2', W - mr).attr('y1', z).attr('y2', z); s.append('text').attr('class', 'kl-tick').attr('x', W - mr + 6).attr('y', y0 + 5).text(signed ? sign(m, m < 10 ? 1 : 0) : num(m, 0)); if (signed) s.append('text').attr('class', 'kl-tick').attr('x', W - mr + 6).attr('y', y1 + 3).text(sign(-m, m < 10 ? 1 : 0));
    s.append('g').selectAll('rect').data(D).join('rect').attr('class', (d) => `kl-bar ${signed ? (d[key] >= 0 ? 'is-up' : 'is-dn') : col(d)}${slow && !(d[key] <= -1.1) ? ' is-soft' : ''}`).attr('x', (d, i) => cx(i) - bw / 2).attr('width', bw).attr('y', (d) => (d[key] == null ? z : Math.min(z, v(d[key])))).attr('height', (d) => (d[key] == null ? 0 : Math.max(.8, Math.abs(v(d[key]) - z))));
    py = y1;
  });
  const headText = (d) => heads.forEach(([key, t, signed]) => { t.textContent = d[key] == null ? '—' : signed ? sign(d[key], 1) : num(d[key], 1); }), rest = KL.chosen() ?? last; headText(rest);
  // crosshair, tooltip, click and arrow keys
  const cross = s.append('line').attr('class', 'kl-cross').attr('y1', top).attr('y2', H - 18).attr('visibility', 'hidden'); wrap.append(s.node(), ...heads.map((h) => h[3])); const tip = KL.tip(wrap);
  const at = (e) => Math.max(0, Math.min(D.length - 1, Math.floor((e.clientX - s.node().getBoundingClientRect().left) / step)));
  const show = (i) => {
    const d = D[i]; cross.attr('x1', cx(i)).attr('x2', cx(i)).attr('visibility', 'visible'); headText(d);
    tip.show(cx(i), y((d.high + d.low) / 2), (t) => {
      t.append(el('strong', '', `${span(d)} ${versus(d)}`)); KL.line(t, '開／收', `${fmt(d.open)} → ${fmt(d.close)}`); KL.line(t, '高／低', `${fmt(d.high)}／${fmt(d.low)}`); KL.line(t, '漲跌', move(d.change));
      FAC.map(([q, n]) => [n, d[q]]).sort((m, n) => Math.abs(n[1]) - Math.abs(m[1])).slice(0, 2).forEach(([n, v]) => KL.line(t, n, `${sign(v, 2)} 分`)); if (d.wind != null) KL.line(t, '盤前風向', sign(d.wind, 1)); if (d.barrels) KL.line(t, p.side === 'bat' ? 'Barrel' : '被 Barrel', `${d.barrels} 球`);
    });
  };
  const set = (i) => { KL.pick = D[Math.max(0, Math.min(D.length - 1, i))].key; PICKED.forEach((n) => dash.draw(n)); document.querySelector('[data-draw="kchart"] svg')?.focus({preventScroll: true}); };
  s.on('pointermove', (e) => { if (e.pointerType !== 'touch') show(at(e)); }).on('pointerleave', () => { cross.attr('visibility', 'hidden'); tip.hide(); headText(rest); }).on('click', (e) => set(at(e)))
    .on('keydown', (e) => { if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return; e.preventDefault(); set((pi < 0 ? D.length - 1 : pi) + (e.key === 'ArrowRight' ? 1 : -1)); });
});

// ---------- season overview with a draggable window
dash.draw('kover', (box) => {
  const f = KL.file(), g = f ? dash.data(`k_${f}`) : null; box.replaceChildren(); if (!g || g.status !== 'ok' || g.data.length < 12 || P().period !== 'd') return;
  const k = g.data, W = Math.max(280, box.clientWidth), mr = W < 560 ? 46 : 54, H = 38, x = d3.scaleLinear([0, k.length], [0, W - mr]), y = d3.scaleLinear(d3.extent(k, (d) => d.close), [H - 5, 5]);
  const wrap = el('div'); wrap.dataset.source = `k_${f}`; const s = canvas(W, H, '整季縮圖，拖曳方框可選擇上方要看的區間。'); s.append('path').attr('class', 'kl-mini').attr('d', d3.area().x((d, i) => x(i + .5)).y0(H).y1((d) => y(d.close))(k));
  const brush = d3.brushX().extent([[0, 1], [W - mr, H - 1]]).on('brush end', (e) => { if (!e.sourceEvent) return; if (!e.selection) KL.win = null; else { const [m, n] = e.selection.map(x.invert); if (n - m < 5) return; KL.win = [Math.round(m), Math.round(n)]; } press('[data-range]', () => false); dash.draw('kchart'); if (e.type === 'end') PICKED.slice(1).forEach((n) => dash.draw(n)); });
  s.append('g').attr('class', 'kl-brush').call(brush).call(brush.move, KL.view(k.length).map(x)); wrap.append(s.node()); box.append(wrap);
});

// ---------- attribution, which is also the factor switchboard
const totals = () => { const f = KL.file(); if (!f) return [null, f]; const g = dash.data(`sum_${f}`); return [g.status === 'ok' ? g.data[0] ?? null : null, f]; };
const bar = (box, v, m) => { const W = box.clientWidth || 84, H = 12, x = d3.scaleLinear([-m, m], [1, W - 1]), s = d3.create('svg').attr('width', W).attr('height', H).attr('aria-hidden', 'true'); s.append('line').attr('class', 'kl-axis').attr('x1', x(0)).attr('x2', x(0)).attr('y2', H); s.append('rect').attr('class', `kl-bar ${v >= 0 ? 'is-up' : 'is-dn'}`).attr('x', Math.min(x(0), x(v))).attr('width', Math.max(1, Math.abs(x(v) - x(0)))).attr('y', 2).attr('height', H - 4).attr('rx', 1.5); box.replaceChildren(s.node()); };
dash.draw('fval', (n) => { const [t, f] = totals(); if (!t) { n.textContent = '—'; return; } n.replaceChildren(cell(el('span', '', sign(t[n.dataset.k], 1)), `sum_${f}`, n.dataset.k, `id=${t.id}`)); });
dash.draw('fbar', (n) => { const [t] = totals(); if (!t) { n.replaceChildren(); return; } bar(n, t[n.dataset.k], d3.max(FAC, ([k]) => Math.abs(t[k])) || 1); });
dash.draw('fname', (n) => { const p = KL.player(); n.textContent = !p ? '—' : p.zh || ` ${p.name} `; });
KL.parts = (r, src, where) => {
  const ul = el('ul', 'kl-parts'), m = d3.max(FAC, ([k]) => Math.abs(r[k])) || 1;
  [...FAC, ['total', '合計']].forEach(([k, n]) => { const li = el('li', k === 'total' ? 'is-sum' : ''), b = el('span', 'kl-pbar'); if (k !== 'total') { b.dataset.v = r[k]; b.dataset.m = m; } li.append(el('span', '', n), b, cell(el('b', '', sign(r[k], 2)), src, k, where)); ul.append(li); }); return ul;
};
KL.bars = (box) => box.querySelectorAll('.kl-pbar[data-v]').forEach((b) => bar(b, +b.dataset.v, +b.dataset.m));

// ---------- pattern evidence beside the chart
const evid = () => { const g = dash.data('signals'); return g.status === 'ok' ? g.data.find((r) => r.id === `${P().side}-${P().pat}`) : null; };
dash.draw('pv', (n) => { const r = evid(), k = n.dataset.f; if (!r) { n.textContent = '—'; return; } n.replaceChildren(cell(el('span', '', k === 'n' ? d3.format(',')(r.n) : k === 'q' ? num(r.q, 2) : k === 'name' ? r.name : sign(r[k], 1)), 'signals', k, `id=${r.id}`)); });
dash.draw('pcount', (n) => { n.textContent = String(KL.candles().filter((c) => c.pats.split(' ').includes(P().pat)).length); });

// ---------- one candle, taken apart
const mine = () => { const c = KL.picked(), f = KL.file(); if (!c || !f) return {}; const g = dash.data(`pa_${f}`); return {c, f, rows: g.status === 'ok' ? KL.rowsFor(g.data).filter((r) => r.game >= c.first && r.game <= c.last) : []}; };
// the wind before the first pitch, factor by factor
const PRE = [['w_sp', '對手先發', '對手打線'], ['w_pen', '對手牛棚'], ['w_hand', '左右手'], ['w_park', '球場'], ['w_home', '主客場'], ['w_wea', '天氣'], ['w_dfn', '對手守備', '隊友守備'], ['w_vel', '', '上場球速'], ['w_form', '', '近 5 場狀態']];
dash.draw('prewind', (box) => {
  const c = KL.picked(), f = KL.file(); box.replaceChildren(); if (!c || !f) return; if (c.wind == null) { box.append(el('p', 'kl-empty', '這場他沒有先發，不算盤前風向。')); return; }
  const pit = P().side === 'pit', R = PRE.filter(([k]) => c[k] != null), m = d3.max(R, ([k]) => Math.abs(c[k])) || 1, ul = el('ul', 'kl-parts is-wide');
  [...R, ['wind', '合計']].forEach(([k, a, b]) => { const li = el('li', k === 'wind' ? 'is-sum' : ''), g = el('span', 'kl-pbar'); if (k !== 'wind') { g.dataset.v = c[k]; g.dataset.m = m; } li.append(el('span', '', (pit && b) || a), g, cell(el('b', '', sign(c[k], 1)), `k_${f}`, k, `key=${c.key}`)); ul.append(li); }); box.append(ul); KL.bars(box);
});
// what each opponent has been worth this season
dash.draw('vs', (box) => {
  const f = KL.file(); box.replaceChildren(); if (!f) return; const g = dash.data(`vs_${f}`); if (g.status !== 'ok') return; const m = d3.max(g.data, (r) => Math.abs(r.total)) || 1;
  g.data.forEach((r) => { const t = el('div', `kl-tile ${r.total >= .05 ? 'is-pos' : r.total <= -.05 ? 'is-neg' : ''}`); t.style.setProperty('--p', `${Math.round(5 + 30 * Math.abs(r.total) / m)}%`); t.append(KL.badge(r.opp), cell(el('b', '', sign(r.total, 1)), `vs_${f}`, 'total', `opp=${r.opp}`), el('small', '', `${r.opp} ${r.games} 場`)); box.append(t); });
});
dash.draw('steps', (box) => {
  const f = KL.file(); if (!f) return; if (KL.wait(box, `k_${f}`)) return; const {c, rows} = mine(); box.replaceChildren(); if (!c) return;
  const flow = FLOW.includes(P().metric), daily = P().period === 'd', fmt = PRICE[P().metric], V = c.steps.split(' ').map((q, i) => ({i, v: q === '' ? null : +q, r: daily ? rows[i] : null}));
  let prev = c.open; V.forEach((d) => { d.from = flow ? prev : d.v; d.to = d.v ?? prev; if (d.v != null) prev = d.v; });
  const W = Math.max(260, box.clientWidth), small = W < 520, H = 220, ml = 4, mr = small ? 80 : 92, mb = 36, step = (W - ml - mr) / V.length, most = Math.max(...V.map((d) => (d.r ? KL.glyphs(d.r).length : 0))), mt = step >= 28 && step < most * 14 + 2 ? 8 + most * 14 : 22, bw = Math.min(28, step * .62), cx = (i) => ml + step * (i + .5), ext = [c.low, c.high], pad = (ext[1] - ext[0] || 1) * .08, y = d3.scaleLinear([ext[0] - pad, ext[1] + pad], [H - mb, mt]);
  const wrap = el('div', 'kl-plot'); wrap.dataset.source = `k_${f} pa_${f}`; const s = canvas(W, H, `這根 K 棒開 ${fmt(c.open)}、高 ${fmt(c.high)}、低 ${fmt(c.low)}、收 ${fmt(c.close)}，由 ${V.length} 個${daily ? '打席' : '比賽日'}累加而成。`);
  // open, high, low and close, nudged apart where they collide; equal levels share one label
  const lv = d3.groups([['高', c.high], ['低', c.low], ['開', c.open], ['收', c.close]], (d) => fmt(d[1])).map(([t, v]) => ({n: v.map((d) => d[0]).join('・'), t, y: y(v[0][1]), key: v.some((d) => '開收'.includes(d[0]))})).sort((m, n) => m.y - n.y);
  lv.forEach((d, i) => { d.at = Math.max(d.y, i ? lv[i - 1].at + 15 : 0); }); let max = H - mb + 8; for (let i = lv.length - 1; i >= 0; i--) { lv[i].at = Math.min(lv[i].at, max); max = lv[i].at - 15; }
  lv.forEach((d) => { s.append('line').attr('class', d.key ? 'kl-axis' : 'kl-grid-l').attr('x1', ml).attr('x2', W - mr + 4).attr('y1', d.y).attr('y2', d.y); s.append('text').attr('class', 'kl-lab').attr('x', W - mr + 8).attr('y', d.at).attr('dy', '.34em').text(`${d.n} ${d.t}`); });
  const live = V.filter((d) => d.v != null);
  if (flow) live.forEach((d) => { s.append('rect').attr('class', `kl-bar ${d.to > d.from ? 'is-up' : d.to < d.from ? 'is-dn' : 'is-flat'}`).attr('x', cx(d.i) - bw / 2).attr('width', bw).attr('y', y(Math.max(d.from, d.to))).attr('height', Math.max(1.4, Math.abs(y(d.from) - y(d.to)))); if (d.i + 1 < V.length) s.append('line').attr('class', 'kl-link-l').attr('x1', cx(d.i) + bw / 2).attr('x2', cx(d.i + 1) - bw / 2).attr('y1', y(d.to)).attr('y2', y(d.to)); });
  else { s.append('path').attr('class', 'kl-link-l').attr('d', d3.line().x((d) => cx(d.i)).y((d) => y(d.v))(live)); live.forEach((d) => s.append('circle').attr('class', 'kl-after').attr('cx', cx(d.i)).attr('cy', y(d.v)).attr('r', 4.5)); }
  if (step >= 28) V.forEach((d) => { const I = d.r && d.v != null ? KL.glyphs(d.r) : []; const up = step < I.length * 14 + 2; I.forEach((k, j) => s.append('g').attr('class', `kl-ic is-${k}`).attr('transform', `translate(${cx(d.i) + (up ? -.5 : j - I.length / 2) * 14},${y(Math.max(d.from, d.to)) - (flow ? 16 : 22) - (up ? j * 14 : 0)}) scale(.55)`).html(KL.ICON[k])); });
  if (step >= 32) V.forEach((d) => { if (d.r) s.append('text').attr('class', 'kl-tick').attr('x', cx(d.i)).attr('y', H - 18).attr('text-anchor', 'middle').text(d.r.event.replace(/^KL.*/, 'K')).attr('transform', d.r.event.startsWith('KL') ? `translate(${2 * cx(d.i)},0) scale(-1,1)` : null); });
  s.append('text').attr('class', 'kl-tick').attr('x', step >= 44 ? cx(0) : ml).attr('y', H - 3).attr('text-anchor', step >= 44 ? 'middle' : 'start').text(daily ? '第 1 打席' : '第 1 場'); if (V.length > 1 && W - ml - mr > 150) s.append('text').attr('class', 'kl-tick').attr('x', step >= 44 ? cx(V.length - 1) : W - mr).attr('y', H - 3).attr('text-anchor', step >= 44 ? 'middle' : 'end').text(`第 ${V.length} ${daily ? '打席' : '場'}`);
  wrap.append(s.node()); const tip = KL.tip(wrap); s.on('pointermove pointerdown', (e) => { const i = Math.max(0, Math.min(V.length - 1, Math.floor((e.clientX - s.node().getBoundingClientRect().left - ml) / step))), d = V[i]; tip.show(cx(i), y(d.to), (t) => { t.append(el('strong', '', d.r ? `${d.r.inning} 局 對 ${d.r.vs}` : `第 ${i + 1} 場`)); if (d.r) { KL.line(t, '結果', KL.ending(d.r.event)); t.lastChild.lastChild.append(...KL.icons(d.r)); KL.line(t, '場面張力', num(d.r.tension, 1)); } KL.line(t, flow ? '價格' : '數值', d.v == null ? '沒有紀錄' : flow ? `${fmt(d.from)} → ${fmt(d.to)}` : fmt(d.v)); if (d.r?.ev != null) KL.line(t, '初速／仰角', `${num(d.r.ev, 1)}／${num(d.r.la, 0)}°`); }); }).on('pointerleave', () => tip.hide()); box.append(wrap);
});
dash.draw('parts', (box) => { const f = KL.file(), c = KL.picked(); box.replaceChildren(); if (!f || !c) return; box.append(KL.parts(c, `k_${f}`, `key=${c.key}`)); KL.bars(box); });
dash.draw('pas', (box) => {
  const f = KL.file(), {rows} = mine(); box.replaceChildren(); if (!f || !rows?.length || P().period !== 'd') return;
  const TEXT = ['who', 'result'], T = el('table', 'kl-table'), H = [['inning', '局'], ['who', P().side === 'bat' ? '對手投手' : '對手打者'], ['result', '結果'], ['ev', '初速'], ['la', '仰角'], ['xwoba', 'xwOBA'], ['woba', 'wOBA'], ['tension', '張力'], ['base', '賽前預期'], ['form', '狀態'], ['luck', '手氣'], ['total', '漲跌']]; T.dataset.source = `pa_${f}`; T.dataset.rowKey = 'id';
  const tr = el('tr'); H.forEach(([k, n]) => { const th = el('th', TEXT.includes(k) ? 'is-text' : '', n); th.dataset.field = k; th.scope = 'col'; tr.append(th); }); const head = el('thead'), body = el('tbody'); head.append(tr);
  rows.forEach((r) => { const t = el('tr'); t.dataset.key = r.id; H.forEach(([k]) => { const v = r[k], off = !r.counted && !['inning', 'who', 'result', 'ev', 'la', 'tension'].includes(k), td = el('td', TEXT.includes(k) ? 'is-text' : ['form', 'luck', 'total'].includes(k) && !off ? (v >= .005 ? 'is-up' : v <= -.005 ? 'is-dn' : '') : ''); td.textContent = off || v == null ? '—' : TEXT.includes(k) ? v : k === 'inning' || k === 'la' ? num(v, 0) : k === 'ev' || k === 'tension' ? num(v, 1) : k === 'xwoba' || k === 'woba' ? num(v, 3) : sign(v, 2); if (k === 'result') td.replaceChildren(KL.result(v), ...KL.icons(r)); if (k === 'who') td.replaceChildren(r.vs, KL.hand(r, P().side === 'bat' ? '投' : '打')); if (k === 'tension' && r.tense) td.classList.add('is-tense'); t.append(td); }); body.append(t); });
  T.append(head, body); const w = el('div', 'kl-scroll'); w.append(T); box.append(w);
});
