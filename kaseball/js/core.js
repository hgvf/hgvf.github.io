// Data layer: one row per player and game (data/g_*.parquet) becomes candles.
const FILES = ['bat', 'pit'].flatMap((s) => ['ale', 'alc', 'alw', 'nle', 'nlc', 'nlw'].map((d) => `${s}_${d}`));
const KEYS = ['tal', 'opp_', 'plt', 'rol', 'pk', 'hom', 'wea', 'dfn', 'form', 'luck'], WK = ['wind', 'pr', 'w_sp', 'w_pen', 'w_hand', 'w_park', 'w_home', 'w_wea', 'w_dfn', 'w_vel', 'w_form'];
// the four ready-made mixes of factors: 帳面, 去手氣, 純狀態, 純手氣
const MIX = {a: KEYS, n: KEYS.slice(0, -1), f: ['form'], l: ['luck']};
// column letter and divisor of every other metric; they are stored as whole numbers
const COL = {brl: ['b', 1e3], xw: ['x', 1e5], disc: ['d', 1e3], raw: ['r', 1e3], v: ['v', 10], ev: ['e', 10]};

FILES.forEach((f) => dash.loader(`g_${f}`, (rows) => rows.map((r) => {
  const o = {id: `${r.pid}-${r.g}`, pid: r.pid, game: r.g, gid: r.gid ?? null, date: new Date(Date.UTC(2026, 0, 1 + r.d)).toISOString().slice(0, 10), opp: r.o, home: r.h, pa: r.pa, counted: r.k, tension: r.ten / 100, barrels: r.brl, mind: r.mind == null ? null : r.mind / 1e4, body: r.body == null ? null : r.body / 1e4, pr: r.pr ?? null, raw: r};
  KEYS.forEach((k) => { o[k] = r[k === 'opp_' ? 'opp' : k] / 1e4; }); o.total = KEYS.reduce((s, k) => s + o[k], 0);
  let wind = 0; WK.slice(2).forEach((k) => { o[k] = r[k] == null ? null : r[k] / 10; wind += r[k] ?? 0; }); o.wind = o.pr == null ? null : wind / 10;
  return o;
})));

