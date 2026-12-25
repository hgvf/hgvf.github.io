// plots.js — the four SVG views: map (全域圖), tac (戰術俯視), prof (側視剖面), hit (命中特寫).
import { col, at, trail, proj, heading, pts, bubble, fire, lerp, clamp, phase, fixedPos, orbitAt, unitPos, headingOf, KY, NM, RAD } from './core.js';
import { PATH, DRAW, GENERIC, shipPath, shipDeco, shipLen } from './drawings.js';
import { artFile } from '../art.js';

const T = (x, y, s, o = {}) => `<text x="${x.toFixed(1)}" y="${y.toFixed(1)}" font-size="${o.size || 12}" font-weight="${o.w ?? 700}" fill="${o.c || 'var(--mut)'}"${o.a ? ` text-anchor="${o.a}"` : ''}>${s}</text>`;
const live = (o, t) => !o.t || t >= o.t[0] && (o.t[1] == null || t < o.t[1]);
const step = span => [.05, .1, .25, .5, 1, 2, 5, 10, 20].find(s => span / s <= 9) || 30;
const deg = (v, a, b) => `${+Math.abs(v).toFixed(2)}°${v < 0 ? b : a}`;

/** Map annotations; the kinds are documented in docs/ADDING_BATTLE.md. */
function overlay(B, P, o, t) {
  const c = col(o.side), base = o.unit ? unitPos(B.units[o.unit], t) : o.at, [x0, y0] = base ? P.p(base[0], base[1]) : [0, 0], x = x0 + (o.dx || 0), y = y0 + (o.dy || 0);
  switch (o.k) {
    case 'label': return T(x, y, o.text, { size: o.size, c, a: o.anchor, w: o.light ? 400 : 800 });
    case 'circle': { const r = o.km * P.k, [tx, ty] = o.text_at || [0, 1]; return `<circle cx="${x0}" cy="${y0}" r="${r}" fill="${o.fill ? c : 'none'}" fill-opacity="${o.fill || 0}" stroke="${c}" stroke-dasharray="${o.dash || ''}" stroke-width="${o.w || 1}" opacity="${o.opacity || .7}"/>${o.text ? T(x0 + r * tx, y0 + r * ty + (o.dy || 0), o.text, { size: o.size, c }) : ''}`; }
    case 'rings': return o.nm.map(n => { const r = n * NM * P.k; return `<circle cx="${x0}" cy="${y0}" r="${r}" fill="none" stroke="var(--line)" stroke-width="1.2"/>${y0 + r + 16 < P.H ? T(x0, y0 + r + 14, `${n} nm`, { size: 11, a: 'middle', w: 400 }) : y0 - r > 14 ? T(x0, y0 - r - 5, `${n} nm`, { size: 11, a: 'middle', w: 400 }) : ''}`; }).join('');
    case 'zone': { const a = P.p(o.lon[0], o.lat), b = P.p(o.lon[1], o.lat); return `<rect x="${a[0]}" y="${a[1] - 18}" width="${b[0] - a[0]}" height="36" rx="8" fill="${c}" opacity=".13"/>${T((a[0] + b[0]) / 2, a[1] + 34, o.text, { c, a: 'middle' })}`; }
    case 'area': return `<polygon points="${pts(P, o.pts)}" fill="${c}" fill-opacity="${o.fill || .1}" stroke="${c}" stroke-dasharray="${o.dash || '5 4'}"/>`;
    case 'line': return `<polyline points="${pts(P, o.pts)}" fill="none" stroke="${c}" stroke-width="${o.w || 1.6}" stroke-dasharray="${o.dash || ''}" opacity="${o.opacity || .8}"/>`;
    case 'ellipse': return `<ellipse cx="${x0}" cy="${y0}" rx="${o.rx * P.c * P.sx}" ry="${o.ry * P.sx}" fill="none" stroke="${c}" stroke-dasharray="2 4"/>${T(x0, y0 + 4, o.text || '', { c, a: 'middle', w: 400 })}`;
    case 'band': { const a = P.p(...o.from), b = P.p(...o.to); return `<line x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}" stroke="${c}" stroke-width="10" opacity=".08" stroke-linecap="round"/>${T(a[0] + (o.dx || 0), a[1] + (o.dy || 0), o.text || '', { c })}`; }
    case 'north': return `<g transform="translate(${x} ${y})"><path d="M0 -16L6 4L0 0L-6 4Z" fill="var(--mut)"/>${T(0, 18, 'N', { size: 11, a: 'middle', w: 400 })}</g>`;
    case 'spot': return `<circle cx="${x0}" cy="${y0}" r="${o.r || 9}" fill="none" stroke="${c}" stroke-width="${o.dash ? 1 : 2}" stroke-dasharray="${o.dash || ''}"/>${T(x, y, o.text || '', { c, a: o.anchor })}`;
    case 'icon': return `<use href="#i-${o.icon}" x="${x - o.size / 2}" y="${y - o.size / 2}" width="${o.size}" height="${o.size}" style="color:${c}"/>${o.text ? T(x + o.size / 2 + 4, y + 4, o.text, { c }) : ''}`;
    case 'tether': { const a = P.p(...unitPos(B.units[o.a], t)), b = P.p(...unitPos(B.units[o.b], t)); return `<line x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}" stroke="${c}" stroke-dasharray="3 3"/>`; }
    default: return '';
  }
}

