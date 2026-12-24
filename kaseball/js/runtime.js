// A tiny reactive layer: named data sets, values computed from them, and drawings that repaint when either changes.
import * as d3 from './vendor/d3.js';
import {parquetReadObjects} from './vendor/hyparquet.js';

const VERSION = '1'; // bump when the files in data/ change, so browsers fetch them again
const DEFAULTS = {side: 'bat', player: 660271, metric: 'idx', fac: 'a', period: 'd', range: 'auto', pat: 'none', tag: '', board: 'luck'};
const sets = new Map(), makers = new Map(), calcs = new Map(), draws = new Map(), hooks = [];
let reading = null, queued = false, dirty = new Set();

const params = (() => {
  const q = new URLSearchParams(location.search), p = {...DEFAULTS};
  Object.keys(p).forEach((k) => { if (q.has(k)) p[k] = k === 'player' ? Number(q.get(k)) || p[k] : q.get(k); });
  if (!['bat', 'pit'].includes(p.side)) p.side = DEFAULTS.side; if (!['d', 'w', 'm'].includes(p.period)) p.period = DEFAULTS.period; if (!['a', 'n', 'f', 'l'].includes(p.fac)) p.fac = DEFAULTS.fac;
  if (!['idx', 'brl', 'xw', 'raw', 'v', 'ev', 'disc'].includes(p.metric)) p.metric = DEFAULTS.metric;
  return p;
})();
const remember = (hash = location.hash) => {
  const q = new URLSearchParams(); Object.keys(DEFAULTS).forEach((k) => { if (String(params[k]) !== String(DEFAULTS[k])) q.set(k, params[k]); });
  try { history.replaceState(null, '', `${location.pathname}${q.size ? `?${q}` : ''}${hash}`); } catch { /* file: pages have no history to write */ }
};

const load = (id) => {
  if (sets.has(id)) return sets.get(id);
  const s = {status: 'loading', data: []}; sets.set(id, s);
  (async () => {
    const res = await fetch(new URL(`../data/${id}.parquet?v=${VERSION}`, import.meta.url)); if (!res.ok) throw new Error(`${id}: HTTP ${res.status}`);
    const rows = await parquetReadObjects({file: await res.arrayBuffer()}); return makers.has(id) ? makers.get(id)(rows) : rows;
  })().then((data) => { sets.set(id, {status: 'ok', data}); }, (e) => { console.error(e); sets.set(id, {status: 'error', data: []}); }).then(() => touch(id));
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
  params: () => params, data,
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
const rest = ['facts', 'players', 'teams', 'tags', 'player_tags', 'boards', 'boardmeta', 'games', 'signals', 'factors', 'wind', 'climate', 'parks', 'foes', 'alarm', 'opening', 'asks', 'traits', 'traitmeta', 'slump', 'exam', 'memory', 'patterns', 'luckafter', 'nextyear'];
addEventListener('load', () => (window.requestIdleCallback ?? setTimeout)(() => rest.forEach(load)));

window.d3 = d3; window.dash = dash;