FILES.forEach((f) => dash.calc(`k_${f}`, {
  inputs: [`g_${f}`],
  // 選定球員的比賽做成開高低收、均線、盤前風向、張力、手氣、心理與身體指標，並標出每日 K 線型態
  fn: (all) => {
    const P = dash.params(), bat = P.side === 'bat', games = all.filter((r) => r.pid === Number(P.player) && r.counted).map((r) => ({...r}));
    if (!games.length) return [];
    const SET = bat ? {m1: 5, m2: 20, recent: 10} : {m1: 3, m2: 10, recent: 5};
    const rd = (v, d) => (v == null || !isFinite(v) ? null : Math.round(v * 10 ** d) / 10 ** d);
    const flow = ['idx', 'brl', 'xw', 'disc'].includes(P.metric), dec = {idx: 2, brl: 1, xw: 3, raw: 3, v: 1, ev: 1, disc: 1}[P.metric];
    // 1. open, high, low and close of every game
    let prev = P.metric === 'idx' ? 100 : null;
    games.forEach((g) => {
      const r = g.raw;
      if (P.metric === 'idx') {
        g.open = prev; g.close = Math.round((prev + MIX[P.fac].reduce((s, k) => s + g[k], 0)) * 1e4) / 1e4; g.high = Math.max(g.open, g.close) + r[`u_${P.fac}`] / 1e4; g.low = Math.min(g.open, g.close) - r[`l_${P.fac}`] / 1e4;
      } else {
        const [q, by] = COL[P.metric], v = (p) => (r[`${p}_${q}`] == null ? null : r[`${p}_${q}`] / by), c = v('c');
        // a rolling metric stays where it was when the game added nothing to it
        g.open = flow ? prev ?? v('o') : v('o'); g.close = c ?? (flow ? prev : null); g.high = v('h') ?? g.close; g.low = v('m') ?? g.close;
      }
      if (flow && g.close != null) prev = g.close; g.wn = g.wind == null ? 0 : 1; if (!g.wn) WK.forEach((k) => { g[k] = null; });
    });
    games.forEach((g, i) => { g.luck_recent = i >= SET.recent - 1 ? games.slice(i - SET.recent + 1, i + 1).reduce((s, x) => s + x.luck, 0) : null; });
    // 2. textbook patterns, daily candles of the index only
    games.forEach((g) => { g.pats = ''; });
    if (P.metric === 'idx') for (let t = SET.m2; t < games.length; t++) {
      const g = games[t], C = (k) => (t + 1 - k > 0 ? games[t - k].close : 100), body = g.close - g.open, b1 = games[t - 1].close - games[t - 1].open, b2 = games[t - 2].close - games[t - 2].open;
      const R = games.slice(t - SET.m2 + 1, t + 1), atr = R.reduce((s, x) => s + x.high - x.low, 0) / SET.m2; if (!(atr > 0)) continue;
      const mean = (n, lag) => { let s = 0; for (let j = 0; j < n; j++) s += C(j + lag); return s / n; };
      const m5 = mean(SET.m1, 0), m5p = mean(SET.m1, 1), m20 = mean(SET.m2, 0), m20p = mean(SET.m2, 1); let q = 0; for (let j = 0; j < SET.m2; j++) q += (C(j) - m20) ** 2; const sd = Math.sqrt(q / SET.m2);
      const us = g.high - Math.max(g.open, g.close), ls = Math.min(g.open, g.close) - g.low, ab = Math.abs(body), r = g.high - g.low, dn = g.open < m20p, up = g.open > m20p;
      let gain = 0, loss = 0; for (let j = Math.max(0, t - 13); j <= t; j++) { const m = games[j].close - games[j].open; if (m > 0) gain += m; else loss -= m; } const rsi = gain + loss > 0 ? 100 * gain / (gain + loss) : 50;
      let hi = true, lo = true; for (let j = 1; j <= SET.m2; j++) { if (C(j) >= g.close) hi = false; if (C(j) <= g.close) lo = false; }
      const T = {hammer: dn && r >= .6 * atr && ls >= 2 * ab && us <= .3 * r, star: up && r >= .6 * atr && us >= 2 * ab && ls <= .3 * r,
        bull_engulf: dn && b1 < 0 && body > 0 && body > -b1, bear_engulf: up && b1 > 0 && body < 0 && -body > b1,
        morning: b2 <= -.6 * atr && Math.abs(b1) <= .3 * atr && body >= .5 * Math.abs(b2) && body > 0, evening: b2 >= .6 * atr && Math.abs(b1) <= .3 * atr && -body >= .5 * Math.abs(b2) && body < 0,
        soldiers: body >= .2 * atr && b1 >= .2 * atr && b2 >= .2 * atr, crows: body <= -.2 * atr && b1 <= -.2 * atr && b2 <= -.2 * atr,
        golden: m5 > m20 && m5p <= m20p, death: m5 < m20 && m5p >= m20p, rsi_lo: rsi < 30, rsi_hi: rsi > 70, hi20: hi, lo20: lo, bb_lo: g.close < m20 - 2 * sd, bb_hi: g.close > m20 + 2 * sd, long_red: body >= 1.2 * atr, long_blk: body <= -1.2 * atr};
      g.pats = Object.keys(T).filter((k) => T[k]).join(' ');
    }
    // 3. merge games into days, weeks or months
    const bucket = (d) => { if (P.period === 'm') return d.slice(0, 7); const x = new Date(`${d}T00:00:00Z`); x.setUTCDate(x.getUTCDate() - ((x.getUTCDay() + 6) % 7)); return x.toISOString().slice(0, 10); };
    const out = [], by = new Map();
    for (const g of games) {
      if (g.close == null) continue;
      const key = P.period === 'd' ? `g${g.game}` : bucket(g.date);
      if (!by.has(key)) { const o = {...g, key, from: g.date, to: g.date, games: 1, first: g.game, last: g.game, steps: [g.close]}; by.set(key, o); out.push(o); continue; }
      const o = by.get(key); if (g.wn) { WK.forEach((k) => { if (g[k] != null) o[k] = ((o[k] ?? 0) * o.wn + g[k]) / (o.wn + 1); }); o.wn++; } o.gid = null; o.to = g.date; o.last = g.game; o.games++; o.steps.push(g.close); o.close = g.close; o.high = Math.max(o.high, g.high); o.low = Math.min(o.low, g.low); o.opp = '';
      for (const k of ['pa', 'tension', 'barrels', ...KEYS]) o[k] += g[k];
      for (const k of ['luck_recent', 'mind', 'body']) o[k] = g[k] ?? o[k];
    }
    return out.map((o, i) => {
      const ma = (n) => (i >= n - 1 ? out.slice(i - n + 1, i + 1).reduce((s, x) => s + x.close, 0) / n : null);
      return {key: o.key, from: o.from, to: o.to, games: o.games, first: o.first, last: o.last, opp: o.opp, home: o.home, pa: o.pa, open: rd(o.open, dec), high: rd(o.high, dec), low: rd(o.low, dec), close: rd(o.close, dec), change: rd(o.close - o.open, dec),
        ma_short: rd(ma(SET.m1), dec), ma_long: rd(ma(SET.m2), dec), tension: rd(o.tension, 1), ...Object.fromEntries(WK.map((k) => [k, rd(o[k], k === 'pr' ? 0 : 1)])), gid: o.gid, luck_recent: rd(o.luck_recent, 1), mind: rd(o.mind, 1), body: rd(o.body, 1), barrels: o.barrels,
        tal: rd(o.tal, 2), opp_: rd(o.opp_, 2), plt: rd(o.plt, 2), rol: rd(o.rol, 2), pk: rd(o.pk, 2), hom: rd(o.hom, 2), wea: rd(o.wea, 2), dfn: rd(o.dfn, 2), form: rd(o.form, 2), luck: rd(o.luck, 2), total: rd(KEYS.reduce((s, k) => s + o[k], 0), 2), pats: P.period === 'd' ? o.pats : '', steps: o.steps.map((v) => rd(v, dec) ?? '').join(' ')};
    });
  },
}));

