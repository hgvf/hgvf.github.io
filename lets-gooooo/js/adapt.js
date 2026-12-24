import { tiers } from './classify.js';
// adapt.js — turns data/weapons/*.json records into the compact tables weapons/app.js draws from.
export function adapt(map, spec, terms) {
  const D = { SRC: { Q: ['?', '尚未對照來源', ''] }, E: {}, CC: {}, CAT: {}, DER: {}, SUP: {}, GRP: {}, DIR: {}, ALIAS: {}, USE: {}, SIM: {}, PROF: {}, GUIDE: {}, GTERM: terms };
  const names = new Intl.DisplayNames(['zh-Hant-TW'], { type: 'region' });
  for (const [c, v] of Object.entries(spec.categories)) { D.CAT[c] = v.zh; D.GRP[c] = v.group; }
  for (const f of Object.values(spec.fields)) if (f.dir) D.DIR[f.label] = f.dir;
  const T = { system: 'sys', munition: 'mun', platform: 'plat' };
  for (const r of Object.values(map)) {
    const sk = k => k === 'unverified' || !r.sources?.[k] ? 'Q' : `${r.id}:${k}`;
    for (const [k, s] of Object.entries(r.sources || {})) D.SRC[`${r.id}:${k}`] = [s.type || '來源', s.title, /^https?:\/\//.test(s.url) ? s.url.replace(/["'<>]/g, encodeURIComponent) : ''];
    // the demo's profile / sim / supplier tables carry source keys in fixed places
    const rekey = v => Array.isArray(v) ? v.map((x, i) => i === v.length - 1 && typeof x === 'string' && (x === 'unverified' || r.sources?.[x]) ? sk(x) : rekey(x))
      : v && typeof v === 'object' ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, k === 'src' ? sk(x) : rekey(x)])) : v;
    const e = D.E[r.id] = { t: T[r.kind], cat: r.category, ic: r.icon || spec.categories[r.category].icon, zh: r.name.zh, en: r.name.en, yr: r.year, mk: r.maker || '', cc: r.countries || [], note: r.badge || '', st: [], facts: [], tiers: tiers(r, spec), rec: r };
    [...e.cc, ...(r.ships || []).flatMap(s => [s.country, s.to].filter(Boolean))].forEach(c => { D.CC[c] ??= names.of(c); });
    if (r.class) e.cls = r.class; if (r.hotspot) e.hs = r.hotspot; if (r.count) { e.n = r.count; e.ns = sk(r.count_src); }
    for (const [k, c] of Object.entries(r.specs || {})) {
      const f = spec.fields[k]; if (!f || c.value == null) continue;
      if (f.type === 'number') { e.st.push([f.label, c.value, f.unit || '', sk(c.src)]); if (c.text || c.note) e.facts.push([f.label, [c.text && `${c.text} ${f.unit || ''}`, c.note].filter(Boolean).join(' · '), sk(c.src)]); }
      else e.facts.push([f.label, [c.value, c.note].filter(Boolean).join(' · '), sk(c.src)]);
    }
    e.facts.push(...(r.facts || []).map(f => [f[0], f[1], sk(f[2])]));
    e.kpi = r.kpi?.length ? r.kpi.map(k => [k[0], k[1], k[2], sk(k[3])])
      : e.st.slice(0, 3).map(s => { const c = Object.entries(r.specs).find(([k]) => spec.fields[k]?.label === s[0])?.[1]; return [s[0], c?.text || s[1].toLocaleString('en-US'), s[2], s[3]]; });
    e.vars = (r.variants || []).map(v => [v.name, v.year, v.note || '', sk(v.src)]);
    const L = a => a.filter(o => map[o.id]).map(o => [o.id, o.note || '', sk(o.src)]);
    if (r.mounted_on) e.on = L(r.mounted_on); if (r.fired_by) e.by = L(r.fired_by); if (r.loadout) e.loads = L(r.loadout);
    if (r.usage?.length || r.combat?.length || r.combat_note) D.USE[r.id] = { use: (r.usage || []).map(u => [u.text, sk(u.src)]), war: (r.combat || []).map(w => [w.date, w.conflict, w.who || '', w.result, sk(w.src)]), note: r.combat_note || '' };
    if (r.guidance) D.GUIDE[r.id] = r.guidance.map(g => [g.phase, g.method, g.note || '', sk(g.src)]);
    if (r.profile) D.PROF[r.id] = rekey(r.profile);
    if (r.sim) D.SIM[r.id] = rekey(r.sim);
    if (r.suppliers) D.SUP[r.id] = rekey(r.suppliers);
    if (r.derived) D.DER[r.id] = rekey(r.derived);
    for (const a of r.aliases || []) D.ALIAS[a] = r.id;
  }
  return D;
}
