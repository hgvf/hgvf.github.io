// classify.js — who a record may be compared with, and which companies stand behind it.
// Shared by the site and the CLI; no DOM here.

/** Narrowest → widest comparison tiers: [[key, label], …]. A fighter adds its generation in front. */
export function tiers(r, spec) {
  const c = spec.categories[r.category], role = c?.roles?.[r.role], out = [];
  if (role?.gen && r.generation?.value) out.push([`${r.category}/${r.role}/${r.generation.value}`, `第 ${r.generation.value} 代${role.zh}`]);
  if (role) out.push([`${r.category}/${r.role}`, role.zh]);
  out.push([`${r.category}/`, c.zh]);
  return out;
}
export const typeLabel = (r, spec) => tiers(r, spec)[0][1];

const reg = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
/** Finds the companies named in free text such as 「Boeing（原 McDonnell Douglas）」. */
export function makerIndex(makers) {
  const alias = new Map();
  for (const [id, m] of Object.entries(makers)) for (const a of [m.en, m.zh, ...(m.aliases || [])]) if (a) alias.set(a.toLowerCase(), id);
  // longest name first, and never inside a longer Latin word
  const re = new RegExp([...alias.keys()].sort((a, b) => b.length - a.length).map(a => (/^[a-z0-9]/.test(a) ? '(?<![a-z0-9])' : '') + reg(a) + (/[a-z0-9]$/.test(a) ? '(?![a-z0-9])' : '')).join('|'), 'gi');
  /** Splits text into [string, makerId|null] pieces. */
  const split = text => {
    const out = []; let at = 0;
    for (const m of String(text || '').matchAll(re)) { if (m.index > at) out.push([text.slice(at, m.index), null]); out.push([m[0], alias.get(m[0].toLowerCase())]); at = m.index + m[0].length; }
    if (at < (text || '').length) out.push([text.slice(at), null]);
    return out;
  };
  const ids = text => [...new Set(split(text).map(p => p[1]).filter(Boolean))];
  return { split, ids };
}

/** { makerId: [{ id, main, parts:[role…] }] } over every record. */
export function makerCatalog(map, ix) {
  const out = {}, add = (m, id, main, part) => {
    const l = out[m] ??= [], e = l.find(x => x.id === id) || (l.push({ id, main: false, parts: [] }), l[l.length - 1]);
    if (main) e.main = true; if (part && !e.parts.includes(part)) e.parts.push(part);
  };
  for (const r of Object.values(map)) {
    ix.ids(r.maker).forEach(m => add(m, r.id, true));
    for (const [part, who] of r.suppliers || []) ix.ids(who).forEach(m => add(m, r.id, false, part));
  }
  return out;
}

// 「蘇聯」「美國 11 家船廠」「德國（廠商待查）」 say where something was built, not who built it.
const NOT_A_FIRM = /^(?:美國|英國|法國|德國|蘇聯|俄羅斯|中國|北韓|伊朗|伊拉克|烏克蘭|日本)$|\d+ ?家|多家|待查|宣稱/;

/** Companies nobody has described yet still get a page: the first name in 「製造商」 becomes its own entry. */
export function withUnknown(map, makers) {
  const all = { ...makers }, ix = makerIndex(makers);
  for (const r of Object.values(map)) {
    if (!r.maker || ix.ids(r.maker).length) continue;
    const en = r.maker.split(/[（(，,、；;／]/)[0].trim(); if (NOT_A_FIRM.test(en)) continue;
    const id = 'x-' + [...en.toLowerCase()].map(c => /[a-z0-9]/.test(c) ? c : /\s|[-_.&]/.test(c) ? '-' : c.codePointAt(0).toString(36)).join('');
    if (en) all[id] ??= { en, country: r.countries?.[0] };
  }
  return all;
}
