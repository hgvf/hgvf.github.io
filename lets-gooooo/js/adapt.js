import { tiers } from './classify.js';
import { country } from './store.js';
import { equipSlots, slotState } from './validate.js';
// adapt.js — turns data/weapons/*.json records into the compact tables weapons/app.js draws from.
// `map` holds light records from the index; D.fill(record) swaps in a full one when its page opens.
// Pass an earlier `D` to rebuild its tables in place (the app keeps references to them).
export function adapt(map, spec, terms, D = { SRC: {}, E: {}, CC: {}, CAT: {}, DER: {}, SUP: {}, GRP: {}, DIR: {}, ALIAS: {}, USE: {}, SIM: {}, PROF: {}, GUIDE: {} }) {
  delete D.GTERM; delete D.fill; for (const t of Object.values(D)) for (const k of Object.keys(t)) delete t[k];
  D.SRC.Q = ['?', '尚未對照來源', '']; D.GTERM = terms;
  for (const [c, v] of Object.entries(spec.categories)) { D.CAT[c] = v.zh; D.GRP[c] = v.group; }
  for (const f of Object.values(spec.fields)) if (f.dir) D.DIR[f.label] = f.dir;
  const T = { system: 'sys', munition: 'mun', platform: 'plat' };
  const put = r => {
    const sk = k => k === 'unverified' || !r.sources?.[k] ? 'Q' : `${r.id}:${k}`;
    for (const [k, s] of Object.entries(r.sources || {})) D.SRC[`${r.id}:${k}`] = [s.type || '來源', s.title, /^https?:\/\//.test(s.url) ? s.url.replace(/["'<>]/g, encodeURIComponent) : ''];
    // the demo's profile / sim / supplier tables carry source keys in fixed places
    const rekey = v => Array.isArray(v) ? v.map((x, i) => i === v.length - 1 && typeof x === 'string' && (x === 'unverified' || r.sources?.[x]) ? sk(x) : rekey(x))
      : v && typeof v === 'object' ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, k === 'src' ? sk(x) : rekey(x)])) : v;
    const e = D.E[r.id] = { t: T[r.kind], cat: r.category, ic: r.icon || spec.categories[r.category].icon, zh: r.name.zh, en: r.name.en, yr: r.year, yt: r.year ?? r.year_text?.text ?? '', mk: r.maker || '', cc: r.countries || [], note: r.badge || '', st: [], facts: [], tiers: tiers(r, spec), rec: r, lite: !r.schema };
    [...e.cc, ...(r.ships || []).flatMap(s => [s.country, s.to].filter(Boolean))].forEach(c => { D.CC[c] ??= country(c); });
    if (r.class) e.cls = r.class; if (r.hotspot) e.hs = r.hotspot; if (r.count) { e.n = r.count; e.ns = sk(r.count_src); }
    for (const [k, c] of Object.entries(r.specs || {})) {
      const f = spec.fields[k]; if (!f || c.value == null) continue;
      if (f.type === 'number') { e.st.push([f.label, c.value, f.unit || '', sk(c.src)]); if (c.text || c.note) e.facts.push([f.label, [c.text && `${c.text} ${f.unit || ''}`, c.note].filter(Boolean).join(' · '), sk(c.src)]); }
      else e.facts.push([f.label, [c.value, c.note].filter(Boolean).join(' · '), sk(c.src)]);
    }
    e.facts.push(...(r.facts || []).map(f => [f[0], f[1], sk(f[2])]));
    e.kpi = r.kpi?.length ? r.kpi.map(k => [k[0], k[1], k[2], sk(k[3])])
      : e.st.slice(0, 3).map(s => { const c = Object.entries(r.specs).find(([k]) => spec.fields[k]?.label === s[0])?.[1]; return [s[0], c?.text || s[1].toLocaleString('en-US'), s[2], s[3]]; });
    e.sig = (r.signature || []).map(s => [s.name, s.text, sk(s.src)]);
    e.vars = (r.variants || []).map(v => [v.name, v.year, v.note || '', sk(v.src)]);
    const L = a => a.filter(o => map[o.id]).map(o => [o.id, o.note || '', sk(o.src)]);
    if (r.mounted_on) e.on = L(r.mounted_on); if (r.fired_by) e.by = L(r.fired_by); if (r.loadout) e.loads = L(r.loadout);
    e.eq = slots(r, spec, map, sk);
    if (r.usage?.length || r.combat?.length || r.combat_note) D.USE[r.id] = { use: (r.usage || []).map(u => [u.text, sk(u.src)]), war: (r.combat || []).map(w => [w.date, w.conflict, w.who || '', w.result, sk(w.src)]), note: r.combat_note || '' };
    if (r.guidance) D.GUIDE[r.id] = r.guidance.map(g => [g.phase, g.method, g.note || '', sk(g.src)]);
    if (r.profile) D.PROF[r.id] = rekey(r.profile);
    if (r.sim) D.SIM[r.id] = rekey(r.sim);
    if (r.suppliers) D.SUP[r.id] = rekey(r.suppliers);
    if (r.derived) D.DER[r.id] = rekey(r.derived);
    for (const a of r.aliases || []) D.ALIAS[a] = r.id;
  };
  Object.values(map).forEach(put);
  const wire = link(D, map, spec);
  D.fill = r => { map[r.id] = r; put(r); wire(r); };
  return D;
}
/** 搭載, slot by slot: { key, label, group, icon, items: [[id|null, name, note, src]], none, src, unk }. */
function slots(r, spec, map, sk) {
  const keys = [...new Set([...equipSlots(spec, r.category, r.role).map(f => f.key), ...Object.keys(r.equip || {}).filter(k => spec.equip[k])])];
  return keys.filter(k => r.equip?.[k]).map(key => {
    const v = r.equip[key], f = spec.equip[key], st = slotState(v);
    return { key, label: f.label, group: f.group, icon: f.icon, none: st === 'none' ? v.none : '', src: st === 'none' ? sk(v.src) : '', unk: st === 'unk' ? v.searched : null,
      items: st === 'has' ? v.map(x => map[x.id] ? [x.id, map[x.id].name.zh, x.note || '', sk(x.src)] : [null, x.name || x.id, x.note || '', sk(x.src)]) : [] };
  });
}
/** Each link is written once, on either side; the other side's page is filled in from here. Returns wire(record) for one page. */
function link(D, map, spec) {
  const back = {}, fits = {};
  const fit = (id, [key, item]) => {
    const eq = D.E[id].eq; if (eq.some(s => s.items.some(x => x[0] === item[0]))) return false;
    const f = spec.equip[key], s = eq.find(x => x.key === key);
    if (s) { s.items.push(item); s.none = ''; s.unk = null; } else eq.push({ key, label: f.label, group: f.group, icon: f.icon, none: '', src: '', unk: null, items: [item] });
    return true;
  };
  // a part that names its carrier under 搭載平台: add it to the slot of the carrier where that kind of part belongs
  for (const r of Object.values(map)) for (const [id, , note, src] of D.E[r.id].eq.find(s => s.key === 'platform')?.items || []) {
    const c = id && map[id], key = c && (spec.equip_home[r.category] || []).find(k => spec.categories[c.category].equip.includes(k)); if (!key) continue;
    const x = [key, [r.id, r.name.zh, note, src]]; if (fit(id, x)) (fits[id] ??= []).push(x);
  }
  for (const r of Object.values(map)) for (const s of D.E[r.id].eq) if (s.key !== 'platform') for (const [id, , note, src] of s.items) if (id && !(back[id] ??= []).some(x => x[0] === r.id)) back[id].push([r.id, note, src]);
  const join = r => {
    const e = D.E[r.id], own = new Set(e.eq.flatMap(s => s.items.map(x => x[0]))), kindOf = id => map[id].kind, firing = id => ['launcher', 'tube'].includes(map[id].category);
    const inbound = (back[r.id] || []).filter(x => !own.has(x[0])), item = x => [x[0], map[x[0]].name.zh, x[1], x[2]];
    const add = (key, label, group, icon, L) => {
      if (!L.length) return; const s = e.eq.find(x => x.key === key);
      if (s) { s.items.push(...L.map(item)); s.none = ''; s.unk = null; } else e.eq.push({ key, label, group, icon, none: '', src: '', unk: null, items: L.map(item) });
    };
    const plats = inbound.filter(x => kindOf(x[0]) === 'platform');
    if (r.kind === 'platform') add('aboard', '搭載於', 'air', 'ship', plats); else add('platform', spec.equip.platform.label, 'air', 'ship', plats);
    add('launcher', spec.equip.launcher.label, 'missile', 'vls', inbound.filter(x => kindOf(x[0]) !== 'platform' && firing(x[0])));
    add('within', '搭配或整合於', 'sense', 'radar', inbound.filter(x => kindOf(x[0]) !== 'platform' && !firing(x[0])));
    // short lists for the picture's link rail and the Burke cutaway
    const ids = f => e.eq.filter(f).flatMap(s => s.items.filter(x => x[0]).map(x => [x[0], x[2], x[3]]));
    const merge = (k, l) => { const have = new Set((e[k] || []).map(x => x[0])); l = [...(e[k] || []), ...l.filter(x => !have.has(x[0]) && have.add(x[0]))]; if (l.length) e[k] = l; };
    if (r.kind !== 'platform') merge('on', ids(s => s.key === 'platform')); else merge('at', ids(s => s.key === 'aboard'));
    merge('by', ids(s => s.key === 'launcher' && r.kind === 'munition').filter(x => firing(x[0])));
    merge('loads', ids(s => !['platform', 'aboard', 'within'].includes(s.key) && !(s.key === 'launcher' && r.kind === 'munition')));
  };
  Object.values(map).forEach(join);
  return r => { (fits[r.id] || []).forEach(x => fit(r.id, x)); join(r); };
}
