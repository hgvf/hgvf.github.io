// 同條件比較: what a game was like (date, park, weather, opponent…) as tags. Pick some, and every player is ranked over just the games that fit them all.
import './core.js';
const {el, sign, day} = KL, P = () => dash.params();
const band = (v, lo, hi) => (v <= lo ? 0 : v >= hi ? 2 : 1), BLOWS = ['吹出', '吹進', '橫風'], BLOW = {吹出: 'out', 吹進: 'in', 橫風: 'side', 亂風: 'vary'}, LEAST = 30, sideOf = () => P().side, folk = () => (sideOf() === 'bat' ? '打者' : '投手');
const windId = (g) => (g.wind_dir === '無風' || !g.wind_mph ? '無風' : BLOWS.includes(g.wind_dir) ? `${g.wind_dir}${g.wind_mph >= 8 ? 1 : 0}` : g.wind_dir);
// extreme heat and cold get a thermometer; both limits are in °C
const COLD = 10, HOT = 32, warmth = (v) => (v <= COLD ? 0 : v <= 18 ? 1 : v <= 26 ? 2 : v < HOT ? 3 : 4), HEAT = {0: ['cold', '寒冷'], 4: ['hot', '炎熱']};
// one letter a kind; test() sees one player's game: r.g is the game, r.opp the other team, r.pr how hard the opponent was
const KIND = {
  d: (v) => { const [a, b = a] = v.split('_'); return {label: a === b ? day(a) : `${day(a)}–${day(b)}`, test: (r) => r.g.date >= a && r.g.date <= b}; },
  h: (v) => ({label: v === '1' ? '主場' : '客場', icons: [v === '1' ? 'home' : 'away'], test: (r) => r.h === +v}),
  o: (v) => ({label: `對${KL.teams()?.get(v)?.zh ?? v}`, team: v, test: (r) => r.opp === v}),
  p: (v) => ({label: v, test: (r) => r.g.park === v}),
  t: (v) => ({label: [`${COLD}°C 以下`, `${COLD + 1}–18°C`, '19–26°C', `27–${HOT - 1}°C`, `${HOT}°C 以上`][v], icons: HEAT[v] ? [HEAT[v][0]] : [], test: (r) => r.g.temp != null && warmth(r.g.temp) === +v}),
  r: (v) => ({label: v, icons: [v === '巨蛋' ? 'dome' : 'roof'], test: (r) => r.g.roof === v}),
  w: (v) => ({icons: ['wind', ...(BLOW[v.slice(0, 2)] ? [BLOW[v.slice(0, 2)]] : [])], label: /\d$/.test(v) ? `${v.slice(0, -1)} ${v.at(-1) === '1' ? '8 mph 以上' : '7 mph 以下'}` : v, test: (r) => r.g.roof === '露天' && windId(r.g) === v}),
  y: (v) => ({label: v, icons: [v === '日場' ? 'sun' : 'moon'], test: (r) => r.g.day === v}),
  q: (v) => ({label: ['對手 PR 33 以下', '對手 PR 34–66', '對手 PR 67 以上'][v], test: (r) => r.pr != null && band(r.pr, 33, 67) === +v}),
};
const ids = () => String(P().sit ?? '').split(',').filter((i) => KIND[i[0]] && i[1] === ':'), read = (id) => ({id, ...KIND[id[0]](id.slice(2))});
// a second tag of the same kind takes the place of the first: a game has one park
const toggle = (id) => { const now = ids(); dash.setParams({sit: (now.includes(id) ? now.filter((i) => i !== id) : [...now.filter((i) => i[0] !== id[0]), id]).join(',')}); };
const keepFocus = (box, make) => { const f = box.contains(document.activeElement) ? document.activeElement.dataset.f : null; make(); if (f) [...box.querySelectorAll('[data-f]')].find((n) => n.dataset.f === f)?.focus({preventScroll: true}); };

