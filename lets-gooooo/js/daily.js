// daily.js — which battle, weapon and war-atlas entry each day shows. The schedule is generated ahead of
// time by tools/lets.mjs build; days already shown never change, new entries only affect tomorrow onwards.
export const twDay = (d = new Date()) => new Date(d.getTime() + 8 * 3600e3).toISOString().slice(0, 10);
export const addDays = (day, n) => new Date(Date.parse(day + 'T00:00:00Z') + n * 864e5).toISOString().slice(0, 10);
const hash = s => { let h = 2166136261; for (const c of s) { h ^= c.codePointAt(0); h = Math.imul(h, 16777619); } h ^= h >>> 13; h = Math.imul(h, 0x5bd1e995); return (h ^ h >>> 15) >>> 0; };

/** Anniversary first, otherwise the least-shown entries in a day-seeded order. */
function choose(pool, used, day, kind) {
  if (!pool.length) return null;
  const ann = pool.filter(p => p.md === day.slice(5));
  const min = Math.min(...pool.map(p => used[p.id] || 0));
  const from = ann.length ? ann : pool.filter(p => (used[p.id] || 0) === min);
  return from.map(p => p.id).sort((a, b) => hash(day + kind + a) - hash(day + kind + b))[0];
}
export function extendSchedule(prev, pools, today, horizon) {
  const kinds = ['battle', 'weapon', 'atlas'], days = {}, used = { battle: {}, weapon: {}, atlas: {} };
  for (const d of Object.keys(prev?.days || {}).sort()) if (d <= today) { days[d] = prev.days[d]; kinds.forEach((k, i) => { const id = days[d][i]; used[k][id] = (used[k][id] || 0) + 1; }); }
  for (let i = 0; i < horizon; i++) {
    const d = addDays(today, i); if (days[d]) continue;
    days[d] = kinds.map(k => { const id = choose(pools[k], used[k], d, k); if (id) used[k][id] = (used[k][id] || 0) + 1; return id; });
  }
  return { days };
}
/** [battleId, weaponId, atlasId] for a day; falls back to a stable pick past the horizon. */
export function pick(schedule, day, pools) {
  const d = schedule.days[day], kinds = ['battle', 'weapon', 'atlas'];
  return kinds.map((k, i) => { const ids = pools[k]; return d && ids.includes(d[i]) ? d[i] : ids.length ? ids[hash(day + k) % ids.length] : null; });
}
