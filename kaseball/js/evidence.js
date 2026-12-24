// 心理面、環境、有沒有機會、排行榜、公式: everything that is not the candle chart.
import './chart.js';
const {el, sign, num, svg: canvas} = KL, P = () => dash.params();
const rowsOf = (id, side) => { const g = dash.data(id); return g.status === 'ok' ? g.data.filter((r) => !side || r.side === side) : []; };
const cell = (n, source, field, where) => { n.dataset.source = source; n.dataset.field = field; n.dataset.where = where; return n; };
const shown = (u, v) => sign(v, u === 'mph' ? 2 : 1), UNIT = {pp: '百分點', mph: 'mph', 點: '點', 棒: '棒／100 球'};
const range = (u, lo, hi) => `${shown(u, lo)} 到 ${shown(u, hi)}`;
const plot = (box, ids) => { const w = el('div', 'kl-plot'); w.dataset.source = ids; box.append(w); return w; };
const at = (e, s) => { const r = s.node().getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
const press = (q, on) => document.querySelectorAll(q).forEach((b) => b.setAttribute('aria-pressed', String(on(b))));
const pickBy = (q, key, then) => document.querySelectorAll(q).forEach((b) => b.addEventListener('click', () => { then(b.dataset[key], b); }));
const link = (text, then) => { const b = el('button', 'kl-link', text); b.type = 'button'; b.addEventListener('click', then); return b; };

// ---------- one row a thing: a dot with its interval, a bar behind it when the row has one
const forest = (box, id, R, {name, val = (r) => r.eff, lo = (r) => r.lo, hi = (r) => r.hi, was, bar, dom, zero = 0, solid = () => true, off, fmt = (v) => sign(v, 1), text, tick, tipOf, label, lm = 112, rh = 26, rm = 46}) => {
  const w = plot(box, id), W = Math.max(240, box.clientWidth), H = R.length * rh + 24, L = Math.min(lm, W * .42), s = canvas(W, H, label);
  const ends = dom ?? (() => { const m = d3.max(R, (r) => Math.max(...[lo(r), hi(r), val(r), was?.(r)].filter((v) => v != null).map((v) => Math.abs(v - zero)))) * 1.04; return [zero - m, zero + m]; })(), x = d3.scaleLinear(ends, [L, W - rm]).clamp(true), T = tick ?? ((v) => (v === 0 ? '0' : sign(v, v % 1 ? (v * 10) % 1 ? 2 : 1 : 0)));
  x.ticks(W < 420 ? 4 : 6).forEach((v) => { s.append('line').attr('class', 'kl-grid-l').attr('x1', x(v)).attr('x2', x(v)).attr('y1', 2).attr('y2', H - 20); s.append('text').attr('class', 'kl-tick').attr('x', x(v)).attr('y', H - 5).attr('text-anchor', 'middle').text(T(v)); });
  s.append('line').attr('class', 'kl-ref').attr('x1', x(zero)).attr('x2', x(zero)).attr('y1', 2).attr('y2', H - 20);
  R.forEach((r, i) => {
    const y = i * rh + 14, v = val(r), b = bar?.(r); s.append('text').attr('class', 'kl-lab').attr('x', 0).attr('y', y + 4).text(name(r));
    if (b != null) s.append('rect').attr('class', `kl-col${b.calm ? ' is-calm' : ''}`).attr('x', x(Math.min(b.from, b.to))).attr('width', Math.max(1, Math.abs(x(b.to) - x(b.from)))).attr('y', y - 7).attr('height', 14).attr('rx', 2);
    if (lo(r) != null) s.append('line').attr('class', `kl-ci${off?.(r) ? ' is-before' : ''}`).attr('x1', x(lo(r))).attr('x2', x(hi(r))).attr('y1', y).attr('y2', y);
    if (was) s.append('circle').attr('class', 'kl-before').attr('cx', x(was(r))).attr('cy', y).attr('r', 3.6);
    if (v != null && !b?.only) s.append('circle').attr('class', off?.(r) ? 'kl-fail' : solid(r) ? 'kl-after' : 'kl-before').attr('cx', x(v)).attr('cy', y).attr('r', 4.5);
    s.append('text').attr('class', 'kl-val').attr('x', W).attr('y', y + 4).attr('text-anchor', 'end').text((text ?? ((q) => fmt(val(q))))(r));
  });
  w.append(s.node()); const tip = KL.tip(w); s.on('pointermove pointerdown', (e) => { const [px, py] = at(e, s), r = R[Math.max(0, Math.min(R.length - 1, Math.floor((py - 1) / rh)))]; tip.show(px, py, (t) => tipOf(t, r)); }).on('pointerleave', () => tip.hide());
};
const mph = (s) => (s.includes('以上') ? s.replace(' 以上', ' mph 以上') : /\d/.test(s) ? `${s} mph` : s);
const said = (R, name, val) => R.map((r) => `${name(r)} ${val(r)}`).join('，');

// ---------- 心理面: one question, one answer, one number
const CHIP = {會: 'is-yes', 有一點: 'is-half', 不會: 'is-no', 相反: 'is-anti', 一半: 'is-half'};
dash.draw('asks', (box) => {
  if (KL.wait(box, 'asks')) return; box.replaceChildren();
  d3.groups(rowsOf('asks', P().side), (r) => r.q).sort((a, b) => a[1][0].ord - b[1][0].ord).forEach(([, Q]) => {
    const m = Q.find((r) => r.show), c = el('div', 'kl-ask'), t = el('div', 'kl-ask-t'), n = el('p', 'kl-ask-n'), why = el('span'); c.id = `ask-${m.side}-${m.q}`;
    [...Q].sort((a, b) => b.show - a.show).forEach((r) => KL.line(why, r.name, `${num(r.base, r.dec)} → ${num(r.after, r.dec)}${r.unit === '%' ? '%' : r.unit === 'mph' ? ' mph' : ''}${r.sure ? '' : '（可能是巧合）'}`)); KL.line(why, '次數', d3.format(',')(m.n));
    t.append(el('span', `kl-chip ${CHIP[m.answer]}`, m.answer), KL.help(why)); n.append(cell(el('span', '', num(m.base, m.dec)), 'asks', 'base', `id=${m.id}`), el('i', '', '→'), cell(el('b', '', num(m.after, m.dec)), 'asks', 'after', `id=${m.id}`), el('small', '', `${m.name}${m.unit === 'wOBA' ? '' : `（${m.unit}）`}`));
    c.append(t, el('h3', '', m.text), n, el('p', 'kl-ask-s', m.so)); box.append(c);
  });
});
const am = {bat: 'fps', pit: 'velo'};
pickBy('[data-am]', 'am', (k, b) => { am[P().side] = k; press(`#askrank-card [data-for="${P().side}"] [data-am]`, (n) => n === b); dash.draw('askrank'); });
dash.draw('askrank', (box) => {
  if (KL.wait(box, 'asks')) return; const R = rowsOf('asks', P().side).filter((r) => r.metric === am[P().side]).sort((a, b) => b.eff - a.eff); box.replaceChildren(); if (!R.length) return; const u = R[0].unit, d = u === 'wOBA' ? 3 : u === 'mph' ? 2 : 1, f = (v) => sign(v, d);
  forest(box, 'asks', R, {name: (r) => r.short, solid: (r) => r.sure, fmt: f, tick: (v) => (v ? sign(v, u === 'wOBA' ? 3 : v % 1 ? u === 'mph' ? 2 : 1 : 0) : '0'), label: `${R[0].name}比平常多多少：${said(R, (r) => r.short, (r) => f(r.eff))}`,
    tipOf: (t, r) => { t.append(el('strong', '', r.short)); KL.line(t, r.name, `${num(r.base, r.dec)} → ${num(r.after, r.dec)}`); KL.line(t, '差距', `${f(r.eff)}（${f(r.lo)} 到 ${f(r.hi)}）`); KL.line(t, '次數', d3.format(',')(r.n)); }});
});

// ---------- 心理面: hitless streaks
dash.draw('slump', (box) => {
  if (KL.wait(box, 'slump')) return; const R = rowsOf('slump'); box.replaceChildren(); const grid = el('div', 'kl-grid is-3'); box.append(grid);
  const ms = ['fps', 'chase', 'form'].map((m) => R.filter((r) => r.metric === m).sort((a, b) => a.bin - b.bin)), pp = d3.max([...ms[0], ...ms[1]], (r) => Math.max(Math.abs(r.lo), Math.abs(r.hi)));
  const figs = ms.map((S) => { const f = el('figure', 'kl-fig'), c = el('figcaption', '', S[0].name); c.append(el('small', '', UNIT[S[0].unit])); f.append(c); grid.append(f); return [f, S]; });
  figs.forEach(([f, S]) => {
    const w = plot(f, 'slump'), W = Math.max(220, f.clientWidth), H = 190, ml = 34, mb = 22, u = S[0].unit, m = u === 'pp' ? pp : d3.max(S, (r) => Math.max(Math.abs(r.lo), Math.abs(r.hi))), y = d3.scaleLinear([-m * 1.05, m * 1.05], [H - mb, 8]), x = d3.scalePoint(S.map((r) => r.label), [ml + 20, W - 22]);
    const s = canvas(W, H, `${S[0].name}：${S.map((r) => `${r.label} ${shown(u, r.eff)}`).join('，')}`); y.ticks(5).forEach((v) => { s.append('line').attr('class', v ? 'kl-grid-l' : 'kl-ref').attr('x1', ml).attr('x2', W).attr('y1', y(v)).attr('y2', y(v)); s.append('text').attr('class', 'kl-tick').attr('x', ml - 6).attr('y', y(v)).attr('dy', '.32em').attr('text-anchor', 'end').text(v ? sign(v, v % 1 ? 1 : 0) : '0'); });
    s.append('path').attr('class', 'kl-line').attr('d', d3.line().x((r) => x(r.label)).y((r) => y(r.eff))(S));
    S.forEach((r) => { s.append('line').attr('class', 'kl-ci').attr('x1', x(r.label)).attr('x2', x(r.label)).attr('y1', y(r.lo)).attr('y2', y(r.hi)); s.append('circle').attr('class', 'kl-after').attr('cx', x(r.label)).attr('cy', y(r.eff)).attr('r', 4.5); s.append('text').attr('class', 'kl-tick').attr('x', x(r.label)).attr('y', H - 5).attr('text-anchor', 'middle').text(r.label.replace(' 以上', '+')); });
    w.append(s.node()); const tip = KL.tip(w); s.on('pointermove pointerdown', (e) => { const [px] = at(e, s), r = d3.least(S, (q) => Math.abs(x(q.label) - px)); tip.show(x(r.label), y(r.eff), (t) => { t.append(el('strong', '', r.bin ? `連續 ${r.label} 個打數沒安打` : '上一個打數有安打')); KL.line(t, r.name, `${shown(u, r.eff)}（${range(u, r.lo, r.hi)}）`); KL.line(t, '打席', d3.format(',')(r.n)); }); }).on('pointerleave', () => tip.hide());
  });
});

// ---------- 心理面: this player's own reactions; every other player is a thin line behind the dot
const traitRow = (list, m, p, T, pl) => {
  const d = el('div', 'kl-trait'); list.append(d); const A = T.filter((r) => r.metric === m.metric), me = A.find((r) => r.pkey === p.key), sure = m.rel >= .6, why = el('span'), head = el('div', 'kl-trait-h'), h = el('span', 'kl-h'), v = el('span', 'kl-trait-v'); KL.line(why, '兩半場次的一致程度', num(m.rel, 2)); KL.line(why, '聯盟平均', `${shown(m.unit, m.league)} ${UNIT[m.unit]}`);
  const top = el('span'); top.append('前三名：'); A.filter((r) => pl.has(r.pkey)).sort((a, b) => a.rank - b.rank).slice(0, 3).forEach((r, i) => { if (i) top.append('、'); top.append(link(r.label, () => dash.setParams({player: pl.get(r.pkey).id}))); }); why.append(top);
  h.append(el('b', '', m.name.replace('關鍵時刻，', '')), el('span', `kl-chip ${sure ? 'is-yes' : 'is-half'}`, sure ? '準' : '看看就好'), KL.help(why)); if (me) v.append(cell(el('b', '', shown(m.unit, me.est)), 'traits', 'est', `id=${me.id}`), ` ${UNIT[m.unit]}・第 `, cell(el('b', '', String(me.rank)), 'traits', 'rank', `id=${me.id}`), `／${me.of} 名`); else v.append('樣本不足'); head.append(h, v); d.append(head);
  requestAnimationFrame(() => {
    const w = plot(d, 'traits traitmeta'), W = Math.max(220, w.clientWidth), H = 34, x = d3.scaleLinear([Math.min(m.lo, 0), Math.max(m.hi, 0)], [6, W - 6]).clamp(true), s = canvas(W, H, `${m.name}：${p.label} ${me ? shown(m.unit, me.est) : '樣本不足'}，聯盟平均 ${shown(m.unit, m.league)}`);
    s.append('line').attr('class', 'kl-axis').attr('x1', 6).attr('x2', W - 6).attr('y1', 14).attr('y2', 14); s.append('g').selectAll('line').data(A).join('line').attr('class', 'kl-rug').attr('x1', (r) => x(r.est)).attr('x2', (r) => x(r.est)).attr('y1', 8).attr('y2', 20);
    s.append('line').attr('class', 'kl-avg').attr('x1', x(m.league)).attr('x2', x(m.league)).attr('y1', 3).attr('y2', 25); if (me) s.append('circle').attr('class', 'kl-me').attr('cx', x(me.est)).attr('cy', 14).attr('r', 6);
    s.append('text').attr('class', 'kl-tick').attr('x', 6).attr('y', H - 1).text(shown(m.unit, m.lo)); s.append('text').attr('class', 'kl-tick').attr('x', W - 6).attr('y', H - 1).attr('text-anchor', 'end').text(`${shown(m.unit, m.hi)} ${UNIT[m.unit]}`); w.append(s.node());
    const tip = KL.tip(w); s.on('pointermove pointerdown', (e) => { const [px] = at(e, s), r = d3.least(A, (q) => Math.abs(x(q.est) - px)); tip.show(x(r.est), 14, (t) => { t.append(el('strong', '', r.label)); KL.line(t, m.name.replace('關鍵時刻，', ''), `${shown(m.unit, r.est)} ${UNIT[m.unit]}`); KL.line(t, '排名', `${r.rank}／${r.of}`); }); }).on('pointerleave', () => tip.hide());
  });
  return me;
};
const byKey = () => new Map(rowsOf('players').map((r) => [r.key, r]));
dash.draw('traits', (box) => {
  if (KL.wait(box, 'players', 'traits', 'traitmeta')) return; const p = KL.player(); box.replaceChildren(); if (!p) return;
  const all = rowsOf('traitmeta', p.side).filter((m) => !m.metric.startsWith('li_')).sort((a, b) => b.rel - a.rel), T = rowsOf('traits', p.side), pl = byKey(), list = el('div', 'kl-traits'); box.append(list);
  all.filter((m) => m.rel >= .3).forEach((m) => traitRow(list, m, p, T, pl));
  const dim = all.filter((m) => m.rel < .3); if (dim.length) { const q = el('p', 'kl-h kl-dim'); q.append(el('span', 'kl-chip is-no', '分不出個人差異'), el('span', '', dim.map((m) => m.name.replace('，', '的')).join('、'))); box.append(q); }
});

// ---------- 心理面: the same player when the game hangs on it. Left: how he reacts (four seasons); right: this season's numbers
const NERVE = {
  bat: {metric: 'li_swing', words: ['更敢揮', '更沉得住氣'], act: [['fps', '首球揮棒'], ['zsw', '好球帶揮棒'], ['chase', '追打壞球'], ['bs', '揮棒速度', 'mph']], res: [['woba', 'wOBA', '', 1], ['hard', 'HardHit', '%', 1], ['k', '三振', '%', -1], ['bb', '保送', '%', 1]]},
  pit: {metric: 'li_velo', words: ['更會催球速', '比較不催球速'], act: [['velo', '速球球速', 'mph'], ['zone', '投進好球帶']], res: [['woba', '被打 wOBA', '', -1], ['hard', '被 HardHit', '%', -1], ['k', '三振', '%', 1], ['bb', '保送', '%', -1]]},
};
dash.draw('clutch', (box) => {
  if (KL.wait(box, 'players', 'clutch', 'traits', 'traitmeta')) return; const p = KL.player(); box.replaceChildren(); if (!p) return;
  const N = NERVE[p.side], pl = byKey(), C = rowsOf('clutch', p.side), me = C.find((r) => r.key === p.key), M = rowsOf('traitmeta', p.side).filter((m) => m.metric.startsWith('li_') && m.rel >= .3).sort((a, b) => b.rel - a.rel), T = rowsOf('traits', p.side), mine = T.find((r) => r.pkey === p.key && r.metric === N.metric); if (!me) return;
  const pr = mine ? Math.max(0, Math.min(99, Math.round(100 * (mine.of - mine.rank + .5) / mine.of))) : null, head = el('div', 'kl-nerve'), big = (label, value, note, tone) => { const d = el('div'); d.append(el('span', '', label), typeof value === 'string' ? el('b', tone, value) : value, el('small', '', note)); head.append(d); };
  big('心理反應', mine ? (pr >= 80 ? N.words[0] : pr <= 20 ? N.words[1] : '和多數人差不多') : '樣本不足', mine ? `PR ${pr}` : '要累積更多打席'); big('關鍵時刻得分', cell(el('b', me.pts >= .05 ? 'is-up' : me.pts <= -.05 ? 'is-dn' : '', sign(me.pts, 1)), 'clutch', 'pts', `key=${me.key}`), `分，${me.n} 個打席`);
  const go = el('button', 'kl-btn', '只看關鍵時刻的 K 線'); go.type = 'button'; go.addEventListener('click', () => KL.open(p.side, p.id, 'clutch')); head.append(go);
  const half = el('div', 'kl-half'), left = el('div', 'kl-traits is-one'), right = el('div', 'kl-scroll'); M.forEach((m) => traitRow(left, m, p, T, pl)); half.append(left, right); box.append(head, half);
  // the league column is the average change of everyone who qualifies for the rankings, weighted by clutch plate appearances
  const R = C.filter((r) => (pl.get(r.key)?.pa ?? 0) >= KL.least()), mean = (k) => { const S = R.filter((r) => r[`${k}1`] != null && r[`${k}0`] != null), n = S.reduce((s, r) => s + r.n, 0); return n ? S.reduce((s, r) => s + (r[`${k}1`] - r[`${k}0`]) * r.n, 0) / n : null; };
  const t = el('table', 'kl-table kl-ntable'), hr = el('tr'), th = el('thead'); ['這一季', '平常', '關鍵', '差', '聯盟'].forEach((x, i) => { const c = el('th', i ? '' : 'is-text', x); c.scope = 'col'; hr.append(c); }); th.append(hr); t.append(th);
  [['出手', N.act], ['成績', N.res]].forEach(([name, rows]) => { const b = el('tbody'); rows.forEach(([k, label, unit = '%', good]) => {
    const d = k === 'woba' ? 3 : 1, a = me[`${k}0`], c = me[`${k}1`], v = a == null || c == null ? null : c - a, tr = el('tr'), hd = el('th', 'is-text', label); hd.scope = 'row'; if (unit) hd.append(el('small', '', unit));
    tr.append(hd, cell(el('td', '', num(a, d)), 'clutch', `${k}0`, `key=${me.key}`), cell(el('td', '', num(c, d)), 'clutch', `${k}1`, `key=${me.key}`), el('td', good && v && Math.abs(v) >= .5 / 10 ** d ? (v * good > 0 ? 'is-up' : 'is-dn') : '', sign(v, d)), el('td', 'is-mut', sign(mean(k), d))); b.append(tr); }); b.dataset.name = name; t.append(b); });
  right.append(t);
});

// ---------- 環境: what each factor known beforehand is worth, and whether 2026 agreed
dash.draw('factors', (box) => {
  if (KL.wait(box, 'factors')) return; const R = rowsOf('factors', P().side).sort((a, b) => b.size - a.size); box.replaceChildren(); const m = d3.max(R, (r) => Math.max(r.size, r.hi26)) * 1.04;
  forest(box, 'factors', R, {name: (r) => r.name, val: (r) => r.size26, lo: (r) => r.lo26, hi: (r) => r.hi26, dom: [0, m], bar: (r) => ({from: 0, to: r.size}), rh: 32, lm: 118, tick: (v) => (v ? `+${v}` : '0'), text: (r) => `+${num(r.size, 1)}`, label: `各因素讓紅 K 機率多幾個百分點：${said(R, (r) => r.name, (r) => num(r.size, 1))}`,
    tipOf: (t, r) => { t.append(el('strong', '', r.name), el('span', '', r.desc)); KL.line(t, '2023–2025 年', `+${num(r.size, 1)} 百分點`); KL.line(t, '2026 年重考', `${sign(r.size26, 1)}（${sign(r.lo26, 1)} 到 ${sign(r.hi26, 1)}）`); KL.line(t, '權重', num(r.weight, 2)); }});
});
dash.draw('climate', (box) => {
  if (KL.wait(box, 'climate')) return; const R = rowsOf('climate').filter((r) => r.grp === box.dataset.grp).sort((a, b) => a.ord - b.ord); box.replaceChildren(); const f = (v) => sign(v, 2);
  forest(box, 'climate', R, {name: (r) => r.label, val: (r) => r.runs, solid: (r) => r.lo > 0 || r.hi < 0, fmt: f, lm: 118, rh: 30, label: `每隊每場多得幾分：${said(R, (r) => r.label, (r) => f(r.runs))}`,
    tipOf: (t, r) => { t.append(el('strong', '', r.label)); KL.line(t, '每隊每場', `${f(r.runs)} 分（${f(r.lo)} 到 ${f(r.hi)}）`); KL.line(t, '比賽', d3.format(',')(r.games)); }});
});
// ranked rows with a logo and a track, used for parks, opponents and players
const {track} = KL;
const tone = (v, e = .005) => (v >= e ? 'is-up' : v <= -e ? 'is-dn' : '');
let foe = 'sp', hand = 'runs';
pickBy('[data-foe]', 'foe', (k, b) => { foe = k; press('[data-foe]', (n) => n === b); dash.draw('foes'); });
dash.draw('foes', (box) => {
  if (KL.wait(box, 'foes', 'teams', 'players')) return; const R = rowsOf('foes').filter((r) => r.kind === foe).sort((a, b) => a.rank - b.rank), first = box.dataset.end === 'first', half = 15, S = first ? R.slice(0, half) : R.slice(-half).reverse(), ext = d3.extent([...R.map((r) => r.runs), 0]), pl = new Set(rowsOf('players', 'pit').map((r) => r.id));
  const ol = el('ol', 'kl-board is-foe'); box.replaceChildren(el('h3', '', first ? '最難對付' : '最好對付'), ol);
  S.forEach((r) => { const li = el('li'); li.append(el('span', 'kl-no', String(r.rank)), KL.badge(r.team), r.pid && pl.has(r.pid) ? link(r.name, () => KL.open('pit', r.pid)) : el('span', 'kl-link', r.name), track(r.runs, ext, 0, tone(r.runs)), cell(el('b', tone(r.runs), sign(r.runs, 2)), 'foes', 'runs', `id=${r.id}`), cell(el('span', 'kl-pr', String(r.pr)), 'foes', 'pr', `id=${r.id}`)); ol.append(li); });
});
pickBy('[data-hand]', 'hand', (k, b) => { hand = k; press('[data-hand]', (n) => n === b); dash.draw('parks'); });
dash.draw('parks', (box) => {
  if (KL.wait(box, 'parks', 'teams')) return; const R = [...rowsOf('parks')].sort((a, b) => b[hand] - a[hand]), S = box.dataset.end === 'first' ? R.slice(0, 15) : R.slice(15), ext = d3.extent([...rowsOf('parks').flatMap((r) => [r.runs, r.left, r.right])]), ol = el('ol', 'kl-board is-park'); box.replaceChildren(ol);
  S.forEach((r) => { const li = el('li'), why = el('span'); KL.line(why, '左打', sign(r.left, 2)); KL.line(why, '右打', sign(r.right, 2)); KL.line(why, '屋頂', r.roof); KL.line(why, '海拔', `${d3.format(',')(r.elev)} m`); if (r.temp != null) KL.line(why, '當季平均氣溫', `${r.temp}°C`); if (r.gust) KL.line(why, '每 10 mph 外吹再加', `${sign(r.gust, 2)} 分`);
    const n = el('span', 'kl-pname'); n.append(el('span', '', r.name), KL.help(why)); li.append(el('span', 'kl-no', String(R.indexOf(r) + 1)), KL.badge(r.team), n, track(r[hand], ext, 0, tone(r[hand])), cell(el('b', tone(r[hand]), sign(r[hand], 2)), 'parks', hand, `id=${r.id}`)); ol.append(li); });
});

// ---------- 有沒有機會
dash.draw('signals', (box) => {
  if (KL.wait(box, 'signals')) return; const pre = box.dataset.kind === '賽前', R = rowsOf('signals', P().side).filter((r) => (pre ? r.kind !== '型態' : r.kind === '型態')).sort((a, b) => b.eff - a.eff); box.replaceChildren();
  forest(box, 'signals', R, {name: (r) => r.name, solid: (r) => r.ok, lm: 138, label: `下一場每 100 場多幾根紅 K：${said(R, (r) => r.name, (r) => sign(r.eff, 1))}`,
    tipOf: (t, r) => { t.append(el('strong', '', r.name), el('span', '', r.desc)); KL.line(t, '紅 K 比率', `${num(r.base, 1)}% → ${num(r.after, 1)}%`); KL.line(t, '差距', `${sign(r.eff, 1)}（${sign(r.lo, 1)} 到 ${sign(r.hi, 1)}）`); KL.line(t, '出現', `${d3.format(',')(r.n)} 場`); KL.line(t, 'q 值', num(r.q, 2)); }});
});
dash.draw('wind', (box) => {
  if (KL.wait(box, 'wind')) return; const R = rowsOf('wind', P().side).sort((a, b) => b.grp - a.grp); box.replaceChildren(); if (!R.length) return;
  forest(box, 'wind', R, {name: (r) => r.label, val: (r) => r.red, zero: R[0].base, fmt: (v) => `${num(v, 1)}%`, tick: (v) => `${v}%`, rm: 56, lm: 76, rh: 34, label: `收紅 K 的比率：${said(R, (r) => r.label, (r) => `${num(r.red, 1)}%`)}`,
    tipOf: (t, r) => { t.append(el('strong', '', r.label)); KL.line(t, '收紅 K', `${num(r.red, 1)}%（${num(r.lo, 1)} 到 ${num(r.hi, 1)}）`); KL.line(t, '全部比賽', `${num(r.base, 1)}%`); KL.line(t, '比賽', d3.format(',')(r.games)); }});
});
dash.draw('alarm', (box) => {
  if (KL.wait(box, 'alarm')) return; const R = rowsOf('alarm').sort((a, b) => a.ord - b.ord); box.replaceChildren();
  forest(box, 'alarm', R, {name: (r) => mph(r.label), val: (r) => r.rate, dom: [0, d3.max(R, (r) => r.hi)], zero: R[0].base, bar: (r) => ({from: 0, to: r.rate, calm: r.lo <= r.base, only: true}), fmt: (v) => `${num(v, 1)}%`, tick: (v) => `${v}%`, rm: 56, label: `之後消失 20 天以上的比率：${said(R, (r) => r.label, (r) => `${num(r.rate, 1)}%`)}`,
    tipOf: (t, r) => { t.append(el('strong', '', mph(r.label))); KL.line(t, '接著消失', `${num(r.rate, 1)}%（${num(r.lo, 1)} 到 ${num(r.hi, 1)}）`); KL.line(t, '場次', `${r.gone}／${d3.format(',')(r.games)}`); KL.line(t, '平均', `${num(r.base, 1)}%`); }});
});
dash.draw('opening', (box) => {
  if (KL.wait(box, 'opening')) return; const R = rowsOf('opening').sort((a, b) => a.ord - b.ord), f = (v) => sign(v, 2); box.replaceChildren();
  forest(box, 'opening', R, {name: (r) => mph(r.label), val: (r) => r.ra9, solid: (r) => r.lo > 0 || r.hi < 0, fmt: f, lm: 124, label: `第一局之後每 9 局多失幾分：${said(R, (r) => r.label, (r) => f(r.ra9))}`,
    tipOf: (t, r) => { t.append(el('strong', '', `第一局${mph(r.label)}`)); KL.line(t, '之後每 9 局', `${f(r.ra9)} 分（${f(r.lo)} 到 ${f(r.hi)}）`); KL.line(t, '先發', `${d3.format(',')(r.games)} 場`); }});
});
dash.draw('exam', (box) => {
  if (KL.wait(box, 'exam')) return; const ok = (r) => r.verdict === '過關', R = rowsOf('exam', P().side).sort((a, b) => ok(b) - ok(a) || Math.abs(b.test) - Math.abs(a.test)); box.replaceChildren();
  forest(box, 'exam', R, {name: (r) => r.name, val: (r) => r.test, was: (r) => r.train, off: (r) => !ok(r), lm: 176, label: `2026 年重考的成績：${said(R, (r) => r.name, (r) => `${sign(r.test, 1)} ${r.verdict}`)}`,
    tipOf: (t, r) => { t.append(el('strong', '', `${r.name}：${r.verdict}`)); if (r.note) t.append(el('span', '', r.note)); KL.line(t, '2023–2025 年', `${sign(r.train, 1)} 點`); KL.line(t, '2026 年', `${sign(r.test, 1)} 點（${sign(r.lo, 1)} 到 ${sign(r.hi, 1)}）`); KL.line(t, 'q 值', num(r.q, 2)); }});
});

// ---------- 有沒有機會: memory curves with every line named at its end
dash.draw('memory', (box) => {
  if (KL.wait(box, 'memory')) return; const R = rowsOf('memory', P().side), G = d3.groups(R, (r) => r.metric).map(([k, v]) => ({k, name: v[0].name, kind: v[0].kind, v: v.sort((a, b) => a.lag - b.lag)})); box.replaceChildren();
  const w = plot(box, 'memory'), W = Math.max(260, box.clientWidth), H = 250, ml = 34, mr = 104, mb = 34, x = d3.scaleLinear([1, 10], [ml + 8, W - mr]), y = d3.scaleLinear([Math.min(-.012, d3.min(R, (r) => r.r)), d3.max(R, (r) => r.r) * 1.06], [H - mb, 8]);
  const s = canvas(W, H, `${G.map((g) => `${g.name}隔 1 場相關 ${num(g.v[0].r, 3)}`).join('，')}`); y.ticks(5).forEach((v) => { s.append('line').attr('class', v ? 'kl-grid-l' : 'kl-ref').attr('x1', ml).attr('x2', W - mr).attr('y1', y(v)).attr('y2', y(v)); s.append('text').attr('class', 'kl-tick').attr('x', ml - 6).attr('y', y(v)).attr('dy', '.32em').attr('text-anchor', 'end').text(v ? num(v, 2) : '0'); });
  [1, 3, 5, 10].forEach((v) => s.append('text').attr('class', 'kl-tick').attr('x', x(v)).attr('y', H - mb + 15).attr('text-anchor', 'middle').text(v)); s.append('text').attr('class', 'kl-tick').attr('x', (ml + W - mr) / 2).attr('y', H - 3).attr('text-anchor', 'middle').text('相隔幾場');
  const L = d3.line().x((r) => x(r.lag)).y((r) => y(r.r)); ['result', 'mind', 'body'].forEach((k) => G.filter((g) => g.kind === k).forEach((g) => s.append('path').attr('class', `kl-mem is-${k}`).attr('d', L(g.v))));
  const lab = G.map((g) => ({g, y: y(g.v[9].r)})).sort((a, b) => a.y - b.y || a.g.v[0].r - b.g.v[0].r), top = 14, gap = 15, n = lab.length; lab.forEach((d, i) => { d.t = Math.max(d.y, i ? lab[i - 1].t + gap : top); }); let max = H - mb + 8; for (let i = n - 1; i >= 0; i--) { lab[i].t = Math.min(lab[i].t, max); max = lab[i].t - gap; }
  lab.forEach((d) => { s.append('path').attr('class', 'kl-lead-l').attr('d', `M${x(10) + 2},${d.y}L${x(10) + 14},${d.t}`); s.append('text').attr('class', 'kl-lab').attr('x', x(10) + 18).attr('y', d.t).attr('dy', '.34em').text(d.g.name); });
  const v = s.append('line').attr('class', 'kl-cross').attr('y1', 8).attr('y2', H - mb).attr('visibility', 'hidden'); w.append(s.node()); const tip = KL.tip(w);
  s.on('pointermove pointerdown', (e) => { const [px] = at(e, s), k = Math.max(1, Math.min(10, Math.round(x.invert(px)))); v.attr('x1', x(k)).attr('x2', x(k)).attr('visibility', 'visible'); tip.show(x(k), H / 2, (t) => { t.append(el('strong', '', `相隔 ${k} 場`)); [...G].sort((a, b) => b.v[k - 1].r - a.v[k - 1].r).forEach((g) => KL.line(t, g.name, num(g.v[k - 1].r, 3))); }); }).on('pointerleave', () => { v.attr('visibility', 'hidden'); tip.hide(); });
});

// ---------- before and after by luck decile, shared by the next games and the next year
const arrows = (box, id, R, {now, next, label, tipOf, H = 250}) => {
  const w = plot(box, id), W = Math.max(240, box.clientWidth), ml = 36, mb = 22, m = d3.max(R, (r) => Math.max(Math.abs(now(r)), Math.abs(r.lo), Math.abs(r.hi))) * 1.06, y = d3.scaleLinear([-m, m], [H - mb, 8]), x = d3.scalePoint(R.map((r) => r.decile), [ml + 16, W - 14]), s = canvas(W, H, label);
  y.ticks(5).forEach((v) => { s.append('line').attr('class', v ? 'kl-grid-l' : 'kl-ref').attr('x1', ml).attr('x2', W).attr('y1', y(v)).attr('y2', y(v)); s.append('text').attr('class', 'kl-tick').attr('x', ml - 6).attr('y', y(v)).attr('dy', '.32em').attr('text-anchor', 'end').text(v ? sign(v, 0) : '0'); });
  R.forEach((r) => { const c = x(r.decile); s.append('line').attr('class', 'kl-drop').attr('x1', c).attr('x2', c).attr('y1', y(now(r))).attr('y2', y(next(r))); s.append('line').attr('class', 'kl-ci').attr('x1', c).attr('x2', c).attr('y1', y(r.lo)).attr('y2', y(r.hi)); s.append('circle').attr('class', 'kl-before').attr('cx', c).attr('cy', y(now(r))).attr('r', 4.5); s.append('circle').attr('class', 'kl-after').attr('cx', c).attr('cy', y(next(r))).attr('r', 4.5); s.append('text').attr('class', 'kl-tick').attr('x', c).attr('y', H - 5).attr('text-anchor', 'middle').text(r.decile === 1 ? '最背' : r.decile === 10 ? '最旺' : r.decile); });
  w.append(s.node()); const tip = KL.tip(w); s.on('pointermove pointerdown', (e) => { const [px] = at(e, s), r = d3.least(R, (q) => Math.abs(x(q.decile) - px)); tip.show(x(r.decile), y((now(r) + next(r)) / 2), (t) => tipOf(t, r)); }).on('pointerleave', () => tip.hide());
};
const group = (r) => (r.decile === 1 ? '最背的 10%' : r.decile === 10 ? '最旺的 10%' : `第 ${r.decile} 組（由背到旺）`);
dash.draw('after', (box) => {
  if (KL.wait(box, 'luckafter')) return; const R = rowsOf('luckafter', P().side).sort((a, b) => a.decile - b.decile); box.replaceChildren();
  arrows(box, 'luckafter', R, {now: (r) => r.before, next: (r) => r.after, label: `近 ${R[0].window} 場手氣與之後手氣：最背的 10% 從 ${sign(R[0].before, 1)} 點變 ${sign(R[0].after, 1)} 點，最旺的 10% 從 ${sign(R[9].before, 1)} 點變 ${sign(R[9].after, 1)} 點`,
    tipOf: (t, r) => { t.append(el('strong', '', group(r))); KL.line(t, `近 ${r.window} 場手氣`, `${sign(r.before, 1)} 點`); KL.line(t, `之後 ${r.window} 場手氣`, `${sign(r.after, 1)} 點（${sign(r.lo, 1)} 到 ${sign(r.hi, 1)}）`); KL.line(t, '之後的狀態', `${sign(r.form, 1)} 點`); }});
});
dash.draw('year', (box) => {
  if (KL.wait(box, 'nextyear')) return; const side = P().side, R = rowsOf('nextyear', side).sort((a, b) => a.decile - b.decile); box.replaceChildren();
  arrows(box, 'nextyear', R, {now: (r) => r.this, next: (r) => r.next, label: `今年與隔年的 wOBA 減 xwOBA 差距：最背一組 ${sign(R[0].this, 1)} 點變 ${sign(R[0].next, 1)} 點，最旺一組 ${sign(R[9].this, 1)} 點變 ${sign(R[9].next, 1)} 點`,
    tipOf: (t, r) => { t.append(el('strong', '', group(r))); KL.line(t, '人次', String(r.n)); KL.line(t, '今年差距', `${sign(r.this, 1)} 點`); KL.line(t, '隔年差距', `${sign(r.next, 1)} 點`); KL.line(t, side === 'bat' ? 'wOBA' : '被打 wOBA', `${num(r.woba, 3)} → ${num(r.woba_next, 3)}`); }});
});

// ---------- 排行榜
const SIGNED = new Set(['luck', 'ctx', 'ump', 'all', 'hot', 'clutch', 'late', 'dd', 'k_fps', 'li_swing', 'li_chase', 'li_velo', 'vdrop', 'risp_velo', 'hr_velo', 'homey', 'ace', 'heat']);
const meta = () => rowsOf('boardmeta', P().side).find((r) => r.board === P().board), show = (m, v) => (SIGNED.has(m.board) ? sign : num)(v, m.dec), nowTag = () => String(P().tag ?? '');
// only players with enough plate appearances are ranked
const ranked = () => { const n = KL.least(); return rowsOf('boards', P().side).filter((r) => r.pa >= n); };
const field = (m) => { const mem = nowTag() ? KL.members(nowTag()) : null, d = m.first === 'lo' ? 1 : -1; return ranked().filter((r) => r[m.board] != null && (!mem || mem.has(r.key))).sort((a, b) => d * (a[m.board] - b[m.board]) || b.pa - a.pa); };
dash.draw('boardpick', (box) => {
  const R = rowsOf('boardmeta', P().side).sort((a, b) => a.ord - b.ord); box.replaceChildren();
  d3.groups(R, (r) => r.group).forEach(([g, S]) => { const row = el('div', 'kl-pickrow'), d = el('div'); row.append(el('span', '', g), d); S.forEach((r) => { const b = el('button', 'kl-t', r.question); b.type = 'button'; b.setAttribute('aria-pressed', String(r.board === P().board)); b.addEventListener('click', () => dash.setParams({board: r.board})); d.append(b); }); box.append(row); });
});
dash.draw('teamstrip', (box) => { box.replaceChildren(); rowsOf('teams').slice().sort((a, b) => a.division.localeCompare(b.division) || a.zh.localeCompare(b.zh)).forEach((t) => { const b = el('button', 'kl-lb'); b.type = 'button'; b.setAttribute('aria-label', t.zh); b.setAttribute('aria-pressed', String(nowTag() === `team-${t.team}`)); b.append(KL.badge(t.team)); b.addEventListener('click', () => KL.setTag(`team-${t.team}`)); box.append(b); }); });
dash.draw('tagsel', (sel) => {
  const up = new Set(ranked().map((r) => r.key)); sel.replaceChildren(new Option('全部球員', '')); d3.groups(rowsOf('tags').map((t) => ({...t, n: [...(KL.members(t.tag) ?? [])].filter((k) => up.has(k)).length})).filter((t) => (t.n > 0 || t.tag === nowTag()) && t.dim !== '球隊'), (t) => t.dim).forEach(([d, T]) => { const g = document.createElement('optgroup'); g.label = d; T.forEach((t) => g.append(new Option(`${t.label}（${t.n}）`, t.tag))); sel.append(g); }); sel.value = nowTag(); if (sel.selectedIndex < 0) sel.selectedIndex = 0;
});
document.querySelectorAll('#kl-tagsel').forEach((s) => s.addEventListener('change', () => dash.setParams({tag: s.value})));
dash.draw('boardhead', (box) => {
  const m = meta(); box.replaceChildren(); if (!m) return; const why = el('span', '', m.kind), r = el('span'); why.textContent = `${m.desc}單位：${m.unit}。`;
  r.append(m.rel_kind === 'year' ? '今年和隔年排名的相關是 ' : '把場次拆成兩半，兩半排名的相關是 ', cell(el('span', '', num(m.rel, 2)), 'boardmeta', 'rel', `id=${m.id}`), '。1 是完全一樣，0 是重新洗牌。');
  box.append(el('h2', '', m.question), KL.help(why), el('span', `kl-chip ${CHIP[m.rel_word]}`, `${m.rel_kind === 'year' ? '明年還會這樣嗎' : '換一批比賽還會這樣嗎'}：${m.rel_word}`), KL.help(r)); const t = nowTag(); if (t && KL.tagDefs()?.get(t)) box.append(KL.tag(t, field(m).length));
});
dash.draw('board', (box) => {
  if (KL.wait(box, 'boards', 'boardmeta', 'teams')) return; const m = meta(); box.replaceChildren(); if (!m) return;
  const R = field(m), first = box.dataset.end === 'first', S = first ? R.slice(0, 10) : R.slice(10).slice(-10).reverse(), V = ranked().map((r) => r[m.board]).filter((v) => v != null).sort(d3.ascending), ext = d3.extent(V), mid = SIGNED.has(m.board) && ext[0] < 0 && ext[1] > 0 ? 0 : d3.median(V), cur = KL.player();
  if (!S.length) { if (first) box.append(el('p', 'kl-empty', P().tag ? '這個標籤裡沒有人符合這個榜的場次門檻。' : '這一季還沒有人符合這個榜的場次門檻。')); return; }
  const ol = el('ol', 'kl-board'); box.append(el('h3', '', first === (m.first === 'hi') ? m.hi_word : m.lo_word), ol);
  S.forEach((r) => { const v = r[m.board], c = SIGNED.has(m.board) ? tone(v, .5 / 10 ** m.dec) : '', li = el('li', r.key === cur?.key ? 'is-cur' : ''); li.append(el('span', 'kl-no', String(R.indexOf(r) + 1)), KL.badge(r.team), link(r.label, () => KL.open(P().side, r.id)), track(v, ext, mid, c), cell(el('b', c, show(m, v)), 'boards', m.board, `key=${r.key}`)); ol.append(li); });
});
dash.draw('teamboard', (box) => {
  const m = meta(), g = dash.data('teamboard'); box.replaceChildren(); if (!m || g.status !== 'ok') return; const d = m.first === 'lo' ? 1 : -1, R = [...g.data].sort((a, b) => d * (a.mean - b.mean)), mid = SIGNED.has(m.board) ? 0 : d3.mean(R, (r) => r.mean), M = d3.max(R, (r) => Math.abs(r.mean - mid)) || 1, D = Math.max(1, m.dec);
  R.forEach((r, i) => { const v = r.mean - mid, b = el('button', `kl-tile ${v > 0 ? 'is-pos' : v < 0 ? 'is-neg' : ''}`); b.type = 'button'; b.style.setProperty('--p', `${Math.round(4 + 28 * Math.abs(v) / M)}%`); b.setAttribute('aria-pressed', String(nowTag() === `team-${r.team}`)); b.setAttribute('aria-label', `${KL.teams()?.get(r.team)?.zh ?? r.team}，第 ${i + 1} 名，平均 ${(SIGNED.has(m.board) ? sign : num)(r.mean, D)}`); b.append(KL.badge(r.team), cell(el('b', '', (SIGNED.has(m.board) ? sign : num)(r.mean, D)), 'teamboard', 'mean', `team=${r.team}`), el('small', '', KL.teams()?.get(r.team)?.zh ?? r.team)); b.addEventListener('click', () => KL.setTag(`team-${r.team}`)); box.append(b); });
});
let sort = {k: 'luck', up: true}, full = false; const FMT = {pa: (v) => num(v, 0), woba: (v) => num(v, 3), xwoba: (v) => num(v, 3)};
document.querySelectorAll('[data-sort]').forEach((b) => b.addEventListener('click', () => { const k = b.dataset.sort; sort = {k, up: sort.k === k ? !sort.up : ['luck', 'ctx', 'ump'].includes(k)}; document.querySelectorAll('[data-sort]').forEach((n) => { const th = n.closest('th'); if (n === b) th.setAttribute('aria-sort', sort.up ? 'ascending' : 'descending'); else th.removeAttribute('aria-sort'); }); dash.draw('rank'); }));
document.querySelectorAll('#rank-more').forEach((b) => b.addEventListener('click', () => { full = !full; document.querySelectorAll('[data-when="rank-few"]').forEach((n) => { n.hidden = full; }); document.querySelectorAll('[data-when="rank-all"]').forEach((n) => { n.hidden = !full; }); dash.draw('rank'); }));
dash.draw('rank', (tb) => {
  const g = dash.data('players'); tb.replaceChildren(); if (g.status !== 'ok') return; const side = P().side, cur = KL.player(), mem = nowTag() ? KL.members(nowTag()) : null;
  const least = KL.least(), R = g.data.filter((r) => r.side === side && r.pa >= least && (!mem || mem.has(r.key))).sort((a, b) => (sort.up ? 1 : -1) * (a[sort.k] - b[sort.k]) || b.pa - a.pa);
  R.slice(0, full ? R.length : 20).forEach((r) => {
    const tr = el('tr', r.key === cur?.key ? 'is-cur' : ''); tr.dataset.key = r.key; const td = el('td', 'is-text'), d = el('span', 'kl-pname'); d.append(KL.badge(r.team, 'is-s'), link(r.label, () => KL.open(side, r.id))); td.append(d); tr.append(td);
    ['luck', 'ctx', 'form', 'tal', 'all', 'woba', 'xwoba', 'pa', 'ump'].forEach((k) => { const c = el('td', FMT[k] ? '' : r[k] >= .05 ? 'is-up' : r[k] <= -.05 ? 'is-dn' : ''); c.textContent = FMT[k] ? FMT[k](r[k]) : sign(r[k], 1); if (k === sort.k) c.classList.add('kl-luck'); tr.append(c); }); tb.append(tr);
  });
});

// ---------- 公式: the player's unluckiest plate appearance, worked through
const worst = () => { const f = KL.file(); if (!f) return null; const s = dash.data(`sum_${f}`), g = dash.data(`pa_${f}`); if (s.status !== 'ok' || g.status !== 'ok' || !s.data[0]) return null; const r = g.data.find((x) => x.id === s.data[0].worst); return r ? [r, `pa_${f}`] : null; };
const EX = {ev: (v) => num(v, 1), la: (v) => num(v, 0), xwoba: (v) => num(v, 3), woba: (v) => num(v, 3), league: (v) => num(v, 3), total: (v) => sign(v, 2), event: KL.ending};
dash.draw('ex', (n) => {
  const w = worst(), k = n.dataset.k; if (!w) { n.textContent = '—'; return; } const [r, src] = w, bat = P().side === 'bat';
  if (k === 'scene') { n.textContent = `${KL.day(r.date)} ${r.home ? '主場' : '客場'}對${r.opp}第 ${r.inning} 局，${bat ? `對上${r.hand}投 ${r.vs}` : `面對${r.hand}打 ${r.vs}`}`; return; }
  n.replaceChildren(cell(el('span', '', r[k] == null ? '—' : EX[k](r[k])), src, k, `id=${r.id}`));
});
dash.draw('exparts', (box) => { const w = worst(); box.replaceChildren(); if (!w) return; box.append(KL.parts(w[0], w[1], `id=${w[0].id}`)); KL.bars(box); });