// the tags of the chosen candle
dash.draw('oneh', (n) => keepFocus(n, () => {
  const c = KL.picked(), on = ids(); n.replaceChildren(); if (!c) return;
  // tip: the words an icon stands for, on hover
  const chip = (id, text, {team, tip} = {}) => {
    const x = el(id ? 'button' : 'span', 'kl-t'), {label, icons = []} = id ? read(id) : {}; if (team) { const b = KL.badge(team); b.removeAttribute('title'); x.append(b); } x.append(...icons.map((k) => KL.mark(k))); if (text) x.append(el('span', '', text)); n.append(x); if (!id) return;
    x.type = 'button'; x.dataset.f = id; if (tip) x.dataset.tip = tip; else x.title = `比較${label}的比賽`; x.setAttribute('aria-pressed', String(on.includes(id))); x.setAttribute('aria-label', `${[tip, text].filter(Boolean).join(' ')}，比較${label}的比賽`); x.addEventListener('click', () => toggle(id));
  };
  chip(`d:${c.from === c.to ? c.from : `${c.from}_${c.to}`}`, c.from === c.to ? day(c.from) : `${day(c.from)}–${day(c.to)}`);
  if (c.games > 1) chip('', `${c.games} 場`); else if (c.opp) { chip(`h:${c.home ? 1 : 0}`, '', {tip: c.home ? '主場' : '客場'}); const t = KL.teams()?.get(c.opp); if (t) chip(`o:${t.team}`, '', {team: c.opp, tip: t.zh}); }
  const g = KL.game(c.gid);
  if (g) { chip(`p:${g.park}`, g.park); if (g.temp != null) { const w = warmth(g.temp); chip(`t:${w}`, `${g.temp}°C`, {tip: HEAT[w]?.[1]}); } if (g.roof !== '露天') chip(`r:${g.roof}`, '', {tip: g.roof}); else { const w = windId(g); chip(`w:${w}`, `${w === '無風' ? 0 : g.wind_mph} mph`, {tip: w === '無風' ? w : g.wind_dir}); } chip(`y:${g.day}`, '', {tip: g.day}); }
  if (c.pr != null) chip(`q:${band(c.pr, 33, 67)}`, `對手 PR ${c.pr}`);
}));

['bat', 'pit'].forEach((s) => dash.calc(`same_${s}`, {
  inputs: [`days_${s}`, 'games', 'players', 'player_tags', 'teams'],
  // 只取符合所有條件的比賽，算出每個人的合計（分）和每 100 打席幾分；有選標籤時，只比同標籤的人
  fn: (days, games, players, tags) => {
    const C = ids().map(read), G = new Map(games.map((g) => [g.gid, g])), W = new Map(players.filter((p) => p.side === s).map((p) => [p.id, p])), t = String(P().tag ?? ''), mem = t ? new Set(tags.filter((r) => r.tag === t).map((r) => r.key)) : null, by = new Map();
    if (!C.length) return [];
    days.forEach((d) => {
      const p = W.get(d.pid), g = G.get(d.gid); if (!p || !g || (mem && !mem.has(p.key))) return; const r = {h: d.h, pr: d.pr, g, opp: d.h ? g.away : g.home}; if (!C.every((c) => c.test(r))) return;
      const o = by.get(d.pid) ?? {key: p.key, id: p.id, label: p.label, team: p.team, games: 0, pa: 0, all: 0, form: 0, luck: 0}; o.games++; o.pa += d.n; ['all', 'form', 'luck'].forEach((k) => { o[k] += d[k]; }); by.set(d.pid, o);
    });
    return [...by.values()].map((o) => ({...o, ...Object.fromEntries(['all', 'form', 'luck'].flatMap((k) => [[k, Math.round(o[k]) / 100], [`${k}_r`, Math.round(o[k] / o.pa * 100) / 100]]))}));
  },
}));

dash.draw('icon', (n) => n.replaceChildren(KL.icon(n.dataset.k)));
// an answer written in the page becomes its icon
dash.draw('verdict', (n) => { if (!n.firstElementChild) n.replaceChildren(KL.verdict(n.textContent)); });
dash.draw('mark', (n) => n.replaceChildren(KL.mark(n.dataset.k)));

