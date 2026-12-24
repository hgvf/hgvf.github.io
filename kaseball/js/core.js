// Data layer: one row per plate appearance (data/<season>/pa_*.parquet) becomes candles.
import './runtime.js';
import {ICON, FLAG} from './icons.js';
const FILES = ['bat', 'pit'].flatMap((s) => ['ale', 'alc', 'alw', 'nle', 'nlc', 'nlw'].map((d) => `${s}_${d}`));
const KEYS = ['tal', 'opp_', 'plt', 'rol', 'pk', 'hom', 'wea', 'dfn', 'form', 'luck'], WK = ['wind', 'pr', 'w_sp', 'w_pen', 'w_hand', 'w_park', 'w_home', 'w_wea', 'w_dfn', 'w_vel', 'w_form'];
// 檔案裡都是整數：十個因素和 wOBA 是千分之一，乘上當季的 rpw（1.000 wOBA 值幾分）換算成得分（分）後正數代表對這位球員有利
FILES.forEach((f) => dash.loader(`pa_${f}`, (raw) => {
  const run = (v, w) => Math.round(v * w / 1e7 * 1e4) / 1e4, by = (v, d) => (v == null ? null : v / d); let k = 0, last = '';
  return raw.map((r) => {
    const at = `${r.pid}-${r.g}`, w = r.rpw, pre = KEYS.slice(0, 8).reduce((s, q) => s + r[q], 0); k = at === last ? k + 1 : 1; last = at;
    const o = {id: `${at}-${k}`, pid: r.pid, game: r.g, n: k, date: r.date, opp: r.opp, home: r.h, inning: r.i, vs: r.vs, hand: r.s ? '右' : '左', event: r.event, counted: r.q,
      who: `${r.vs}（${r.s ? '右' : '左'}）`, result: r.event, ev: by(r.ev, 10), la: r.la ?? null, barrel: r.b, hard: r.ev >= 950 ? 1 : 0, swing: by(r.sw, 10), fast: r.sw >= 750 ? 1 : 0, tense: r.li >= 150 ? 1 : 0, woba: r.w / 1000, xwoba: r.x / 1000, league: r.mu / 1000,
      base: run(pre, w), total: run(pre + r.form + r.luck, w), tension: r.li / 100, ump: by(r.ump, 1000), speed: by(r.v, 10), speed_n: r.vn, act: r.c, act_exp: (r.ce ?? 0) / 100, act_n: r.cn, gid: r.gid ?? null, pr: r.pr ?? null};
    KEYS.forEach((q) => { o[q] = run(r[q], w); });
    // 開打前就知道的順逆風：紅 K 機率多或少幾個百分點，同一場的每個打席都一樣
    let wind = 0; WK.slice(2).forEach((q) => { o[q] = by(r[q], 10); wind += r[q] ?? 0; }); o.wind = o.pr == null ? null : wind / 10;
    return o;
  });
}));

// 選定的球員；「關鍵時刻」只留張力 1.5 以上的打席
const rowsFor = (pa) => { const p = dash.params(), id = Number(p.player); return pa.filter((r) => r.pid === id && (p.only !== 'clutch' || r.tense)); };

