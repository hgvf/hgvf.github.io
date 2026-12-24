// worldmap.js — turns war-atlas/assets/countries-50m.json (TopoJSON) into SVG paths. Natural Earth projection.
const W = 1000, K = 1000 / (2 * 2.73539), RAD = Math.PI / 180;
export function project(lon, lat) {
  const l = lon * RAD, p = lat * RAD, a = p * p, b = a * a;
  return [W / 2 + K * l * (0.8707 - 0.131979 * a + b * (-0.013791 + b * (0.003971 * a - 0.001529 * b))), 252 - K * p * (1.007226 + a * (0.015085 + b * (-0.044475 + 0.028874 * a - 0.005916 * b)))];
}
/** Rings that cross the antimeridian become one copy per map edge, otherwise they draw a line across the world. */
function split(poly) {
  if (!poly[0].some((p, i, r) => i && Math.abs(p[0] - r[i - 1][0]) > 180)) return [poly];
  return [poly.map(r => r.map(([x, y]) => [Math.min(180, x < 0 ? x + 360 : x), y])), poly.map(r => r.map(([x, y]) => [Math.max(-180, x > 0 ? x - 360 : x), y]))];
}
export const VIEW = { x: 0, y: 8, w: 1000, h: 450 };
/** @returns [{ num, name, d, center:[lon,lat], box:[x0,y0,x1,y1] }] */
export function shapes(topo) {
  const { scale: [sx, sy], translate: [tx, ty] } = topo.transform;
  const arcs = topo.arcs.map(a => { let x = 0, y = 0; return a.map(p => { x += p[0]; y += p[1]; return [x * sx + tx, y * sy + ty]; }); });
  const ring = ids => { const o = []; for (const i of ids) { const a = i < 0 ? [...arcs[~i]].reverse() : arcs[i]; o.push(...(o.length ? a.slice(1) : a)); } return o; };
  return topo.objects.countries.geometries.filter(g => g.id !== '010' && g.arcs).map(g => {
    const polys = (g.type === 'Polygon' ? [g.arcs] : g.arcs).map(p => p.map(ring)).flatMap(split); let d = '', best = 0, center, box;
    for (const poly of polys) {
      let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
      for (const [k, r] of poly.entries()) {
        let last = null, s = '', cut = false, edge = false;
        for (const [lo, la] of r) { const [x, y] = project(lo, la); if (!k) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); } if (last && Math.hypot(x - last[0], y - last[1]) < .35) continue; const e = Math.abs(lo) === 180; if (e && edge) cut = true; s += (last && !(e && edge) ? 'L' : 'M') + x.toFixed(1) + ' ' + y.toFixed(1); last = [x, y]; edge = e; }
        d += s + (cut ? '' : 'Z');
      }
      const area = (x1 - x0) * (y1 - y0); if (area > best) { best = area; box = [x0, y0, x1, y1]; const lon = poly[0].map(p => p[0]), lat = poly[0].map(p => p[1]); center = [(Math.min(...lon) + Math.max(...lon)) / 2, (Math.min(...lat) + Math.max(...lat)) / 2]; }
    }
    return { num: g.id, name: g.properties.name, d, center, box };
  });
}