export function geoView(B, key, svg, S) {
  const V = B.views[key], P = proj(V.bounds, 1000), tac = key === 'tac', units = Object.entries(B.units).filter(([id]) => !V.hide?.includes(id));
  const [lo0, lo1, la0, la1] = V.bounds, dyn = (V.overlays || []).filter(o => o.t), fixed = (V.overlays || []).filter(o => !o.t);
  svg.setAttribute('viewBox', `0 0 1000 ${P.H.toFixed(0)}`);
  svg.parentElement.style.background = `var(--${V.ground || 'sea'})`;
  let s = `<rect width="1000" height="${P.H}" fill="var(--${V.ground || 'sea'})"/>`;
  s += (B.land || []).map(l => `<polygon points="${pts(P, l)}" fill="var(--land)" stroke="var(--landl)" stroke-width="1.2"/>`).join('');
  s += (B.water || []).map(l => `<polygon points="${pts(P, l)}" fill="var(--sea)" stroke="var(--landl)" stroke-width="1"/>`).join('');
  if (!tac) {
    const a = step(lo1 - lo0), b = step(la0 - la1);
    for (let lo = Math.ceil(lo0 / a) * a; lo < lo1; lo += a) { const [x] = P.p(lo, la0); s += `<line x1="${x}" x2="${x}" y1="0" y2="${P.H}" stroke="var(--line)" stroke-width=".7"/>${T(x + 3, P.H - 6, deg(lo, 'E', 'W'), { size: 11, w: 400 })}`; }
    for (let la = Math.floor(la0 / b) * b; la > la1; la -= b) { const [, y] = P.p(lo0, la); s += `<line x1="0" x2="1000" y1="${y}" y2="${y}" stroke="var(--line)" stroke-width=".7"/>${T(4, y < 14 ? y + 12 : y - 3, deg(la, 'N', 'S'), { size: 11, w: 400 })}`; }
  }
  s += fixed.map(o => overlay(B, P, o, 0)).join('');
  if (!tac || V.places) s += (B.places || []).map(q => { const [x, y] = P.p(q.at[0], q.at[1]); return `<rect x="${x - 5}" y="${y - 5}" width="10" height="10" fill="${col(q.side)}" transform="rotate(45 ${x} ${y})"/>${T(x + 9, y + 4, q.text, { size: 13, w: 600, c: 'var(--ink)' })}`; }).join('');
  svg.innerHTML = s + '<g></g>'; const layer = svg.lastElementChild;
  const inside = (x, y, m = 14) => x > -m && x < 1000 + m && y > -m && y < P.H + m;
  const text = (u, alt) => { const l = tac ? u.label_tac : u.label_map; if (!l) return ''; const v = typeof l === 'string' ? l : alt > l.over ? l.high : l.low; return v.replace('{alt}', Math.round(alt)); };
  const g = (id, x, y, rot, r, inner) => `<g data-u="${id}" class="uu" transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${rot.toFixed(1)})"><circle r="${r}" fill="transparent"/>${inner}</g>`;

  function fixedUnit(id, u, t) {
    const p = fixedPos(u, t), [x, y] = P.p(p[0], p[1]); if (!inside(x, y)) return '';
    const hit = u.hit != null && t >= u.hit, gone = u.sunk != null && t >= u.sunk, c = hit ? 'var(--hit)' : col(u.side), rot = headingOf(u, t) - 90;
    if (u.kind === 'ship') {
      const L = tac ? shipLen(u) : { CV: 8, FF: 5, PC: 4 }[u.size] || 6;
      let r = g(id, x, y, rot, tac ? L : 8, `<path d="${shipPath(u.size, L)}" fill="${c}"${tac ? ' stroke="var(--card)" stroke-width="1.2"' : ''}/>${tac ? shipDeco(u.size, L) : ''}`);
      if (gone) r = `<g opacity=".35">${r}</g>`;
      if (tac) r += T(x + L + 6, y + 4 + (u.label_dy || 0), u.label || u.short || u.zh, { size: u.star ? 14 : 12, w: u.star ? 800 : 600, c });
      return r + (tac && hit && !gone ? `<g transform="translate(${x} ${y - 8})">${fire()}</g>` : '');
    }
    const k = tac ? 1.3 : .8, turns = u.kind === 'sub' || u.heading != null || u.headings;
    return (gone ? '<g opacity=".4">' : '') + g(id, x, y, turns ? rot : 0, 14, `<path d="${PATH[u.kind] || PATH.base}" transform="scale(${k})" fill="${c}" stroke="var(--card)" stroke-width="1"/>`) + (gone ? '</g>' : '') + (tac && hit && !gone ? `<g transform="translate(${x} ${y - 6})">${fire()}</g>` : '') + (tac || u.label_map ? T(x + 14, y + 4, tac ? u.label || u.short || u.zh : u.label_map, { w: 600, c }) : '');
  }
  function mover(id, u, t) {
    const msl = u.kind === 'msl', c = msl ? 'var(--hit)' : col(u.side), tr = u.trail || {}; let s = '';
    if (u.orbit) { const n = u.orbit.count > 1 && !tac ? 1 : 1; for (let i = 0; i < n; i++) { const q = orbitAt(u.orbit, t); if (!q) return ''; const [x, y] = P.p(q[0], q[1]); s += g(id, x, y, q[3], 14, `<path d="${PATH[u.kind]}" fill="${c}" stroke="var(--card)"/>`); } return s; }
    if (!V.no_trail?.includes(id)) { const tl = trail(u.track, t, msl ? null : V.trail_from); if (tl.length > 1) s += `<polyline points="${pts(P, tl)}" fill="none" stroke="${c}" stroke-width="${tr.w || (tac && msl ? 2.6 : 2.4)}" stroke-dasharray="${tr.dash || ''}" opacity=".85"/>`; }
    const q = at(u.track, t); if (!q) return s; const [x, y] = P.p(q[0], q[1]); if (!inside(x, y)) return s;
    const k = tac ? (msl ? 1.4 : 1.3) : 1, l = text(u, q[2]);
    s += g(id, x, y, heading(u.track, t, P), 16, `<path d="${PATH[u.kind] || PATH.jet}" transform="scale(${k})" fill="${c}" stroke="var(--card)" stroke-width="${msl ? 0 : 1}"/>`);
    if (l) s += T(tac ? x : x + 10, y + (u.label_dy && tac ? u.label_dy : tac ? (msl ? -10 : -14) : -8), l, { c, a: tac ? 'middle' : '' });
    return s;
  }
  return t => {
    const by = f => units.filter(([, u]) => f(u)).map(([id, u]) => u.pos ? fixedUnit(id, u, t) : mover(id, u, t)).join('');
    let s = by(u => !u.pos && u.kind !== 'msl') + by(u => u.pos) + by(u => !u.pos && u.kind === 'msl') + dyn.filter(o => live(o, t)).map(o => overlay(B, P, o, t)).join('');
    const placed = [];
    for (const a of S.active(t, V.bubbles)) { const u = B.units[a[1]], p = unitPos(u, t) || unitPos(u, a[0]); if (!p || V.hide?.includes(a[1])) continue; const [x, y] = P.p(p[0], p[1]); if (inside(x, y, 20)) s += bubble(x, y, a[2], u.kind === 'msl' ? 'hit' : u.side, placed, 1000); }
    layer.innerHTML = s;
  };
}

