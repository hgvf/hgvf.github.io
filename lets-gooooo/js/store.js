// store.js — reads the built data, then overlays newer records from Firestore.
import { validateWeapon, validateBattle } from './validate.js';

export const ROOT = new URL('..', import.meta.url).href;
const cache = {};
export const getJSON = path => (cache[path] ??= fetch(ROOT + path, { cache: 'no-cache' }).then(r => {
  if (!r.ok) throw new Error(`${path} 讀取失敗（${r.status}）`);
  return r.json();
}).catch(e => { delete cache[path]; throw e; }));
export const spec = () => getJSON('data/spec/weapon-spec.json');

/** The Firebase client is only loaded when it is reachable; offline the repo data still works. */
let _remote;
export const remote = () => (_remote ??= import('./remote.js').catch(e => { console.warn('資料庫連不上，只顯示 repo 內的資料', e); return null; }));

async function newer(kind, have, check) {
  const [meta, r] = await Promise.all([getJSON('data/generated/meta.json'), remote()]);
  if (!r) return [];
  const recs = await r.list(kind, meta.synced_at).catch(() => []);
  return recs.filter(x => {
    const v = check(x);
    if (v.errors.length) { console.warn('略過不合規的紀錄', x?.id, v.errors); return false; }
    return !have[x.id] || Date.parse(x.revision) > Date.parse(have[x.id].revision);
  });
}
const byId = list => Object.fromEntries(list.map(r => [r.id, r]));

/** Every weapon, cut down to what lists, links and comparisons need. The full record comes from loadWeapon(id). */
export const loadWeapons = async () => byId((await getJSON('data/generated/weapon-index.json')).weapons);
export const loadWeapon = id => getJSON(`data/weapons/${id}.json`);
/** Records saved on the site since the last sync. Slow or offline is fine: the page does not wait for it. */
export const newerWeapons = async map => { const s = await spec(); return newer('weapons', map, r => validateWeapon(r, s)); };
const LIGHT = ['id', 'status', 'revision', 'kind', 'category', 'role', 'single', 'icon', 'name', 'year', 'year_text', 'maker', 'countries', 'branches', 'aliases', 'generation', 'class', 'hotspot', 'count', 'count_src', 'badge', 'suppliers', 'sim', 'derived', 'profile', 'mounted_on', 'fired_by', 'loadout', 'kpi', 'sources'];
/** One line of weapon-index.json. No `schema`: that is how the site tells it from a full record. `filled` = [done, total]. */
export function lightWeapon(r, spec, linked) {
  const v = validateWeapon(r, spec, { linked }), o = Object.fromEntries(LIGHT.filter(k => r[k] !== undefined).map(k => [k, r[k]]));
  o.filled = [v.done, v.total];
  if (r.combat?.length) o.fights = r.combat.length;
  if (r.signature?.length) o.signature = r.signature.map(s => ({ name: s.name }));
  o.specs = Object.fromEntries(Object.entries(r.specs || {}).filter(([k, c]) => spec.fields[k]?.type === 'number' && c.value != null).map(([k, c]) => [k, { value: c.value, src: c.src, ...(!r.kpi?.length && c.text ? { text: c.text } : {}) }]));   // no kpi: the first specs stand in for it
  o.equip = Object.fromEntries(Object.entries(r.equip || {}).map(([k, v]) => [k, Array.isArray(v) ? v.filter(x => x.id).map(({ id, note, src }) => ({ id, note, src })) : []]));   // empty slots stay, they fix the order of links
  return o;
}
export async function loadBattleIndex({ fresh = true, wait = 2500 } = {}) {
  const map = byId((await getJSON('data/generated/battles.json')).battles);
  if (fresh) {
    const add = await Promise.race([newer('battles', map, r => validateBattle(r)), new Promise(ok => setTimeout(ok, wait, []))]);
    for (const r of add) map[r.id] = battleSummary(r);
  }
  return map;
}
export async function loadBattle(id) {
  if (!/^[a-z0-9-]+$/.test(id || '')) throw new Error('網址裡的戰例 id 不對');
  const map = await getJSON('data/generated/battles.json').then(x => byId(x.battles));
  const add = await Promise.race([newer('battles', map[id] ? { [id]: map[id] } : {}, r => validateBattle(r)), new Promise(ok => setTimeout(ok, map[id] ? 2500 : 12000, []))]);
  return add.find(r => r.id === id) || (map[id] ? getJSON(`data/battles/${id}.json`) : Promise.reject(new Error(`找不到戰例「${id}」`)));
}
/** What the catalog needs from a full battle record. tools/lets.mjs uses this too. */
export function battleSummary(r) {
  const v = validateBattle(r);
  return {
    id: r.id, title: r.title, date: r.date, date_label: r.date_label || r.date.replaceAll('-', '/'), war: r.war, location: r.location,
    sides: Object.fromEntries(Object.entries(r.sides).map(([k, s]) => [k, { zh: s.zh, countries: s.countries }])),
    domain: r.domain || [], summary: r.summary, result: r.result, tiles: r.tiles || [],
    weapons: [...new Set([...Object.values(r.weapons || {}).map(w => w.ref), ...Object.values(r.units).map(u => u.ref)].filter(Boolean))],
    views: Object.keys(r.views), level: v.level, status: r.status, revision: r.revision,
  };
}
export const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const FORMER = { SU: '蘇聯', YU: '南斯拉夫', DD: '東德', CS: '捷克斯洛伐克', VD: '北越' };  // Intl maps these onto today's countries
let names; const NAMED = {};
export const country = c => NAMED[c] ??= FORMER[c] || (() => { try { return (names ??= new Intl.DisplayNames(['zh-Hant-TW'], { type: 'region' })).of(c); } catch { return c; } })();
