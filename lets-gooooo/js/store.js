// store.js — reads the built data, then overlays newer records from Firestore.
import { validateWeapon, validateBattle } from './validate.js';

export const ROOT = new URL('..', import.meta.url).href;
const cache = {};
export const getJSON = path => (cache[path] ??= fetch(ROOT + path, { cache: 'no-cache' }).then(r => {
  if (!r.ok) throw new Error(`${path} 讀取失敗（${r.status}）`);
  return r.json();
}));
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

export async function loadWeapons({ fresh = true, wait = 2500 } = {}) {
  const map = byId((await getJSON('data/generated/weapons.json')).weapons);
  if (fresh) {
    const s = await spec();
    const add = await Promise.race([newer('weapons', map, r => validateWeapon(r, s)), new Promise(ok => setTimeout(ok, wait, []))]);
    for (const r of add) map[r.id] = r;
  }
  return map;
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
