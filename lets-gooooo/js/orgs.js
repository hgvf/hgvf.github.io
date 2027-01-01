// orgs.js — who operates what: country → service → equipment. No DOM; shared by the site and the CLI.

/** Which services of country `c` use this record: 「branches」, or the usual one for its category. */
export const servicesOf = (r, spec, c) => r.branches?.[c]?.length ? r.branches[c] : [spec.branches.default[r.category] || 'other'];
/** The service's own name in that country, e.g. JP navy → 海上自衛隊. */
export const serviceName = (spec, c, k) => spec.branches.names[c]?.[k] || spec.branches.zh[k] || k;

/** { JP: { ids: […], svc: { navy: […], air: […] } } }, services in the usual order. */
export function orgIndex(map, spec) {
  const out = {};
  for (const r of Object.values(map)) for (const c of r.countries || []) {
    const o = out[c] ??= { ids: [], svc: {} }; o.ids.push(r.id);
    for (const k of servicesOf(r, spec, c)) (o.svc[k] ??= []).push(r.id);
  }
  for (const o of Object.values(out)) o.svc = Object.fromEntries(spec.branches.order.filter(k => o.svc[k]).map(k => [k, o.svc[k]]));
  return out;
}

export const WIDE = [
  ['艦艇', ['carrier', 'ship', 'sub']], ['飛機與無人機', ['aircraft', 'heli', 'drone']], ['車輛、火砲與防空系統', ['vehicle', 'artillery', 'airdefense']],
  ['飛彈、炸彈與魚雷', ['ssm', 'lam', 'ballistic', 'sam', 'aam', 'atgm', 'bomb', 'asw', 'mine']], ['步兵武器', ['infantry']],
  ['艦砲、雷達與其他系統', ['gun', 'ciws', 'radar', 'sonar', 'optic', 'ew', 'protect', 'cms', 'launcher', 'tube', 'engine']]];
/** A handful of headings: [[label, ids]…]. Inside one: by category, by use, then by year (each card names its own type). */
export function groupItems(ids, map, spec) {
  const cat = WIDE.flatMap(([, l]) => l), rank = r => [cat.indexOf(r.category), Object.keys(spec.categories[r.category].roles || {}).indexOf(r.role), r.year ?? 9999];
  const by = (a, b) => { const x = rank(map[a]), y = rank(map[b]); return x[0] - y[0] || x[1] - y[1] || x[2] - y[2]; };
  return [...WIDE, ['其他', Object.keys(spec.categories).filter(c => !cat.includes(c))]].map(([label, l]) => [label, ids.filter(id => l.includes(map[id].category)).sort(by)]).filter(([, l]) => l.length);
}
/** The service a company most likely works for: the one that uses the weapon the visitor came from. */
export function homeService(ix, map, spec, c, from) {
  const o = ix[c]; if (!o) return null;
  const r = from && map[from], want = r ? servicesOf(r, spec, r.countries.includes(c) ? c : r.countries[0]) : [];
  return want.find(k => o.svc[k]) || Object.keys(o.svc).sort((a, b) => o.svc[b].length - o.svc[a].length)[0];
}