export function profView(B, svg, S) {
  const V = B.views.prof, R = V.range_nm, M = V.alt_max;
  const u = B.units[V.ref], refAt = t => u.pos ? fixedPos(u, t) : at(u.track, Math.min(Math.max(t, u.track[0][0]), u.track.at(-1)[0]));   // the reference can be a moving aircraft
  let ref = refAt(B.time.start); const KX = 111.32 * Math.cos(ref[1] * RAD);   // distances are from where the reference unit is at that moment
  const X = d => 940 - d / R * 880, D = V.depth_max || 0, Y0 = D ? 230 : 470, Y = a => a < 0 && D ? Y0 + Math.min(1, -a / D) * 235 : Y0 - Math.sqrt(Math.max(0, a) / M) * (Y0 - 50), U1 = V.unit === 'km' ? 1 : NM, un = V.unit === 'km' ? 'km' : 'nm', dist = c => Math.hypot((c[0] - ref[0]) * KX, (c[1] - ref[1]) * KY) / U1;
  const hf = Math.sqrt((V.antenna_m || 25) / .3048), shipLike = ['ship', 'sub'].includes(u.kind);
  svg.setAttribute('viewBox', '0 0 1000 520');
  const poly = []; for (let d = 0; d <= R; d += R / 120) { const f = d / 1.23 - hf; poly.push([X(d), Y(Math.min(M, f <= 0 ? 0 : f * f * .3048))]); }
  const pl = poly.map(p => p.map(v => v.toFixed(1)).join(',')).join(' ');
  let s = '<rect width="1000" height="520" fill="var(--card)"/>';
  if (!V.no_horizon) s += `<polygon points="${pl} ${X(R)},${Y0} ${X(0)},${Y0}" fill="${col(u.side)}" opacity=".09"/><polyline points="${pl}" fill="none" stroke="${col(u.side)}" stroke-width="1.6" stroke-dasharray="6 4"/>${T(X(R * .87), Y(M * .027), V.horizon_text || '雷達水平線以下', { size: 13, c: col(u.side) })}${T(X(R * .87), Y(M * .027) + 16, V.horizon_note || '', { size: 11, w: 400 })}`;
  if (D) s += `<rect x="60" y="${Y0}" width="880" height="${470 - Y0}" fill="var(--sea)" opacity=".7"/>`;
  for (const o of V.overlays || []) {
    const c = col(o.side);
    if (o.k === 'terrain') s += `<polygon points="${o.pts.map(q => `${X(q[0]).toFixed(1)},${Y(q[1]).toFixed(1)}`).join(' ')} ${X(o.pts.at(-1)[0])},${Y0} ${X(o.pts[0][0])},${Y0}" fill="var(--land)" stroke="var(--landl)" stroke-width="1.6"/>${o.text ? T(X(o.at?.[0] ?? o.pts[0][0]), Y(o.at?.[1] ?? 0) - 8, o.text, { a: 'middle', size: 12 }) : ''}`;
    if (o.k === 'fog') s += `<rect x="60" y="${Y(o.alt[1])}" width="880" height="${Y(o.alt[0]) - Y(o.alt[1])}" fill="#9a8f80" opacity=".25"/><line x1="60" x2="940" y1="${Y(o.alt[0])}" y2="${Y(o.alt[0])}" stroke="var(--mut)" stroke-dasharray="4 4"/>${T(66, Y(o.alt[0]) - 6, o.text, { w: 400 })}`;
    if (o.k === 'range') s += `<rect x="${X(o.d[1])}" y="${Y(o.alt) - 4}" width="${X(o.d[0]) - X(o.d[1])}" height="10" rx="5" fill="${c}" opacity=".25"/>${T((X(o.d[0]) + X(o.d[1])) / 2, Y(o.alt) + 22 > 468 ? Y(o.alt) - 12 : Y(o.alt) + 22, o.text, { c, a: 'middle' })}`;
    if (o.k === 'top') s += `<line x1="${X(o.d[1])}" x2="${X(o.d[0])}" y1="44" y2="44" stroke="${c}" stroke-width="6" opacity=".35" stroke-linecap="round"/>${T((X(o.d[0]) + X(o.d[1])) / 2, 36, o.text, { c, a: 'middle', w: 400 })}`;
    if (o.k === 'vline') s += `<line x1="${X(o.d)}" x2="${X(o.d)}" y1="60" y2="470" stroke="${c}" stroke-dasharray="2 4"/>${T(X(o.d), 56, o.text, { c, a: 'middle' })}`;
    if (o.k === 'alt') s += `<line x1="${X(o.d) - 8}" x2="${X(o.d) + 8}" y1="${Y(o.alt)}" y2="${Y(o.alt)}" stroke="${c}" stroke-width="2"/>${T(X(o.d) + 12, Y(o.alt) + 4, o.text, { size: 11, c, w: 400 })}`;
  }
  for (const a of V.alt_ticks || [0, .1, .25, .5, 1].map(f => Math.round(M * f))) s += `<line x1="56" x2="60" y1="${Y(a)}" y2="${Y(a)}" stroke="var(--mut)"/>${T(52, Y(a) + 4, a, { size: 11, a: 'end', w: 400 })}`;
  s += T(14, 30, D ? '高度／深度 m' : '高度 m', { w: 400 });
  for (let i = 0; i <= 6; i++) { const d = R * i / 6; s += `<line x1="${X(d)}" x2="${X(d)}" y1="470" y2="476" stroke="var(--mut)"/>${T(X(d), 492, +d.toFixed(1), { size: 11, a: 'middle', w: 400 })}`; }
  s += T(X(R / 2), 512, V.axis || `距離 ${un}`, { a: 'middle', w: 400 });
  s += shipLike ? `<path d="M60 ${Y0} ${Array.from({ length: 45 }, (_, i) => `Q${60 + i * 20 + 10} ${i % 2 ? Y0 - 4 : Y0 + 4} ${80 + i * 20} ${Y0}`).join(' ')}" fill="none" stroke="var(--b)" opacity=".5"/>` : '<line x1="60" x2="960" y1="470" y2="470" stroke="var(--landl)" stroke-width="2"/>';
  const c0 = col(u.side);
  if (u.pos) s += `<g data-u="${V.ref}" class="uu" transform="translate(${X(0)} ${Y0})"><rect x="-34" y="-46" width="66" height="50" fill="transparent"/>${u.kind === 'ship' ? `<path d="M-30 0L22 0L28 -6L-26 -6Z" fill="${c0}"/><rect x="-12" y="-16" width="16" height="10" fill="${c0}"/><line x1="-2" y1="-16" x2="-2" y2="-30" stroke="${c0}" stroke-width="2"/><rect x="-10" y="-34" width="16" height="5" fill="${c0}"/>` : `<path d="${PATH[u.kind] || PATH.base}" transform="translate(0 -12) scale(1.6)" fill="${c0}"/>`}<text y="-40" font-size="12" text-anchor="middle" fill="${c0}" font-weight="700">${u.short || u.zh}</text></g>`;
  svg.innerHTML = s + '<g></g>'; const layer = svg.lastElementChild;
  const jet = 'M10 0L-8 -4L-12 -10L-14 -10L-12 0L-14 4L10 2Z';
  return t => {
    let s = ''; ref = refAt(t);
    if (!u.pos) { const c = u.hit != null && t >= u.hit ? 'var(--hit)' : col(u.side); s += `<g data-u="${V.ref}" class="uu" transform="translate(${X(0)} ${Y(ref[2] || 0)})"><circle r="18" fill="transparent"/><path d="${jet}" transform="scale(-1.3 1.3)" fill="${c}"/>${T(0, -18, u.short || u.zh, { c, a: 'middle' })}${c === 'var(--hit)' ? fire() : ''}</g>`; }
    for (const id of V.units) {
      const m = B.units[id];
      if (m?.pos) { const p = fixedPos(m, t), d = dist(p), hit = m.hit != null && t >= m.hit, c = hit ? 'var(--hit)' : col(m.side); if (d <= R && id !== V.ref) s += `<g data-u="${id}" class="uu" transform="translate(${X(d)} ${Y(m.alt || 0) - 9})"><circle r="16" fill="transparent"/><path d="${m.kind === 'ship' ? shipPath(m.size, 12) : PATH[m.kind] || PATH.base}"${m.face_left ? ' transform="scale(-1 1)"' : ''} fill="${c}"/>${m.label_prof ? T(0, m.prof_dy || -14, m.label_prof, { c, a: 'middle' }) : ''}</g>${hit ? `<g transform="translate(${X(d)} ${Y(m.alt || 0) - 14})">${fire()}</g>` : ''}`; continue; }
      if (!m?.track) continue; const msl = m.kind === 'msl', c = msl ? 'var(--hit)' : col(m.side), q = [];
      const from = msl ? m.track[0][0] : Math.max(V.trail_from ?? m.track[0][0], m.track[0][0]), dt = Math.max(.1, (t - from) / 400);
      for (let k = from; k <= t; k += dt) { const p = at(m.track, k); ref = refAt(k); if (p && dist(p) <= R) q.push(`${X(dist(p)).toFixed(1)},${Y(p[2]).toFixed(1)}`); }
      ref = refAt(t);
      const p = at(m.track, t); if (p && dist(p) <= R) q.push(`${X(dist(p)).toFixed(1)},${Y(p[2]).toFixed(1)}`);
      if (q.length > 1) s += `<polyline points="${q.join(' ')}" fill="none" stroke="${c}" stroke-width="2.4"/>`;
      if (!p) continue; const l = (m.label_prof || '').replace('{alt}', Math.round(p[2]));
      if (dist(p) <= R) s += `<g data-u="${id}" class="uu" transform="translate(${X(dist(p))} ${Y(p[2])})"><circle r="16" fill="transparent"/>${msl ? '<rect x="-8" y="-2" width="16" height="4" rx="2" fill="var(--hit)"/>' : m.kind === 'sub' ? `<path d="${PATH.sub}" transform="scale(1.7)" fill="${c}"/>` : `<path d="${jet}" fill="${c}"/>`}${T(0, msl ? -10 : -16, l, { c, a: 'middle' })}</g>`;
      else if (l) s += T(66, Y(p[2]), `← ${m.short || m.zh} ${Math.round(dist(p))} ${un} 外`, { c });
    }
    for (const id of V.far || []) { const p = at(B.units[id].track, t); if (p) s += T(66, Y(p[2]) - 4, `← ${B.units[id].label_map || B.units[id].zh} ${Math.round(p[2])} m · ${Math.round(dist(p))} nm 外`, { w: 400, c: col(B.units[id].side) }); }
    if (u.hit != null && t >= u.hit && !(t >= u.sunk)) s += `<g transform="translate(${X(0)} ${Y0 - 30})">${fire()}</g>`;
    const placed = [];
    for (const a of S.active(t, V.bubbles || V.units)) { const m = B.units[a[1]]; let x = X(0), y = a[1] === V.ref ? Y0 - 30 : Y0 - 60; if (m.pos && a[1] !== V.ref && V.units.includes(a[1])) { const d = dist(fixedPos(m, t)); if (d > R) continue; x = X(d); y = Y(m.alt || 0) - 16; } if (m.track) { const p = at(m.track, t); if (!p || dist(p) > R) continue; x = X(dist(p)); y = Y(p[2]); } s += bubble(x, y, a[2], m.kind === 'msl' ? 'hit' : m.side, placed, 1000); }
    layer.innerHTML = s;
  };
}

