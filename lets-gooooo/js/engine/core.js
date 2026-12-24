// core.js — time, tracks and text helpers shared by every view. Times are minutes from local midnight of battle.date.
export const RAD = Math.PI / 180, KY = 110.57, NM = 1.852;
export const lerp = (a, b, p) => a + (b - a) * p;
export const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const pad = n => String(n).padStart(2, '0');
export const col = s => ({ a: 'var(--a)', b: 'var(--b)', n: 'var(--n)', hit: 'var(--hit)', mut: 'var(--mut)', ok: 'var(--ok)', ink: 'var(--ink)' })[s] || 'var(--mut)';

const ENT = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
/** Escapes every string in a record once, so views can build markup from it directly. */
export function safe(v) {
  if (typeof v === 'string') return v.replace(/[&<>"']/g, c => ENT[c]);
  if (Array.isArray(v)) return v.map(safe);
  if (v && typeof v === 'object') return Object.fromEntries(Object.entries(v).map(([k, x]) => [safe(k), safe(x)]));
  return v;
}
export const plain = s => String(s ?? '').replace(/&(amp|lt|gt|quot|#39);/g, (_, e) => ({ amp: '&', lt: '<', gt: '>', quot: '"', '#39': "'" })[e]);

export function clock(B) {
  const base = Date.parse(B.date + 'T00:00:00Z'), day = t => new Date(base + Math.floor(t / 1440) * 864e5);
  const hm = t => { const m = ((t % 1440) + 1440) % 1440; return `${pad(Math.floor(m / 60))}:${pad(Math.floor(m % 60 + 1e-9))}`; };
  return { fmt: hm, fmtZ: t => hm(t - B.clock.utc_offset * 60), date: t => { const d = day(t); return `${d.getUTCMonth() + 1}/${d.getUTCDate()}`; } };
}
/** Scrub position (0–1) ↔ minutes. Without time.knots the key events are spread evenly, so long gaps stay short. */
export function timeline(B) {
  let K = B.time.knots;
  if (!K) { const ts = [...new Set([B.time.start, ...B.events.filter(e => e.key).map(e => e.t), B.time.end])].sort((a, b) => a - b); K = ts.map((t, i) => [i / (ts.length - 1), t]); }
  const map = (v, a, b) => { for (let i = 1; i < K.length; i++) if (v <= K[i][a]) return lerp(K[i - 1][b], K[i][b], clamp((v - K[i - 1][a]) / (K[i][a] - K[i - 1][a]), 0, 1)); return K.at(-1)[b]; };
  return { K, sToT: s => map(s, 0, 1), tToS: t => map(t, 1, 0) };
}
/** Last entry of [[t, …]] at or before t. */
export const phase = (list, t) => { let r = list?.[0]; for (const p of list || []) if (p[0] <= t + 1e-6) r = p; return r; };
export const fill = (s, t) => String(s ?? '').replace(/\{s:([\d.]+)\}/g, (_, e) => Math.max(0, Math.ceil((+e - t) * 60)));

export function at(pts, t) {
  if (t < pts[0][0] || t > pts.at(-1)[0]) return null;
  for (let i = 1; i < pts.length; i++) if (t <= pts[i][0]) { const a = pts[i - 1], b = pts[i], p = (t - a[0]) / ((b[0] - a[0]) || 1); return [lerp(a[1], b[1], p), lerp(a[2], b[2], p), lerp(a[3], b[3], p)]; }
  return null;
}
export function trail(pts, t, from) {
  const o = []; for (const p of pts) { if (p[0] > t) break; if (from == null || p[0] >= from) o.push([p[1], p[2], p[3]]); }
  const c = at(pts, t); if (c) o.push(c); return o;
}
export function orbitAt(o, t, k = 0) {
  if (t < o.t0 || t >= o.t1) return null; const a = (t * (o.deg_per_min || 6) + k) * RAD;
  return [o.center[0] + o.rx * Math.cos(a), o.center[1] + o.ry * Math.sin(a), o.alt || 0, 90 - a / RAD];
}
export function fixedPos(u, t) {
  let p = u.pos; for (const m of u.moves || []) if (t >= m.t0) { const q = clamp((t - m.t0) / (m.t1 - m.t0), 0, 1); p = [lerp(p[0], m.to[0], q), lerp(p[1], m.to[1], q)]; }
  return p;
}
/** Bow direction in degrees: `headings` [[t,deg],…] turns a ship during the replay, `heading` is fixed. */
export function headingOf(u, t) {
  const H = u.headings; if (!H?.length) return u.heading ?? 90;
  if (t <= H[0][0]) return H[0][1]; for (let i = 1; i < H.length; i++) if (t <= H[i][0]) { const [a, x] = H[i - 1], [b, y] = H[i], d = ((y - x + 540) % 360) - 180; return x + d * (t - a) / ((b - a) || 1); }
  return H.at(-1)[1];
}
/** [lon, lat, altitude] of any unit, or null when it is not on the field. */
export function unitPos(u, t) { return u.track ? at(u.track, t) : u.orbit ? orbitAt(u.orbit, t) : [...fixedPos(u, t), 0]; }
export function proj([lo0, lo1, la0, la1], W) {
  const c = Math.cos((la0 + la1) / 2 * RAD), sx = W / ((lo1 - lo0) * c), H = (la0 - la1) * sx;
  return { W, H, c, sx, k: sx / KY, bounds: [lo0, lo1, la0, la1], p: (lo, la) => [(lo - lo0) * c * sx, (la0 - la) * sx] };
}
export function heading(pts, t, P) {
  const a = at(pts, Math.max(pts[0][0], t - .3)), b = at(pts, Math.min(pts.at(-1)[0], t + .3)); if (!a || !b) return 0;
  const A = P.p(a[0], a[1]), C = P.p(b[0], b[1]); return Math.atan2(C[1] - A[1], C[0] - A[0]) / RAD;
}
export const pts = (P, arr) => arr.map(q => P.p(q[0], q[1]).map(v => v.toFixed(1)).join(',')).join(' ');
const wide = s => [...plain(s)].reduce((n, c) => n + (c.charCodeAt(0) > 0x2e7f ? 12.5 : 6.8), 0);
/** A speech bubble that dodges the ones already placed. */
export function bubble(x, y, txt, side, placed, W) {
  const w = wide(txt) + 20, h = 24; let bx = x + 12, by = y - h - 16;
  if (bx + w > W - 4) bx = x - 12 - w; if (bx < 4) bx = 4;
  for (let i = 0; i < 10 && placed.some(r => bx < r[0] + r[2] + 4 && bx + w + 4 > r[0] && by < r[1] + r[3] + 3 && by + h + 3 > r[1]); i++) by -= h + 5;
  if (by < 2) by = y + 16; placed.push([bx, by, w, h]); const tx = clamp(x, bx + 10, bx + w - 10), c = col(side);
  return `<g pointer-events="none"><path d="M${x.toFixed(1)} ${(y - 5).toFixed(1)}L${tx.toFixed(1)} ${(by + h / 2).toFixed(1)}" stroke="${c}" stroke-width="1.6"/><rect x="${bx.toFixed(1)}" y="${by.toFixed(1)}" width="${w.toFixed(1)}" height="${h}" rx="12" fill="var(--card)" stroke="${c}" stroke-width="1.6"/><text x="${(bx + 10).toFixed(1)}" y="${(by + 16.5).toFixed(1)}" font-size="12.5" font-weight="700" fill="${c}">${txt}</text></g>`;
}
export function fire() {
  const ph = performance.now() / 300; let s = '';
  for (let i = 0; i < 4; i++) { const k = (ph + i * .7) % 3; s += `<circle cx="${Math.sin(i * 2 + ph) * 3}" cy="${-k * 8}" r="${4 + k * 3}" fill="${i % 2 ? '#e8742a' : '#8a7a6a'}" opacity="${.7 - k * .2}"/>`; }
  return s;
}