FILES.forEach((f) => dash.calc(`k_${f}`, {
  inputs: [`pa_${f}`],
  // 選定球員的打席依序累加，做成開高低收、均線、盤前風向、張力、手氣、心理與身體指標，並標出每日 K 線型態
  fn: (pa) => {
    const P = dash.params(), bat = P.side === 'bat', rows = rowsFor(pa);
    if (!rows.length) return [];
    const on = KEYS.filter((_, i) => String(P.fac).includes('tohrpawdfl'[i]));
    const SET = bat ? {m1: 5, m2: 20, recent: 10, body: 5} : {m1: 3, m2: 10, recent: 5, body: 1};
    const rd = (v, d) => (v == null || !isFinite(v) ? null : Math.round(v * 10 ** d) / 10 ** d);
    // 1. the "price" after every plate appearance
    const flow = ['idx', 'brl', 'xw', 'disc'].includes(P.metric), dec = {idx: 2, brl: 1, xw: 3, raw: 3, v: 1, ev: 1, disc: 1}[P.metric];
    const rolling = (num, den, need, min) => {
      let N = 0, D = 0, a = 0;
      return rows.map((_, i) => { N += num(rows[i]); D += den(rows[i]); while (D - den(rows[a]) >= need) { N -= num(rows[a]); D -= den(rows[a]); a++; } return D >= min ? N / D : null; });
    };
    let path, sum = 100;
    if (P.metric === 'idx') path = rows.map((r) => (sum += on.reduce((s, k) => s + r[k], 0)));
    else if (P.metric === 'brl') path = rolling((r) => (r.ev == null ? 0 : 100 * r.barrel), (r) => (r.ev == null ? 0 : 1), 50, 20);
    else if (P.metric === 'xw') path = rolling((r) => r.counted * r.xwoba, (r) => r.counted, 100, 30);
    else if (P.metric === 'disc') path = rolling((r) => 100 * (r.act - r.act_exp), (r) => r.act_n, bat ? 150 : 300, bat ? 60 : 120);
    else if (P.metric === 'raw') path = rows.map((r) => (r.counted ? r.xwoba : null));
    else if (P.metric === 'v') path = rows.map((r) => r.speed);
    else path = rows.map((r) => r.ev);
    // 2. one candle per game
    const games = []; let prev = P.metric === 'idx' ? 100 : null;
    for (let i = 0; i < rows.length;) {
      let j = i; while (j < rows.length && rows[j].game === rows[i].game) j++;
      const g = rows.slice(i, j); if (!g.some((r) => r.counted)) { i = j; continue; }
      const v = path.slice(i, j).filter((x) => x != null), add = (k) => g.reduce((s, r) => s + (r[k] ?? 0), 0);
      const o = flow ? prev ?? v[0] : v[0], c = v.length ? v[v.length - 1] : o, all = flow ? [o, ...v] : v;
      const G = {game: rows[i].game, date: rows[i].date, opp: rows[i].opp, home: rows[i].home, pa: g.length, open: o ?? null, close: c ?? null, high: all.length && all[0] != null ? Math.max(...all) : null, low: all.length && all[0] != null ? Math.min(...all) : null,
        tension: add('tension'), barrels: add('barrel'), sp: g.reduce((s, r) => s + (r.speed == null ? 0 : r.speed * r.speed_n), 0), sn: g.reduce((s, r) => s + (r.speed == null ? 0 : r.speed_n), 0), an: g.reduce((s, r) => s + r.act - r.act_exp, 0), ad: add('act_n')};
      const w = rows[i]; G.gid = w.gid; G.wn = w.wind == null ? 0 : 1; WK.forEach((k) => { G[k] = G.wn ? w[k] ?? null : null; });
      KEYS.forEach((k) => { G[k] = add(k); }); G.steps = path.slice(i, j); if (flow && c != null) prev = c;
      games.push(G); i = j;
    }
    // 3. indicators that only look backwards
    games.forEach((g, i) => {
      const W = games.slice(Math.max(0, i - SET.recent + 1), i + 1), S = (a, k) => a.reduce((s, x) => s + x[k], 0), full = i >= SET.recent - 1;
      g.luck_recent = full ? S(W, 'luck') : null;
      g.mind = full && S(W, 'ad') ? (bat ? 100 : -100) * S(W, 'an') / S(W, 'ad') : null;
      const B = games.slice(Math.max(0, i - SET.body + 1), i + 1), Z = games.slice(0, Math.max(0, i - SET.body + 1));
      g.body = S(Z, 'sn') >= 60 && S(B, 'sn') >= 5 ? S(B, 'sp') / S(B, 'sn') - S(Z, 'sp') / S(Z, 'sn') : null;
    });
    // 4. textbook patterns, daily candles of the index only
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
    // 5. merge games into days, weeks or months
    const bucket = (d) => { if (P.period === 'm') return d.slice(0, 7); const x = new Date(`${d}T00:00:00Z`); x.setUTCDate(x.getUTCDate() - ((x.getUTCDay() + 6) % 7)); return x.toISOString().slice(0, 10); };
    const out = [], by = new Map();
    for (const g of games) {
      if (g.close == null) continue;
      const key = P.period === 'd' ? `g${g.game}` : bucket(g.date);
      if (!by.has(key)) { const o = {...g, key, from: g.date, to: g.date, games: 1, first: g.game, last: g.game, steps: P.period === 'd' ? g.steps : [g.close]}; by.set(key, o); out.push(o); continue; }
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
  inputs: [`pa_${f}`],
  // 整季每個因素的得分總和（分），以及最冤的一個打席
  fn: (pa) => {
    const P = dash.params(), rows = rowsFor(pa); if (!rows.length) return [];
    return [{id: String(P.player), ...Object.fromEntries([...KEYS, 'total'].map((k) => [k, Math.round(rows.reduce((s, r) => s + r[k], 0) * 10) / 10])), worst: rows.reduce((m, r) => (r.luck < m.luck ? r : m)).id}];
  },
}));

FILES.forEach((f) => dash.calc(`vs_${f}`, {
  inputs: [`pa_${f}`],
  // 整季對每支球隊的得分總和（分）
  fn: (pa) => {
    const by = new Map(), r1 = (v) => Math.round(v * 10) / 10;
    rowsFor(pa).forEach((r) => { const o = by.get(r.opp) ?? {opp: r.opp, g: new Set(), total: 0}; o.g.add(r.game); o.total += r.total; by.set(r.opp, o); });
    return [...by.values()].map((o) => ({opp: o.opp, games: o.g.size, total: r1(o.total)})).sort((a, b) => b.total - a.total);
  },
}));

dash.calc('teamboard', {
  inputs: ['boards', 'season'],
  // 目前選的排行榜，每隊取上榜球員的平均
  fn: (boards, season) => {
    const P = dash.params(), least = season[0]?.rank ?? 0, by = new Map(); boards.forEach((r) => { const v = r[P.board]; if (r.side !== P.side || v == null || r.pa < least) return; const o = by.get(r.team) ?? {team: r.team, n: 0, sum: 0}; o.n++; o.sum += v; by.set(r.team, o); });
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
  // plate appearances it takes to be ranked; players below it have a page of their own but stay out of the rankings
  const least = () => { const g = dash.data('season'); return g.status === 'ok' ? g.data[0]?.rank ?? 0 : 0; };
  // an icon that stands in for a word; the word shows on hover and is read aloud
  const pic = (k, z = 15) => `<svg viewBox="0 0 24 24" width="${z}" height="${z}" aria-hidden="true">${ICON[k]}</svg>`;
  const mark = (k, name, cls = '', z = 14) => { const s = el('span', `kl-mk${cls ? ` ${cls}` : ''}`); s.innerHTML = pic(k, z); if (name) { s.setAttribute('role', 'img'); s.setAttribute('aria-label', name); s.dataset.tip = name; } return s; };
  const ANSWER = {會: 'yes', 有差: 'yes', 有用: 'yes', 有一點: 'half', 一點點: 'half', 一半: 'half', 不會: 'no', 沒差: 'no', 沒用: 'no', 相反: 'anti'};
  const verdict = (word) => mark(ANSWER[word], word, `kl-vd is-${ANSWER[word]}`, 13);
  // Barrel, HardHit and Fast Swing
  const HIT = {barrel: 'Barrel', hard: 'HardHit', fast: 'Fast Swing'}, glyphs = (r) => Object.keys(HIT).filter((k) => r[k]);
  const icon = (k, r) => { const s = mark(k, k === 'fast' && r ? `${HIT[k]} ${r.swing.toFixed(1)} mph` : HIT[k], '', 15); s.className = `kl-ic is-${k}`; return s; };
  const icons = (r) => glyphs(r).map((k) => icon(k, r));
  // results in scorekeeping shorthand; KL is a strikeout looking, written as a mirrored K
  const ENDS = {'1B': '一壘安打', '2B': '二壘安打', '3B': '三壘安打', HR: '全壘打', BB: '保送', IBB: '故意四壞', HBP: '觸身球', K: '揮棒三振', KL: '沒揮棒的三振', GO: '滾地球出局', FO: '飛球出局', LO: '平飛球出局', PO: '小飛球出局', OUT: '出局', FC: '野手選擇或封殺', GIDP: '滾地球雙殺', DP: '雙殺', TP: '三殺', SF: '高飛犧牲打', SH: '犧牲觸擊', E: '失誤上壘', CI: '捕手妨礙打擊'};
  const ending = (code) => { const [a, b] = code.split(' '); return `${ENDS[a] ?? a}${b ? '，雙殺' : ''}`; };
  const result = (code) => { const s = el('span', 'kl-ev'), [a, b] = code.split(' '); s.setAttribute('role', 'img'); s.setAttribute('aria-label', ending(code)); s.dataset.tip = ending(code); s.append(a === 'KL' ? el('span', 'kl-flip', 'K') : a, b ? ` ${b}` : ''); return s; };
  // a value on its line, measured from the middle
  const track = (v, [a, b], mid, tone) => { const h = el('span', 'kl-track'); requestAnimationFrame(() => { const W = h.clientWidth; if (W < 24) return; const x = d3.scaleLinear([a, b], [6, W - 6]), s = d3.create('svg').attr('width', W).attr('height', 14).attr('aria-hidden', 'true'); s.append('line').attr('class', 'kl-axis').attr('x1', 0).attr('x2', W).attr('y1', 7).attr('y2', 7); s.append('line').attr('class', 'kl-avg').attr('x1', x(mid)).attr('x2', x(mid)).attr('y1', 2).attr('y2', 12).attr('opacity', .45); s.append('line').attr('class', `kl-stem ${tone}`).attr('x1', x(mid)).attr('x2', x(v)).attr('y1', 7).attr('y2', 7); s.append('circle').attr('class', `kl-dot ${tone}`).attr('cx', x(v)).attr('cy', 7).attr('r', 4.5); h.replaceChildren(s.node()); }); return h; };
  const current = () => String(dash.params().tag ?? '');
  const setTag = (id) => dash.setParams({tag: current() === id ? '' : id});
  // a team's plate, a flag or a position's short name says a tag without its words
  const POS = {捕手: 'C', 一壘手: '1B', 二壘手: '2B', 三壘手: '3B', 游擊手: 'SS', 左外野手: 'LF', 中外野手: 'CF', 右外野手: 'RF', 外野手: 'OF', 指定打擊: 'DH', 先發投手: 'SP', 後援投手: 'RP'}, pos = (name) => POS[name] ?? name;
  const flag = (land) => { if (!FLAG[land]) return null; const s = el('span', 'kl-nat'); s.innerHTML = `<svg viewBox="0 0 24 16" width="18" height="12" aria-hidden="true">${FLAG[land]}</svg>`; return s; };
  const face = (id, d) => (d.dim === '球隊' ? badge(id.slice(5)) : d.dim === '出生地' ? flag(id.slice(5)) : POS[d.label] ? el('span', '', POS[d.label]) : null);
  // the arm or side of an opponent: R or L after the name
  const hand = (r, verb) => { const s = el('span', 'kl-hand', r.hand === '右' ? 'R' : 'L'); s.setAttribute('role', 'img'); s.setAttribute('aria-label', `${r.hand}${verb}`); s.dataset.tip = `${r.hand}${verb}`; return s; };
  // one clickable tag; everything on the page that lists players follows it. `full` spells it out beside its icon
  const tag = (id, n, full = n != null) => {
    const d = tagDefs()?.get(id); if (!d) return null; const b = el('button', `kl-t is-${{風格: 'style', 狀態: 'state'}[d.dim] ?? 'id'}`), f = face(id, d); b.type = 'button'; if (f) { f.removeAttribute('title'); b.append(f); }
    if (!f || full) b.append(el('span', '', d.label)); else b.dataset.tip = d.label; if (n != null) b.append(el('small', '', String(n))); b.setAttribute('aria-pressed', String(current() === id)); b.setAttribute('aria-label', `${d.dim}：${d.label}，看同標籤的球員`); b.addEventListener('click', () => setTag(id)); return b;
  };
  // the ? that keeps an explanation out of the way until it is wanted; with a name, the name itself opens it
  let helps = 0;
  const help = (body, name) => { const q = el('span', 'kl-q'), b = el('button', name ? 'kl-qn' : 'kl-qb', name ?? '?'), t = el('span', 'kl-qt'); b.type = 'button'; if (!name) b.setAttribute('aria-label', '說明'); t.id = `hx-${helps++}`; t.setAttribute('role', 'tooltip'); b.setAttribute('aria-describedby', t.id); t.append(body); q.append(b, t); return q; };
  // a word shown beside an icon opens to the left where the right side has no room
  const room = (e) => { const x = e.target.closest?.('[data-tip]'); if (!x) return; const host = (x.closest('.kl-scroll,.kl') ?? document.body).getBoundingClientRect(); x.classList.toggle('is-left', x.getBoundingClientRect().right + 16 + 12.5 * x.dataset.tip.length > Math.min(host.right, innerWidth)); };
  const place = (e) => { room(e); const q = e.target.closest?.('.kl-q'); if (!q) return; const t = q.querySelector('.kl-qt'), host = q.closest('.kl').getBoundingClientRect(), b = q.getBoundingClientRect(), w = t.offsetWidth; t.style.setProperty('--x', `${Math.round(Math.max(host.left, Math.min(host.right - w, b.left + b.width / 2 - w / 2)) - b.left)}px`); };
  ['pointerover', 'focusin'].forEach((k) => document.addEventListener(k, place));
  return {ending, result, least, ICON, pic, mark, verdict, glyphs, icon, icons, pos, hand, track, rowsFor, game, teams, tagDefs, tagsOf, members, badge, tag, setTag, help, NS, sign, num, el, day, player, file, wait, tip, line, candles, view, chosen, focus, picked, svg, pick: null, win: null};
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