/** Round blob on the 4-unit pixel grid, for fire and smoke. */
function pix(x, y, r, fill, op) {
  const q = v => Math.round(v / 4) * 4, R = Math.max(4, q(r)), k = Math.max(4, q(R * .4)), X = q(x), Y = q(y), m = Math.max(4, q(R * .75));
  return `<path d="M${X - k} ${Y - R}h${2 * k}v${R - m}h${m - k}v${m - k}h${R - m}v${2 * k}h${m - R}v${m - k}h${k - m}v${R - m}h${-2 * k}v${m - R}h${k - m}v${k - m}h${m - R}v${-2 * k}h${R - m}v${k - m}h${m - k}z" fill="${fill}" opacity="${op.toFixed(2)}" shape-rendering="crispEdges"/>`;
}

export function hitView(B, svg, S) {
  const V = B.views.hit, u = B.units[V.unit], m = B.units[V.missile], tH = u.hit ?? m?.track?.at(-1)[0], tL = m?.track?.[0][0] ?? tH, tS = u.sunk ?? Infinity, [IX, IY] = V.impact, WL = V.waterline ?? 330;
  const file = artFile(`battles/${B.id}/hit`), sea = ['ship', 'sub'].includes(u.kind), air = ['jet', 'prop', 'heli', 'uav'].includes(u.kind);
  svg.setAttribute('viewBox', '0 0 1000 520');
  let s = `<rect width="1000" height="520" fill="var(--card)"/>${air ? '' : `<rect y="${WL}" width="1000" height="${520 - WL}" fill="var(--${sea ? 'sea' : 'land'})"/>`}<g data-hull data-u="${V.unit}">`;
  s += file ? `<image href="${file}" width="1000" height="520"/>` : `<g transform="${V.mirror ? 'translate(940 110) scale(-2.2 2.2)' : 'translate(60 110) scale(2.2)'}">${DRAW[B.drawings?.[u.drawing]?.base || u.drawing]?.svg() || DRAW[GENERIC[u.kind]].svg()}</g>`;
  s += '<g data-in></g></g>' + (sea ? `<rect y="${WL}" width="1000" height="${520 - WL}" fill="var(--sea)" opacity=".55" pointer-events="none"/><path d="` + Array.from({ length: 63 }, (_, i) => `M${i * 16} ${i % 2 ? WL : WL - 4}h16v4h-16z`).join('') + '" fill="#fff" opacity=".55" pointer-events="none"/>' : '') + (V.labels || []).map(l => T(l[0], l[1], l[2], { a: 'middle', w: 600 })).join('') + T(20, 30, V.title || u.zh, { size: 15, c: 'var(--ink)', w: 800 }) + T(20, 48, V.subtitle || '', { w: 400 });
  if (V.topview) s += `<g transform="translate(770 40)">${T(70, -6, '俯視', { size: 11, a: 'middle', w: 400 })}<path d="M0 20L110 20L140 30L110 40L0 40Z" fill="#8e979a"/>${T(120, 56, '艦艏', { size: 10, w: 400 })}${T(56, 64, V.topview, { size: 10, a: 'middle', c: 'var(--hit)' })}<g data-inset></g></g>`;
  s += (V.modules || []).map(q => `<g data-w="${q[0]}" class="mod"><rect x="${q[1]}" y="${q[2]}" width="${q[3]}" height="${q[4]}" rx="6"/></g>`).join('') + '<g data-top></g>';
  svg.innerHTML = s; const $ = q => svg.querySelector(q), hull = $('[data-hull]'), inn = $('[data-in]'), top = $('[data-top]'), ins = $('[data-inset]');
  return t => {
    let s = '', f = '', i = '';
    if (V.approach && t >= tL && t < tH) {
      const A = V.approach, p = (t - tL) / (tH - tL), x = lerp(A.from[0], IX, Math.pow(p, .8)), y = A.straight ? lerp(A.from[1], IY, Math.pow(p, .8)) : p < .85 ? A.from[1] : lerp(A.from[1], IY, (p - .85) / .15);
      s += `<g data-w="${A.weapon}" class="uu" transform="translate(${x} ${y})${A.straight ? ` rotate(${(Math.atan2(A.from[1] - IY, A.from[0] - IX) / RAD).toFixed(1)})` : ''}"><rect x="-6" y="-16" width="70" height="32" fill="transparent"/><rect y="-4" width="40" height="8" rx="4" fill="#f2efe8" stroke="var(--hit)" stroke-width="1.5"/><path d="M40 0l18 -6v12z" fill="#b9b2a6" opacity=".7"/><path d="M40 0l60 -3v6z" fill="#e8e2d6" opacity=".6"/></g>${T(x + 20, y - 14, A.label, { size: 13, a: 'middle', w: 800, c: 'var(--hit)' })}${T(980, 470, `${Math.max(0, (tH - t) * 60).toFixed(0)} 秒`, { size: 40, a: 'end', w: 800, c: 'var(--hit)' })}${T(980, 492, A.note || '距命中', { a: 'end', w: 400 })}`;
      i += `<line x1="56" y1="${90 - p * 50}" x2="56" y2="40" stroke="var(--hit)" stroke-width="2" stroke-dasharray="3 2"/><circle cx="56" cy="${90 - p * 50}" r="3" fill="var(--hit)"/>`;
    }
    if (t >= tH) {
      const age = t - tH, boom = artFile('effects/explosion');
      if (age < 1.2) { const r = 20 + age * 120; s += boom ? (/\.png$/.test(boom) ? `<svg x="${IX - 150}" y="${IY - 150}" width="300" height="300" viewBox="${Math.min(11, age * 10 | 0)} 0 1 1"><image href="${boom}" width="12" height="1"/></svg>` : `<image href="${boom}" x="${IX - 150}" y="${IY - 150}" width="300" height="300"/>`) : `<circle cx="${IX}" cy="${IY}" r="${r}" fill="#ffd27a" opacity="${clamp(1 - age, 0, 1)}"/><circle cx="${IX}" cy="${IY}" r="${r * .55}" fill="#ff7a2a" opacity="${clamp(1 - age, 0, 1)}"/>`; }
      i += '<use href="#i-boom" x="47" y="31" width="18" height="18" style="color:var(--hit)"/>';
      if (t < tS) {
        const g = clamp(age / 40, 0, 1), ph = performance.now() / 400, [fx, fy, fw, fh] = V.fire || [IX - 85, IY - 32, 150, 90];
        if (V.fire !== false) f += `<rect x="${fx}" y="${fy}" width="${fw * g + 20}" height="${fh}" fill="#e8742a" opacity="${.18 + .25 * g}"/>`;
        for (let n = 0; V.fire !== false && n < 9; n++) { const k = (ph + n * .37) % 3; f += pix(fx + 10 + n * 16 + Math.sin(ph + n) * 5, fy + 32 - k * 30 * g, 6 + k * 5 * g, ['#ffd27a', '#f08a3a', '#d5502a'][n % 3], (.95 - k * .22) * Math.min(1, g * 3 + .3)); }
        for (let n = 0; V.fire !== false && n < 10; n++) { const k = (ph * .6 + n * .3) % 3; s += pix(fx - 30 + n * 20 + k * 25, fy - 28 - k * 70, 14 + k * 14, n % 2 ? '#4a423e' : '#6b625a', (.6 - k * .17) * Math.min(1, g * 2 + .2)); }
        if (V.callout) { const [cx, cy] = V.callout.at; s += `<line x1="${IX}" y1="${IY}" x2="${cx}" y2="${cy}" stroke="var(--hit)"/><g transform="translate(${cx} ${cy})"><rect width="150" height="${17 + V.callout.lines.length * 19}" rx="10" fill="var(--hit)"/>${V.callout.lines.map((l, n) => T(10, 21 + n * 19, l, { size: n ? 12 : 13, c: 'var(--onhit)', w: n ? 400 : 800 })).join('')}</g>`; }
        let cx = 40; for (const [a, l] of V.chips || []) if (age >= a) { const w = l.length * 14 + 20; s += `<g transform="translate(${cx} 392)"><rect width="${w}" height="28" rx="14" fill="var(--hit)" opacity=".9"/>${T(10, 19, l, { size: 13, c: 'var(--onhit)' })}</g>`; cx += w + 10; }
        for (const n of V.notes || []) if (live(n, t)) {
          const c = col(n.side), [x, y] = n.at;
          if (n.k === 'ship') s += `<g transform="translate(${x} ${y}) scale(.2)"><path d="M90 262L925 240L948 238L905 330L120 330L95 316Z" fill="${c}"/><rect x="330" y="180" width="300" height="70" fill="${c}"/></g>${T(x + 198, y + 60, n.text, { size: 13, c })}`;
          else if (n.k === 'rafts') s += `<g transform="translate(${x} ${y})">${[0, 1, 2, 3, 4].map(q => `<ellipse cx="${q * 46}" cy="0" rx="16" ry="7" fill="#e8742a"/>`).join('')}</g>${T(x, y + 35, n.text, { size: 14, c, w: 800 })}`;
          else if (n.k === 'tow') s += `<line x1="${x}" y1="${y}" x2="0" y2="${y + 20}" stroke="var(--ink)" stroke-width="2" stroke-dasharray="6 4"/>${T(10, y + 45, n.text, { size: 13, c })}`;
          else s += T(x, y, n.text, { size: n.size || 13, c });
        }
      }
    }
    const L = V.list; let tr = '';
    if (L && t >= L.t0) { const p = clamp((t - L.t0) / (L.t1 - L.t0), 0, 1); tr = t >= tS && L.end ? `translate(0 ${L.end[0]}) rotate(${L.end[1]} ${L.pivot.join(' ')})` : `translate(0 ${p * L.drop}) rotate(${p * L.deg} ${L.pivot.join(' ')})`; }
    hull.setAttribute('transform', tr); hull.setAttribute('opacity', t >= tS ? .35 : 1);
    if (t >= tS && V.sunk) s += T(500, 250, V.sunk.title, { size: 34, a: 'middle', w: 800, c: 'var(--hit)' }) + T(500, 276, V.sunk.note || '', { size: 13, a: 'middle', w: 400 });
    if (t < tL && V.before) s += T(980, 470, phase(V.before, t)[1], { size: 14, a: 'end' });
    const placed = []; for (const a of S.active(t, Object.keys(V.bubbles || {}))) { const [x, y] = V.bubbles[a[1]]; s += bubble(x, y, a[2], B.units[a[1]].side, placed, 1000); }
    top.innerHTML = s; inn.innerHTML = f; if (ins) ins.innerHTML = i;
  };
}