FILES.forEach((f) => dash.calc(`sum_${f}`, {
  inputs: [`g_${f}`],
  // 整季每個因素的得分總和（分）
  fn: (all) => {
    const P = dash.params(), rows = all.filter((r) => r.pid === Number(P.player)); if (!rows.length) return [];
    return [{id: String(P.player), ...Object.fromEntries([...KEYS, 'total'].map((k) => [k, Math.round(rows.reduce((s, r) => s + r[k], 0) * 10) / 10]))}];
  },
}));

FILES.forEach((f) => dash.calc(`vs_${f}`, {
  inputs: [`g_${f}`],
  // 整季對每支球隊的得分總和（分）
  fn: (all) => {
    const pid = Number(dash.params().player), by = new Map(), r1 = (v) => Math.round(v * 10) / 10;
    all.forEach((r) => { if (r.pid !== pid) return; const o = by.get(r.opp) ?? {opp: r.opp, games: 0, total: 0}; o.games++; o.total += r.total; by.set(r.opp, o); });
    return [...by.values()].map((o) => ({...o, total: r1(o.total)})).sort((a, b) => b.total - a.total);
  },
}));

dash.calc('teamboard', {
  inputs: ['boards'],
  // 目前選的排行榜，每隊取球員的平均
  fn: (boards) => {
    const P = dash.params(), by = new Map(); boards.forEach((r) => { const v = r[P.board]; if (r.side !== P.side || v == null) return; const o = by.get(r.team) ?? {team: r.team, n: 0, sum: 0}; o.n++; o.sum += v; by.set(r.team, o); });
    return [...by.values()].map((o) => ({team: o.team, n: o.n, mean: Math.round(o.sum / o.n * 100) / 100}));
  },
});

