// A tiny reactive layer: named data sets, values computed from them, and drawings that repaint when either changes.
import * as d3 from './vendor/d3.js';
import {parquetReadObjects} from './vendor/hyparquet.js';

const VERSION = '2'; // bump when the files in data/ change, so browsers fetch them again
// data/ holds what four seasons taught us; data/<season>/ holds the players, their plate appearances and the rankings of one season
const SHARED = ['facts', 'signals', 'factors', 'wind', 'climate', 'alarm', 'opening', 'asks', 'traits', 'traitmeta', 'slump', 'exam', 'memory', 'patterns', 'luckafter', 'nextyear'];
const PER_SEASON = ['season', 'players', 'teams', 'tags', 'player_tags', 'boards', 'boardmeta', 'clutch', 'games', 'parks', 'foes'];
const HERE = new URL('../data/', import.meta.url);

// 2026 is finished and lives here. A season being played lives on the branch kaseball-live, which .github/workflows/kaseball_daily.yml replaces every day;
// its seasons.json says which seasons it holds and how fresh they are. If it cannot be reached, the page simply shows the finished season.
const LIVE = 'https://raw.githubusercontent.com/hgvf/hgvf.github.io/kaseball-live/';
const seasons = [{season: 2026, base: new URL('2026/', HERE), stamp: VERSION}];
try {
  const res = await fetch(`${LIVE}seasons.json`, {cache: 'no-cache', signal: AbortSignal.timeout(5000)});
  if (res.ok) (await res.json()).forEach((s) => seasons.push({season: s.season, base: new URL(`${s.season}/`, LIVE), stamp: s.stamp}));
} catch (e) { console.warn('kaseball-live:', e.message); }
seasons.sort((a, b) => b.season - a.season);

const DEFAULTS = {season: seasons[0].season, side: 'bat', player: 660271, metric: 'idx', fac: 'tohrpawdfl', period: 'd', range: 'auto', pat: 'none', only: '', tag: '', sit: '', board: 'luck'};
const sets = new Map(), makers = new Map(), calcs = new Map(), draws = new Map(), hooks = [];
let reading = null, queued = false, dirty = new Set();

const params = (() => {
  const q = new URLSearchParams(location.search), p = {...DEFAULTS};
  Object.keys(p).forEach((k) => { if (q.has(k)) p[k] = k === 'player' || k === 'season' ? Number(q.get(k)) || p[k] : q.get(k); });
  if (!['bat', 'pit'].includes(p.side)) p.side = DEFAULTS.side; if (!['d', 'w', 'm'].includes(p.period)) p.period = DEFAULTS.period; if (!/^([tohrpawdfl]+|-)$/.test(p.fac)) p.fac = DEFAULTS.fac;
  if (!seasons.some((s) => s.season === p.season)) p.season = DEFAULTS.season;
  if (!['idx', 'brl', 'xw', 'raw', 'v', 'ev', 'disc'].includes(p.metric)) p.metric = DEFAULTS.metric; if (p.only !== 'clutch') p.only = DEFAULTS.only;
  return p;
})();
const remember = (hash = location.hash) => {
  const q = new URLSearchParams(); Object.keys(DEFAULTS).forEach((k) => { if (String(params[k]) !== String(DEFAULTS[k])) q.set(k, params[k]); });
  try { history.replaceState(null, '', `${location.pathname}${q.size ? `?${q}` : ''}${hash}`); } catch { /* file: pages have no history to write */ }
};

const load = (id) => {
  const from = SHARED.includes(id) ? null : seasons.find((s) => s.season === params.season), key = from ? `${from.season}/${id}` : id;
  if (sets.has(key)) return sets.get(key);
  const s = {status: 'loading', data: []}; sets.set(key, s);
  (async () => {
    const res = await fetch(new URL(`${id}.parquet?v=${from?.stamp ?? VERSION}`, from?.base ?? HERE)); if (!res.ok) throw new Error(`${key}: HTTP ${res.status}`);
    const rows = await parquetReadObjects({file: await res.arrayBuffer()}); return makers.has(id) ? makers.get(id)(rows) : rows;
  })().then((data) => { sets.set(key, {status: 'ok', data}); }, (e) => { console.error(e); sets.set(key, {status: 'error', data: []}); }).then(() => touch(id));
  return s;
};
const compute = (id) => {
  const c = calcs.get(id), got = c.inputs.map(load), key = JSON.stringify(params), bad = got.find((g) => g.status !== 'ok');
  if (bad) return {status: bad.status, data: []};
  if (c.key !== key || got.some((g, i) => g.data !== c.from[i])) { c.key = key; c.from = got.map((g) => g.data); c.out = {status: 'ok', data: c.fn(...c.from)}; }
  return c.out;
};
const data = (id) => { const c = calcs.get(id); (c ? c.inputs : [id]).forEach((k) => reading?.add(k)); return c ? compute(id) : load(id); };

const paint = (n) => {
  const fn = draws.get(n.dataset.draw); if (!fn) return;
  if (n.closest('[data-panel][hidden]')) { dirty.add(n); return; } // painted when its tab opens
  dirty.delete(n); const outer = reading; reading = n.reads = new Set();
  try { fn(n); } catch (e) { console.error(n.dataset.draw, e); } finally { reading = outer; }
};
const flush = () => { queued = false; hooks.forEach((f) => f()); [...dirty].filter((n) => n.isConnected).sort((a, b) => (a.compareDocumentPosition(b) & 4 ? -1 : 1)).forEach(paint); dirty.forEach((n) => { if (!n.isConnected) dirty.delete(n); }); };
const soon = () => { if (!queued) { queued = true; requestAnimationFrame(flush); } };
const mark = (test, root = document) => { root.querySelectorAll('[data-draw]').forEach((n) => { if (test(n)) dirty.add(n); }); soon(); };
const touch = (id) => mark((n) => !n.reads || n.reads.has(id));

const dash = {
  params: () => params, seasons: seasons.map((s) => s.season), data,
  setParams: (patch) => { Object.assign(params, patch); remember(); mark(() => true); },
  loader: (id, fn) => makers.set(id, fn),
  calc: (id, {inputs, fn}) => calcs.set(id, {inputs, fn, key: null, from: [], out: null}),
  draw: (name, fn) => { if (fn) { draws.set(name, fn); mark((n) => n.dataset.draw === name); } else document.querySelectorAll(`[data-draw="${name}"]`).forEach(paint); },
  onData: (fn) => { hooks.push(fn); soon(); },
  setLink: (id) => { remember(`#${id}`); },
  refresh: flush,
};
// charts are drawn to fit, so a new width means a new drawing
let width = 0; new ResizeObserver(([e]) => { const w = Math.round(e.contentRect.width); if (w === width) return; const first = !width; width = w; if (!first) mark((n) => n.dataset.draw !== 'cell'); }).observe(document.querySelector('.kl'));
document.addEventListener('toggle', (e) => { if (e.target.open) mark(() => true, e.target); }, true);
// once the first view is up, fetch the small tables of the other tabs
addEventListener('load', () => (window.requestIdleCallback ?? setTimeout)(() => [...PER_SEASON, ...SHARED].forEach(load)));

window.d3 = d3; window.dash = dash;