let by = 'all', rate = false;
dash.draw('same', (box) => keepFocus(box, () => {
  const C = ids().map(read); box.hidden = !C.length; box.replaceChildren(); if (!C.length) return;
  const seg = (name, list, now, then) => { const s = el('div', 'kl-seg'); s.setAttribute('role', 'group'); s.setAttribute('aria-label', name); list.forEach(([k, t]) => { const b = el('button', '', t); b.type = 'button'; b.dataset.f = `${name}${k}`; b.setAttribute('aria-pressed', String(k === now)); b.addEventListener('click', () => { then(k); dash.draw('same'); }); s.append(b); }); return s; };
  const head = el('div', 'kl-samehead'), pills = el('div', 'kl-tags'), t = String(P().tag ?? ''), per = sideOf() === 'bat' ? '每 100 打席' : '每 100 名打者', unit = sideOf() === 'bat' ? `${LEAST} 個打席` : `${LEAST} 名打者`;
  C.forEach((c) => { const b = el('button', 'kl-t'); b.type = 'button'; b.dataset.f = `x${c.id}`; if (c.team) b.append(KL.badge(c.team)); b.append(...(c.icons ?? []).map((k) => KL.mark(k)), el('span', '', c.label), el('small', '', '×')); b.setAttribute('aria-label', `拿掉條件：${c.label}`); b.addEventListener('click', () => toggle(c.id)); pills.append(b); });
  const who = t ? KL.tag(t, null, true) : null; pills.append(who ?? el('span', 'kl-chip', `全部${folk()}`));
  pills.append(KL.help(`只算符合這些條件的比賽，單位是分。可以再點其他條件疊加，也可以點上面球員的標籤（例如生於日本）縮小範圍。「${per}」只列滿 ${unit}的人，場次少時多半是運氣。`));
  head.append(pills, seg('比什麼', [['all', '漲幅'], ['form', '狀態'], ['luck', '手氣']], by, (k) => { by = k; }), seg('怎麼算', [[false, '合計'], [true, per]], rate, (k) => { rate = k; })); box.append(head);
  const src = `same_${sideOf()}`, g = dash.data(src); if (g.status !== 'ok') { box.append(el('p', 'kl-empty', g.status === 'error' ? '這一塊的資料沒有載入，請重新整理頁面。' : '計算中…')); return; }
  const k = rate ? `${by}_r` : by, R = g.data.filter((r) => !rate || r.pa >= LEAST).sort((a, b) => b[k] - a[k] || b.pa - a.pa), me = KL.player(), i = R.findIndex((r) => r.key === me?.key), mine = g.data.find((r) => r.key === me?.key);
  if (!R.length) { box.append(el('p', 'kl-empty', g.data.length ? `這些條件下還沒有人滿 ${unit}，請改看合計。` : '沒有符合這些條件的比賽。')); return; }
  const cell = (n, r) => { n.dataset.source = src; n.dataset.field = k; n.dataset.where = `key=${r.key}`; return n; }, tone = (v) => (v >= .05 ? 'is-up' : v <= -.05 ? 'is-dn' : '');
  if (me) { const p = el('p', 'kl-sameme'); if (i >= 0) p.append(el('b', '', me.label), ` 第 ${i + 1} 名，共 ${R.length} 位${folk()}，`, cell(el('b', tone(R[i][k]), sign(R[i][k], 1)), R[i]), ` 分（${R[i].games} 場）`); else p.append(el('b', '', me.label), mine ? ` 只有 ${mine.pa} 個打席，不列入排名（共 ${R.length} 位）` : ` 沒有符合的比賽（共 ${R.length} 位${folk()}）`); box.append(p); }
  const ext = d3.extent(R, (r) => r[k]), two = el('div', 'kl-half'), dom = [Math.min(0, ext[0]), Math.max(0, ext[1])];
  [['最高', R.slice(0, 10)], ['最低', R.slice(10).slice(-10).reverse()]].forEach(([name, S]) => {
    if (!S.length) return; const d = el('div'), ol = el('ol', 'kl-board is-same'); d.append(el('h3', '', name), ol); two.append(d);
    S.forEach((r) => { const li = el('li', r.key === me?.key ? 'is-cur' : ''), b = el('button', 'kl-link', r.label), c = tone(r[k]); b.type = 'button'; b.addEventListener('click', () => { KL.pick = null; KL.win = null; dash.setParams({player: r.id}); }); li.append(el('span', 'kl-no', String(R.indexOf(r) + 1)), KL.badge(r.team), b, KL.track(r[k], dom, 0, c), cell(el('b', c, sign(r[k], 1)), r), el('small', '', `${r.games} 場`)); ol.append(li); });
  });
  box.append(two);
}));