// Shared helpers for the drawing scripts.
window.KL = (() => {
  const NS = 'http://www.w3.org/2000/svg';
  const sign = (v, d = 1) => (v == null ? '—' : Math.abs(v) < 0.5 / 10 ** d ? (0).toFixed(d) : `${v > 0 ? '+' : '−'}${Math.abs(v).toFixed(d)}`);
  const num = (v, d = 1) => (v == null ? '—' : v < 0 && Math.abs(v) >= 0.5 / 10 ** d ? `−${Math.abs(v).toFixed(d)}` : Math.abs(v).toFixed(d));
  const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; };
  const day = (d) => `${+d.slice(5, 7)}/${+d.slice(8, 10)}`;
  const player = () => { const p = dash.params(), g = dash.data('players'); return g.status === 'ok' ? g.data.find((r) => r.key === `${p.side}-${p.player}`) : null; };
  const file = () => player()?.file ?? null;
  // status line for a chart that has nothing to draw yet; true when the caller should stop
  const wait = (box, ...ids) => {
    const st = ids.map((i) => dash.data(i).status);
    if (st.every((s) => s === 'ok')) { box.classList.remove('dash-skeleton'); return false; }
    const bad = st.some((s) => s === 'error' || s === 'missing');
    box.classList.toggle('dash-skeleton', !bad); box.replaceChildren(el('p', 'kl-empty', bad ? '這一塊的資料沒有載入，請重新整理頁面。' : '')); return true;
  };
  // a tooltip that lives inside its own chart and never leaves it
  const tip = (box) => {
    const t = el('div', 'kl-tip'); t.hidden = true; box.append(t);
    return {hide: () => { t.hidden = true; }, show: (x, y, fill) => { t.replaceChildren(); fill(t); t.hidden = false; const W = box.clientWidth, w = t.offsetWidth, h = t.offsetHeight; t.style.left = `${Math.max(0, Math.min(W - w, x + 14 + w > W ? x - w - 14 : x + 14))}px`; t.style.top = `${Math.max(0, y - h / 2)}px`; }};
  };
  const line = (t, label, value) => { const r = el('div', 'kl-tl'); r.append(el('span', '', label), el('b', '', value)); t.append(r); };
  const candles = () => { const f = file(); const g = f ? dash.data(`k_${f}`) : null; return g && g.status === 'ok' ? g.data : []; };
  // which candles are on screen: a dragged window wins, else the range buttons, else what fits this width
  const view = (n) => {
    if (KL.win) return [Math.max(0, Math.min(KL.win[0], n - 1)), Math.min(n, Math.max(KL.win[1], 1))];
    const p = dash.params(), w = document.querySelector('.kl')?.clientWidth || 1000, keep = p.range === 'all' ? n : Number(p.range) || (w < 640 ? 60 : n);
    return [Math.max(0, n - (p.period === 'd' ? keep : n)), n];
  };
  // chosen: the candle the reader clicked; focus: that one, else the newest on screen; picked: that one, else the biggest move on screen
  const chosen = () => candles().find((c) => c.key === KL.pick) ?? null;
  const shown = () => { const k = candles(), [a, b] = view(k.length); return k.slice(a, b); };
  const focus = () => chosen() ?? shown().at(-1) ?? null;
  const picked = () => chosen() ?? (shown().length ? shown().reduce((m, c) => (Math.abs(c.change) > Math.abs(m.change) ? c : m)) : null);
  const svg = (W, H, label) => d3.create('svg').attr('class', 'kl-svg').attr('width', W).attr('height', H).attr('viewBox', [0, 0, W, H]).attr('role', 'img').attr('aria-label', label);
  // small lookups, rebuilt only when their dataset changes
  const kept = {}, memo = (key, id, make) => { const g = dash.data(id); if (g.status !== 'ok') return null; if (kept[key]?.d !== g.data) kept[key] = {d: g.data, v: make(g.data)}; return kept[key].v; };
  const teams = () => memo('teams', 'teams', (R) => new Map(R.flatMap((r) => [[r.team, r], [r.zh, r]])));
  const tagDefs = () => memo('defs', 'tags', (R) => new Map(R.map((r) => [r.tag, r])));
  const tagsOf = () => memo('of', 'player_tags', (R) => d3.group(R, (r) => r.key));
  const members = (tag) => memo('mem', 'player_tags', (R) => d3.rollup(R, (v) => new Set(v.map((r) => r.key)), (r) => r.tag))?.get(tag) ?? null;
  const game = (gid) => (gid == null ? null : memo('games', 'games', (R) => new Map(R.map((r) => [r.gid, r])))?.get(gid) ?? null);
  // a team's short name in a small plate
  const badge = (team, cls) => { const t = teams()?.get(team), s = el('span', `kl-logo${cls ? ` ${cls}` : ''}`, t?.team ?? team); s.title = t?.zh ?? team; return s; };
  const current = () => String(dash.params().tag ?? '');
  const setTag = (id) => dash.setParams({tag: current() === id ? '' : id});
  // one clickable tag; everything on the page that lists players follows it
  const tag = (id, n) => {
    const d = tagDefs()?.get(id); if (!d) return null; const b = el('button', `kl-t is-${{風格: 'style', 狀態: 'state'}[d.dim] ?? 'id'}`); b.type = 'button'; if (d.dim === '球隊') b.append(badge(id.slice(5)));
    b.append(el('span', '', d.label)); if (n != null) b.append(el('small', '', String(n))); b.setAttribute('aria-pressed', String(current() === id)); b.setAttribute('aria-label', `${d.dim}：${d.label}，看同標籤的球員`); b.addEventListener('click', () => setTag(id)); return b;
  };
  // the ? that keeps an explanation out of the way until it is wanted
  let helps = 0;
  const help = (body) => { const q = el('span', 'kl-q'), b = el('button', 'kl-qb', '?'), t = el('span', 'kl-qt'); b.type = 'button'; b.setAttribute('aria-label', '說明'); t.id = `hx-${helps++}`; t.setAttribute('role', 'tooltip'); b.setAttribute('aria-describedby', t.id); t.append(body); q.append(b, t); return q; };
  const place = (e) => { const q = e.target.closest?.('.kl-q'); if (!q) return; const t = q.querySelector('.kl-qt'), host = q.closest('.kl').getBoundingClientRect(), b = q.getBoundingClientRect(), w = t.offsetWidth; t.style.setProperty('--x', `${Math.round(Math.max(host.left, Math.min(host.right - w, b.left + b.width / 2 - w / 2)) - b.left)}px`); };
  ['pointerover', 'focusin'].forEach((k) => document.addEventListener(k, place));
  return {game, teams, tagDefs, tagsOf, members, badge, tag, setTag, help, NS, sign, num, el, day, player, file, wait, tip, line, candles, view, chosen, focus, picked, svg, pick: null, win: null};
})();

// A link can carry a player or a board that this side does not have; fall back to the usual ones.
dash.onData(() => {
  const p = dash.params(), g = dash.data('players'), b = dash.data('boardmeta');
  if (g.status === 'ok' && !KL.player()) dash.setParams({player: g.data.some((r) => r.key === `${p.side}-660271`) ? 660271 : g.data.find((r) => r.side === p.side).id});
  if (b.status === 'ok' && !b.data.some((r) => r.id === `${p.side}-${p.board}`)) dash.setParams({board: 'luck'});
});

// One number from one row: the element itself says which source, field and row, and data-fmt how to print it.
dash.draw('cell', (n) => {
  const g = dash.data(n.dataset.source), [k, v] = n.dataset.where.split('='), r = g.status === 'ok' ? g.data.find((x) => String(x[k]) === v) : null, x = r?.[n.dataset.field], f = n.dataset.fmt;
  n.textContent = x == null ? '—' : typeof x === 'string' ? x : f?.startsWith('s') ? KL.sign(x, +f[1]) : f?.startsWith('n') ? KL.num(x, +f[1]) : f === ',' ? d3.format(',')(x) : String(x);
});

// Tabs: one section open at a time; the link remembers which.
KL.tab = (id, quiet) => {
  const all = [...document.querySelectorAll('[data-panel]')], ok = all.some((s) => s.id === id) ? id : 'chart';
  all.forEach((s) => { s.hidden = s.id !== ok; });
  document.querySelectorAll('[data-tab]').forEach((b) => { const on = b.dataset.tab === ok; b.setAttribute('aria-selected', String(on)); b.tabIndex = on ? 0 : -1; });
  if (!quiet) dash.setLink(ok);
  dash.refresh();
};
document.querySelectorAll('[data-tab]').forEach((b) => b.addEventListener('click', () => KL.tab(b.dataset.tab)));
document.querySelectorAll('[role="tablist"]').forEach((t) => t.addEventListener('keydown', (e) => {
  const tabs = [...t.querySelectorAll('[data-tab]')], i = tabs.indexOf(document.activeElement), d = {ArrowRight: 1, ArrowLeft: -1}[e.key]; if (!d || i < 0) return;
  e.preventDefault(); const n = tabs[(i + d + tabs.length) % tabs.length]; KL.tab(n.dataset.tab); n.focus();
}));
document.querySelectorAll('[data-goto]').forEach((b) => b.addEventListener('click', () => KL.tab(b.dataset.goto)));
{ const at = location.hash.slice(1), host = at ? document.getElementById(at)?.closest('[data-panel]') : null; KL.tab(host ? host.id : 'chart', true); }
let before = null;
addEventListener('beforeprint', () => { if (before) return; before = [...document.querySelectorAll('[data-panel]')].filter((s) => !s.hidden).map((s) => s.id); document.querySelectorAll('[data-panel]').forEach((s) => { s.hidden = false; }); document.querySelectorAll('.kl details').forEach((d) => { d.open = true; }); dash.refresh(); });
addEventListener('afterprint', () => { if (!before) return; const [id] = before; before = null; KL.tab(id ?? 'chart', true); });
