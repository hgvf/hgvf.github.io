// validate.js — the single set of rules for new data. The 新增 dialog, tools/lets.mjs and the
// Firestore sync all import this file, so a record that passes in one place passes everywhere.

const ID = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const isObj = v => v && typeof v === 'object' && !Array.isArray(v);
const num = v => typeof v === 'number' && Number.isFinite(v);
const str = v => typeof v === 'string' && v.trim() !== '';
const web = u => typeof u === 'string' && /^https?:\/\/[^\s"'<>]+$/.test(u);

function walk(v, path, fn) {
  if (Array.isArray(v)) v.forEach((x, i) => walk(x, `${path}[${i}]`, fn));
  else if (isObj(v)) for (const k in v) walk(v[k], path ? `${path}.${k}` : k, fn);
  else fn(v, path);
}
const noHtml = (rec, errors) => walk(rec, '', (v, p) => {
  if (typeof v === 'string' && /<\/?[a-z!]|javascript:/i.test(v)) errors.push(`${p}：不可放 HTML，只收純文字`);
});

/** Required spec fields as [{key,label,unit,type,hint}]: the category's own, plus what the role adds, minus what it never has. */
export function weaponFields(spec, category, single, role) {
  const c = spec.categories[category] || {}, skip = c.roles?.[role]?.omit || [], base = [...new Set([...(c.fields || []), ...(c.roles?.[role]?.add || [])])].filter(k => !skip.includes(k));
  // one named ship (single: true) needs its career instead of a build count
  return (single ? [...(c.single_add || []), ...base.filter(k => !(c.single_omit || []).includes(k))] : base)
    .map(key => ({ key, ...spec.fields[key] })).filter(f => !f.optional);
}

/** Carried-equipment slots (搭載) a record must answer, as [{key,label,group,icon,hint}]. */
export function equipSlots(spec, category, role) {
  const c = spec.categories[category] || {}, omit = c.roles?.[role]?.equip_omit || [];
  return (c.equip || []).filter(k => !omit.includes(k)).map(key => ({ key, ...spec.equip[key] }));
}
/** What one slot says: 'has' items, 'none' fitted, 'unk' (looked for, not found), or '' when nobody answered it. */
export const slotState = v => Array.isArray(v) ? (v.length ? 'has' : '') : isObj(v) ? (str(v.none) ? 'none' : 'value' in v && v.value === null ? 'unk' : '') : '';
/** A 規格表 field the 搭載 slots already answer (`from`, narrowed by `match`): { items } or { none, src }, else null.
 *  slots = [{ key, items: [{ id, name, note, src }], none, src }]. Such a field is never typed a second time. */
export function carried(f, slots) {
  if (!f?.from) return null;
  const re = f.match && new RegExp(f.match, 'i'), mine = f.from.map(k => slots.find(s => s.key === k)).filter(Boolean);
  const seen = new Set(), items = mine.flatMap(s => s.items || []).filter(x => (!re || re.test([x.id, x.name, x.note].join(' '))) && !seen.has(x.id || x.name) && seen.add(x.id || x.name));
  if (items.length) return { items };
  return !re && mine.length && mine.every(s => s.none) ? { none: mine[0].none, src: mine[0].src } : null;
}
const rawSlots = equip => Object.entries(equip).map(([key, v]) => Array.isArray(v) ? { key, items: v } : { key, none: v?.none, src: v?.src });
/** Ids that some other record carries: their 搭載平台 slot is filled in from the carrier's side. */
export function linkedIds(records) {
  const s = new Set();
  for (const r of records) for (const k in r.equip || {}) if (k !== 'platform' && Array.isArray(r.equip[k])) for (const x of r.equip[k]) if (x.id) s.add(x.id);
  return s;
}

/** @returns {{errors:string[], warnings:string[], missing:{key,label}[], done:number, total:number}} */
export function validateWeapon(r, spec, { known, linked } = {}) {
  const errors = [], warnings = [], missing = [];
  const out = () => ({ errors, warnings, missing, done: total - missing.length, total });
  let total = 0;
  if (!isObj(r)) { errors.push('不是一個 JSON 物件'); return out(); }
  if (r.schema !== 'lets-weapon/1') errors.push('schema 必須是 "lets-weapon/1"');
  if (!ID.test(r.id || '')) errors.push('id 只能用小寫英數與連字號，例如 "rim-116-ram"');
  if (spec.reserved_ids?.includes(r.id) || /^(?:vs|sim|maker|org|comment)-|^org$/.test(r.id || '')) errors.push(`id「${r.id}」是保留字`);
  if (!spec.statuses[r.status]) errors.push('status 必須是 draft 或 verified');
  const cat = spec.categories[r.category];
  if (!cat) { errors.push(`category 不認得「${r.category}」，可用：${Object.keys(spec.categories).join('、')}`); return out(); }
  if (r.kind !== cat.kind) errors.push(`kind 應為 "${cat.kind}"（分類 ${r.category}）`);
  if (!str(r.revision) || isNaN(Date.parse(r.revision))) errors.push('revision 要填 ISO 時間，例如 "2026-12-24T08:00:00Z"');
  noHtml(r, errors);

  const src = isObj(r.sources) ? r.sources : {};
  for (const k in src) {
    if (!str(src[k]?.title)) errors.push(`sources.${k}.title 沒填`);
    if (!web(src[k]?.url)) errors.push(`sources.${k}.url 必須是實際打開過的 http(s) 網址`);
  }
  for (const k in src) {
    let h = ''; try { h = new URL(src[k].url).hostname; } catch { continue; }
    const hitBy = t => Object.keys(t || {}).find(d => h === d || h.endsWith('.' + d)), P = spec.source_policy || {};
    if (hitBy(P.banned)) errors.push(`sources.${k}：${P.banned[hitBy(P.banned)]} 禁止轉載，不能用`);
    else if (hitBy(P.reference_only)) errors.push(`sources.${k}：${P.reference_only[hitBy(P.reference_only)]} 只能參考，請換成可引用的來源`);
  }
  const demo = r.status === 'demo', full = r.status === 'verified';
  const checkSrc = (k, at) => {
    if (k === 'unverified') { if (full) errors.push(`${at}：status 是 verified，不能有 unverified`); }
    else if (!src[k]) errors.push(`${at}：出處「${k}」不在 sources 裡`);
  };
  const need = (ok, key, label) => { total++; if (!ok) missing.push({ key, label }); };

  need(str(r.name?.zh) && str(r.name?.en), 'name', '中英文名稱');
  if (!str(r.name?.zh) || !str(r.name?.en)) errors.push('name.zh 與 name.en 都要填');
  const role = cat.roles?.[r.role];
  if (r.role != null && !role) errors.push(`role 不認得「${r.role}」，${r.category} 可用：${Object.entries(cat.roles || {}).map(([k, v]) => `${k}（${v.zh}）`).join('、')}`);
  if (cat.roles) need(!!role, 'role', '用途分類');
  if (role?.gen) {
    need(role.gen.includes(r.generation?.value), 'generation', '第幾代');
    if (r.generation != null && !role.gen.includes(r.generation?.value)) errors.push(`generation.value 只能是 ${role.gen.join('、')}`);
    else if (r.generation) checkSrc(r.generation.src, 'generation');
  } else if (r.generation != null) errors.push('generation 只用在戰鬥機');
  need(Number.isInteger(r.year) || str(r.year_text?.text), 'year', '服役年份');
  if (r.year != null && !Number.isInteger(r.year)) errors.push('year 要是整數或 null');
  if (r.year_text != null) { if (!str(r.year_text?.text)) errors.push('year_text 要寫成 {"text":"1950 年代","src":"出處"}'); else checkSrc(r.year_text.src, 'year_text'); if (Number.isInteger(r.year)) errors.push('year 查到了就不要再寫 year_text'); }
  need(str(r.maker), 'maker', '製造商');
  need(Array.isArray(r.countries) && r.countries.length > 0, 'countries', '使用國');
  if (!Array.isArray(r.countries) || r.countries.some(c => !/^[A-Z]{2}$/.test(c))) errors.push('countries 要是 ISO 兩碼大寫陣列，例如 ["US","JP"]');
  if (r.branches != null) {
    const B = spec.branches;
    if (!isObj(r.branches)) errors.push('branches 要寫成 {"JP":["navy"]}');
    else for (const [c, l] of Object.entries(r.branches)) {
      if (!r.countries?.includes(c)) errors.push(`branches.${c}：countries 裡沒有這個國家`);
      if (!Array.isArray(l) || !l.length || l.some(k => !B.order.includes(k))) errors.push(`branches.${c} 只能用 ${B.order.map(k => `${k}（${B.zh[k]}）`).join('、')}`);
    }
  }
  need(str(r.summary), 'summary', '摘要');
  need(Array.isArray(r.variants) && r.variants.length > 0 || str(r.variants_note), 'variants', '改型');
  need(Array.isArray(r.usage) && r.usage.length > 0, 'usage', '使用方式');
  need(Array.isArray(r.combat) && r.combat.length > 0 || str(r.combat_note), 'combat', '實戰紀錄');

  if (!isObj(r.specs)) errors.push('specs 要是物件');
  const specs = isObj(r.specs) ? r.specs : {};
  for (const k in specs) {
    const f = spec.fields[k], c = specs[k];
    if (!f) { errors.push(`specs.${k}：沒有這個規格欄位`); continue; }
    if (isObj(c) && 'na' in c) { if (!str(c.na) || 'value' in c) errors.push(`specs.${k}（${f.label}）：不適用時只寫 {"na":"原因"}`); continue; }
    if (!isObj(c) || !('value' in c)) { errors.push(`specs.${k} 要寫成 {"value":…,"src":"…"}`); continue; }
    if (c.value === null) {
      if (!Array.isArray(c.searched) || c.searched.filter(str).length < 2) errors.push(`specs.${k}（${f.label}）：查不到時要在 searched 列出至少 2 個查過的地方`);
      continue;
    }
    if (f.type === 'number' ? !num(c.value) : !str(c.value)) errors.push(`specs.${k}（${f.label}）：value 要是${f.type === 'number' ? '數字，範圍寫進 text' : '文字'}`);
    checkSrc(c.src, `specs.${k}（${f.label}）`);
  }
  // 互相矛盾的數字多半是抄錯型號或單位
  for (const [a, b] of [['empty_kg', 'mtow_kg'], ['displacement_std_t', 'displacement_full_t'], ['displacement_surf_t', 'displacement_sub_t'], ['combat_radius_km', 'ferry_range_km'], ['warhead_kg', 'weight_kg']]) {
    const x = specs[a]?.value, y = specs[b]?.value;
    if (num(x) && num(y) && x > y) warnings.push(`${spec.fields[a].label}（${x}）比${spec.fields[b].label}（${y}）大，請查是不是抄到別的型號或單位`);
  }
  for (const f of weaponFields(spec, r.category, r.single, r.role)) {
    const have = isObj(specs[f.key]) && ('value' in specs[f.key] || 'na' in specs[f.key]), by = isObj(r.equip) ? carried(f, rawSlots(r.equip)) : null;
    if (have && specs[f.key].value == null && by) errors.push(`specs.${f.key}（${f.label}）：搭載欄已有答案，會自動帶入；請刪掉這格的「查不到」或「不適用」`);
    need(have || !!by || f.from?.includes('platform') && !!linked?.has(r.id), `specs.${f.key}`, f.label);
  }

  const rows = (key, fn) => { if (r[key] == null) return; if (!Array.isArray(r[key])) errors.push(`${key} 要是陣列`); else r[key].forEach((x, i) => fn(x, `${key}[${i}]`)); };
  rows('variants', (v, p) => { if (!str(v?.name) || !num(v?.year)) errors.push(`${p} 需要 name 與 year（數字）`); else checkSrc(v.src, p); });
  rows('signature', (v, p) => { if (!str(v?.name) || !str(v?.text)) errors.push(`${p} 需要 name 與 text`); else checkSrc(v.src, p); });
  if (r.signature?.length > 3) errors.push('signature 最多 3 項：只寫這件武器獨有、最關鍵的設計');
  rows('usage', (v, p) => { if (!str(v?.text)) errors.push(`${p} 需要 text`); else checkSrc(v.src, p); });
  rows('combat', (v, p) => { if (!str(v?.date) || !str(v?.conflict) || !str(v?.result)) errors.push(`${p} 需要 date、conflict、result`); else checkSrc(v.src, p); });
  rows('guidance', (v, p) => { if (!str(v?.phase) || !str(v?.method)) errors.push(`${p} 需要 phase 與 method`); else checkSrc(v.src, p); });
  for (const key of ['facts', 'kpi', 'suppliers']) rows(key, (v, p) => { if (!Array.isArray(v) || v.length !== (key === 'kpi' ? 4 : 3)) errors.push(`${p} 格式不對`); else checkSrc(v[v.length - 1], p); });
  for (const key of ['mounted_on', 'fired_by', 'loadout']) rows(key, (v, p) => {
    if (!ID.test(v?.id || '')) errors.push(`${p}.id 要是資料庫裡的 id`);
    else { checkSrc(v.src, p); if (known && !known.has(v.id)) warnings.push(`${p}：「${v.id}」還不在資料庫，頁面會先略過這個連結`); }
  });
  const legacy = ['mounted_on', 'fired_by', 'loadout'].filter(k => r[k]?.length);
  if (legacy.length) warnings.push(`${legacy.join('、')} 是舊寫法，請改寫進 equip 的對應欄位`);
  if (r.equip != null && !isObj(r.equip)) errors.push('equip 要是物件');
  const equip = isObj(r.equip) ? r.equip : {};
  for (const k in equip) {
    const f = spec.equip[k], v = equip[k], at = `equip.${k}`;
    if (!f) { errors.push(`${at}：沒有這個搭載欄位`); continue; }
    if (cat.equip && !cat.equip.includes(k)) warnings.push(`${at}（${f.label}）：「${cat.zh || r.category}」類沒有這一欄，請刪掉或移到正確的欄位`);
    const st = slotState(v), name = `${at}（${f.label}）`;
    if (!st) { errors.push(`${name}：要寫成項目陣列、{"none":"…"} 或 {"value":null,"searched":[…]}`); continue; }
    if (st === 'none') { checkSrc(v.src, name); continue; }
    if (st === 'unk') { if (!Array.isArray(v.searched) || v.searched.filter(str).length < 2) errors.push(`${name}：查不到時要在 searched 列出至少 2 個查過的地方`); continue; }
    v.forEach((x, i) => {
      const p = `${at}[${i}]（${f.label}）`;
      if (!isObj(x) || !(ID.test(x.id || '') || str(x.name))) { errors.push(`${p} 需要資料庫的 id，或還沒收錄時的 name`); return; }
      if (x.id === r.id) errors.push(`${p}：不能列自己`);
      if (x.id && known && !known.has(x.id)) warnings.push(`${p}：「${x.id}」還不在資料庫，請改用 name`);
      checkSrc(x.src, p);
    });
  }
  for (const f of equipSlots(spec, r.category, r.role)) need(!!slotState(equip[f.key]) || f.key === 'platform' && !!linked?.has(r.id), `equip.${f.key}`, `搭載：${f.label}`);
  if (r.single && !cat.single_add) errors.push('single 只用在艦艇');
  if (cat.roster && !r.single) need(Array.isArray(r.ships) && r.ships.length > 0, 'ships', '逐艦名冊');
  if (r.ships?.length && !/^\d{4}-\d{2}/.test(r.ships_asof || '')) errors.push('ships_asof 要填名冊的查核日期，例如 "2026-12"');
  rows('ships', (v, p) => {
    if (!str(v?.name) || !/^[A-Z]{2}$/.test(v.country || '')) errors.push(`${p} 需要 name 與 country（ISO 兩碼）`);
    if (!spec.ship_status[v?.status]) errors.push(`${p}.status 只能是 ${Object.keys(spec.ship_status).join('、')}`);
    for (const k of ['ordered', 'laid_down', 'launched', 'commissioned', 'decommissioned']) if (v?.[k] != null && !/^\d{4}(-\d{2}){0,2}$/.test(v[k])) errors.push(`${p}.${k} 要寫成 YYYY、YYYY-MM 或 YYYY-MM-DD`);
    if (v?.to != null && !/^[A-Z]{2}$/.test(v.to)) errors.push(`${p}.to 要是 ISO 兩碼國家`);
    checkSrc(v?.src, p); if (v?.fleet_src) checkSrc(v.fleet_src, `${p}.fleet`);
    const nm = str(v?.name) ? v.name.trim() : '', yr = k => +String(v?.[k] || 0).slice(0, 4);
    if (nm && (nm.replace(/[^\p{L}\p{N}]/gu, '').length < 2 || /[|{}<>=[\]]|''|\sclass$/.test(nm) || /^(TB[ADC]|unknown|unnamed)$/i.test(nm))) warnings.push(`${p}：艦名「${nm}」像是抄表格時抓錯，請對原文`);
    if (v?.to && v.to === v.country) warnings.push(`${p}（${nm}）：移交對象和原屬國相同`);
    if (v?.status === 'transferred' && !v.to) warnings.push(`${p}（${nm}）：狀態是移交他國，請填 to`);
    if (v?.status === 'active' && (v.decommissioned || /^\d{4} 年(拆解|當靶船|戰沉|失事)/.test(v.note || ''))) warnings.push(`${p}（${nm}）：標成服役中，但有除役日或下場`);
    if (yr('commissioned') && yr('launched') > yr('commissioned')) warnings.push(`${p}（${nm}）：下水比服役晚`);
    if (v?.country && !r.single && !r.countries?.includes(v.country)) warnings.push(`${p}（${nm}）：國家 ${v.country} 不在 countries`);
  });
  if (cat.units) need(Array.isArray(r.units) && r.units.length > 0 || str(r.units_note), 'units', '部隊編制');
  if (r.units?.length && !/^\d{4}-\d{2}/.test(r.units_asof || '')) errors.push('units_asof 要填編制的查核日期，例如 "2026-12"');
  rows('units', (v, p) => {
    if (!str(v?.name) || !/^[A-Z]{2}$/.test(v.country || '')) errors.push(`${p} 需要 name 與 country（ISO 兩碼）`);
    if (!spec.unit_status[v?.status]) errors.push(`${p}.status 只能是 ${Object.keys(spec.unit_status).join('、')}`);
    if (v?.qty != null && !num(v.qty)) errors.push(`${p}.qty 要是數字`);
    checkSrc(v?.src, p);
  });
  if (r.sim != null) for (const k of ['v', 'alt', 'ta', 'g', 'rmin', 'gd', 'minAlt']) {
    const c = r.sim[k]; if (c != null && k !== 'gd' && !(Array.isArray(c) && num(c[0]))) errors.push(`sim.${k} 要寫成 [數字, 出處]`);
  }
  if (r.profile != null && !(r.profile.v || []).every(v => str(v?.n) && Array.isArray(v.pts) && v.pts.every(p => num(p[0]) && num(p[1])))) errors.push('profile 格式不對');

  if (full && missing.length) errors.push(`status 是 verified，但還缺 ${missing.length} 項：${missing.map(m => m.label).join('、')}`);
  else if (!demo && missing.length) warnings.push(`還缺 ${missing.length} 項規格：${missing.map(m => m.label).join('、')}`);
  return out();
}

// ───────────────────────────────── battles ─────────────────────────────────

const KINDS = ['ship', 'sub', 'jet', 'prop', 'heli', 'drone', 'msl', 'tank', 'sam', 'inf', 'base'];
const SIDES = ['a', 'b', 'n'];
const VIEWS = ['map', 'tac', 'prof', 'v3', 'hit'];
const ll = p => Array.isArray(p) && num(p[0]) && num(p[1]) && Math.abs(p[0]) <= 180 && Math.abs(p[1]) <= 90;

/** @returns {{errors:string[], warnings:string[], missing:{key,label}[], done:number, total:number, level:string}} */
export function validateBattle(r, { knownWeapons } = {}) {
  const errors = [], warnings = [], missing = [];
  let total = 0;
  const E = m => errors.push(m);
  const out = () => {
    const v = r?.views || {};
    const level = v.map && v.tac && v.prof && v.v3 && v.hit && r.report && r.forces?.length ? '完整' : '基本';
    return { errors, warnings, missing, done: total - missing.length, total, level };
  };
  if (!isObj(r)) { E('不是一個 JSON 物件'); return out(); }
  noHtml(r, errors);
  if (r.schema !== 'lets-battle/1') E('schema 必須是 "lets-battle/1"');
  if (!ID.test(r.id || '')) E('id 只能用小寫英數與連字號，例如 "general-belgrano-1982"');
  if (!str(r.revision) || isNaN(Date.parse(r.revision))) E('revision 要填 ISO 時間');
  if (!['draft', 'verified'].includes(r.status)) E('status 必須是 draft 或 verified');
  if (!str(r.title?.zh) || !str(r.title?.en)) E('title.zh 與 title.en 都要填');
  if (!/^\d{4}-\d{2}-\d{2}$/.test(r.date || '')) E('date 要是 YYYY-MM-DD（交戰當天，當地日期）');
  if (!ID.test(r.war?.id || '') || !str(r.war?.zh)) E('war 需要 {id, zh, en}');
  if (!ll([r.location?.lng, r.location?.lat])) E('location 需要 lat、lng 與 name');
  if (!isObj(r.clock) || !num(r.clock.utc_offset)) E('clock.utc_offset 要填當地時區（小時），例如 -3');
  for (const k of ['summary', 'result']) if (!str(r[k])) E(`${k} 沒填`);

  if (!isObj(r.sides) || !isObj(r.sides.a) || !isObj(r.sides.b)) E('sides 需要 a、b 兩方');
  else for (const k in r.sides) {
    if (!SIDES.includes(k)) E(`sides.${k}：只能用 a、b、n（第三方）`);
    if (!str(r.sides[k].zh)) E(`sides.${k}.zh 沒填`);
    if (!Array.isArray(r.sides[k].countries) || r.sides[k].countries.some(c => !/^[A-Z]{2}$/.test(c))) E(`sides.${k}.countries 要是 ISO 兩碼陣列`);
  }
  const t0 = r.time?.start, t1 = r.time?.end;
  if (!num(t0) || !num(t1) || t1 <= t0) E('time.start / time.end 要填（從 date 當地 00:00 起算的分鐘數）');
  if (r.time?.knots && !(r.time.knots.length > 1 && r.time.knots.every((k, i, a) => num(k[0]) && num(k[1]) && (!i || k[0] > a[i - 1][0] && k[1] > a[i - 1][1])) && r.time.knots[0][0] === 0 && r.time.knots.at(-1)[0] === 1))
    E('time.knots 要從 [0,開始] 遞增到 [1,結束]');

  const units = isObj(r.units) ? r.units : {}, weapons = isObj(r.weapons) ? r.weapons : {};
  if (!Object.keys(units).length) E('units 至少要有一個單位');
  const refCheck = (ref, at) => { if (ref && knownWeapons && !knownWeapons.has(ref)) warnings.push(`${at}：武器資料庫還沒有「${ref}」，請一併新增`); };
  for (const id in units) {
    const u = units[id], p = `units.${id}`;
    if (!/^[a-z][a-z0-9_]*$/.test(id)) E(`${p}：單位代號只能用小寫英數與底線`);
    if (!SIDES.includes(u.side)) E(`${p}.side 只能是 a、b、n`);
    if (!KINDS.includes(u.kind)) E(`${p}.kind 只能是 ${KINDS.join('、')}`);
    if (!str(u.zh)) E(`${p}.zh 沒填`);
    if (u.track) {
      if (!Array.isArray(u.track) || u.track.length < 2) E(`${p}.track 至少兩點`);
      else u.track.forEach((q, i, a) => { if (!num(q[0]) || !ll([q[1], q[2]]) || !num(q[3])) E(`${p}.track[${i}] 要是 [分鐘, 經度, 緯度, 高度m]`); else if (i && q[0] <= a[i - 1][0]) E(`${p}.track[${i}] 時間沒有遞增`); });
    } else if (u.orbit) { if (!ll(u.orbit.center) || !num(u.orbit.t0) || !num(u.orbit.t1) || !num(u.orbit.rx) || !num(u.orbit.ry)) E(`${p}.orbit 需要 center、rx、ry、t0、t1`); }
    else if (!ll(u.pos)) E(`${p} 需要 pos [經度, 緯度]、track 或 orbit 其中一個`);
    (u.moves || []).forEach((m, i) => { if (!num(m.t0) || !num(m.t1) || m.t1 <= m.t0 || !ll(m.to)) E(`${p}.moves[${i}] 需要 t0 < t1 與 to`); });
    if (!Array.isArray(u.states) || !u.states.length || u.states.some(s => !num(s[0]) || !str(s[1]))) E(`${p}.states 要是 [[分鐘, 狀態, 是否強調]]，至少一筆`);
    (u.loadout || []).forEach((l, i) => {
      if (!weapons[l.w]) E(`${p}.loadout[${i}]：weapons 裡沒有「${l.w}」`);
      if (!Array.isArray(l.phases) || !l.phases.length || l.phases.some(x => !num(x[0]) || typeof x[1] !== 'string')) E(`${p}.loadout[${i}].phases 要是 [[分鐘, 文字, 是否強調]]`);
    });
    refCheck(u.ref, p);
  }
  for (const id in weapons) {
    if (!str(weapons[id].zh)) E(`weapons.${id}.zh 沒填`);
    if (!str(weapons[id].ref)) warnings.push(`weapons.${id} 沒有 ref，不會連到武器資料庫`); else refCheck(weapons[id].ref, `weapons.${id}`);
  }
  const inTime = t => num(t) && t >= t0 && t <= t1;
  if (!Array.isArray(r.events) || r.events.length < 3) E('events 至少 3 筆');
  else r.events.forEach((e, i, a) => {
    if (!inTime(e.t)) E(`events[${i}].t 超出 time 範圍`);
    if (i && e.t < a[i - 1].t) E(`events[${i}] 沒有照時間排`);
    if (!str(e.text)) E(`events[${i}].text 沒填`);
    if (!['a', 'b', 'n', 'hit'].includes(e.side)) E(`events[${i}].side 只能是 a、b、n、hit`);
    if (e.view && !(r.views || {})[e.view]) E(`events[${i}].view「${e.view}」沒有對應的 views`);
  });
  (r.actions || []).forEach((a, i) => { if (!inTime(a[0]) || !units[a[1]] || !str(a[2])) E(`actions[${i}] 要是 [時間範圍內的分鐘, 單位代號, 文字]`); });
  const V = isObj(r.views) ? r.views : {};
  if (!V.map) E('views.map 必填（全域圖）');
  for (const k in V) if (!VIEWS.includes(k)) E(`views.${k} 不認得`);
  for (const k of ['map', 'tac']) if (V[k] && !(Array.isArray(V[k].bounds) && V[k].bounds.length === 4 && V[k].bounds.every(num) && V[k].bounds[0] < V[k].bounds[1] && V[k].bounds[2] > V[k].bounds[3])) E(`views.${k}.bounds 要是 [西經度, 東經度, 北緯度, 南緯度]`);
  if (V.prof && !units[V.prof.ref]) E('views.prof.ref 要是一個單位代號'); else if (V.prof && !units[V.prof.ref].pos && !(units[V.prof.ref].track?.length > 1)) E('views.prof.ref 的單位要有 pos 或 track');
  if (V.hit && !units[V.hit.unit]) E('views.hit.unit 要是一個單位代號');
  if (V.v3 && !ll(V.v3.origin)) E('views.v3.origin 要是 [經度, 緯度]');
  // optional blocks: a wrong shape here would break the page, so name the field instead
  const list = (v, at, ok, want) => { if (v == null) return; if (!Array.isArray(v)) E(`${at} 要是陣列`); else v.forEach((x, i) => { if (!ok(x)) E(`${at}[${i}] 要寫成 ${want}`); }); };
  const strs = v => Array.isArray(v) && v.every(str), poly = v => Array.isArray(v) && v.length > 2 && v.every(ll);
  if (isObj(V.hit)) {
    const H = V.hit, xy = p => Array.isArray(p) && num(p[0]) && num(p[1]), said = q => Array.isArray(q) && num(q[0]) && str(q[1]);
    if (!xy(H.impact)) E('views.hit.impact 要是 [x, y]');
    if (H.waterline != null && !(H.waterline >= 60 && H.waterline <= 500)) E('views.hit.waterline 要是 60 到 500 的數字（海面的 y，預設 330）');
    list(H.notes, 'views.hit.notes', n => xy(n?.at) && str(n.text) && (!n.t || Array.isArray(n.t)), '{t:[起,迄], at:[x,y], text, side}');
    list(H.chips, 'views.hit.chips', said, '[命中後分鐘, 文字]'); list(H.before, 'views.hit.before', said, '[分鐘, 文字]'); list(H.labels, 'views.hit.labels', l => xy(l) && str(l[2]), '[x, y, 文字]');
    if (H.before?.some?.((q, i, a) => i && q[0] < a[i - 1][0])) E('views.hit.before 沒有照時間排');
    if (H.callout && !(xy(H.callout.at) && strs(H.callout.lines))) E('views.hit.callout 要是 {at:[x,y], lines:[文字]}');
    if (H.sunk && !str(H.sunk.title)) E('views.hit.sunk 要是 {title, note}（沉沒時刻寫在單位的 sunk）');
  }
  list(r.tiles, 'tiles', t => isObj(t) && t.value != null && str(t.label), '{icon,value,label,side}');
  list(r.conditions, 'conditions', c => Array.isArray(c) && str(c[0]) && str(c[1]), '[項目, 值]');
  list(r.land, 'land', poly, '[[經,緯],…] 多邊形'); list(r.water, 'water', poly, '[[經,緯],…] 多邊形');
  list(r.places, 'places', q => ll(q?.at) && str(q.text), '{at:[經,緯],text}');
  list(r.disputes, 'disputes', d => str(d?.topic) && strs(d.versions), '{topic, versions:[文字]}');
  list(r.forces, 'forces', f => str(f?.title) && SIDES.includes(f.side) && Array.isArray(f.units) && f.units.every(u => units[u]) && Array.isArray(f.platforms) && f.platforms.every(q => str(q?.name) && (q.unit ? units[q.unit] : str(q.ref))), '{side, title, sub, units:[單位代號], platforms:[{unit 或 ref, name, sub}]}');
  const AAR = {
    stats: a => Array.isArray(a.items) && a.items.every(Array.isArray), chain: a => strs(a.steps) && (!a.sub || strs(a.sub.chips)),
    bars: a => Array.isArray(a.rows) && a.rows.every(q => Array.isArray(q) && Array.isArray(q[1]) && q[1].every(z => Array.isArray(z) && num(z[0]))),
    people: a => num(a.total) && a.total > 0 && Array.isArray(a.parts) && a.parts.every(q => Array.isArray(q) && num(q[0])),
  };
  list(r.aar, 'aar', a => str(a?.title) && !!AAR[a.kind]?.(a), 'stats／bars／people／chain 其中一種格式（見規格書）');
  if (r.report != null) {
    const R = r.report, box = b => Array.isArray(b) && b.length === 4 && b.every(num);
    if (!str(R.title) || !box(R.bounds)) E('report 需要 title 與 bounds');
    const route = q => isObj(q) && (Array.isArray(q.pts) ? q.pts.every(ll) : !!units[q.unit]?.track);
    list(R.routes, 'report.routes', route, '{unit（要有 track）或 pts, side}');
    list(R.sequence, 'report.sequence', q => q?.n != null && str(q.time) && str(q.text) && (!q.at || ll(q.at)), '{n, time, text, side, at}');
    list(R.labels, 'report.labels', q => ll(q?.at) && str(q.text), '{at, text}');
    list(R.circles, 'report.circles', q => ll(q?.at) && num(q.km) && (!q.text || Array.isArray(q.text_at)), '{at, km, text, text_at}');
    if (R.stamp && !(Array.isArray(R.stamp.at) && strs(R.stamp.lines))) E('report.stamp 要寫成 {at:[x,y], lines:[文字]}');
    if (R.inset) { if (!box(R.inset.bounds)) E('report.inset.bounds 沒填'); list(R.inset.routes, 'report.inset.routes', route, '{unit 或 pts, side}'); }
    if (R.profile && !(num(R.profile.max_nm) && num(R.profile.max_alt) && Array.isArray(R.profile.lines))) E('report.profile 需要 max_nm、max_alt、lines');
  }
  for (const k of ['map', 'tac']) list(V[k]?.overlays, `views.${k}.overlays`, o => {
    const at = ll(o?.at) || !!units[o?.unit];
    return { label: () => at, circle: () => at && num(o.km), rings: () => at && Array.isArray(o.nm), zone: () => Array.isArray(o.lon), area: () => poly(o.pts), line: () => Array.isArray(o.pts) && o.pts.every(ll), ellipse: () => at, band: () => ll(o.from) && ll(o.to), north: () => at, spot: () => at, icon: () => at, tether: () => !!units[o.a] && !!units[o.b] }[o?.k]?.() || false;
  }, '規格書列出的 overlay 格式');
  if (!Array.isArray(r.sources) || !r.sources.length) E('sources 至少一筆');
  else r.sources.forEach((s, i) => { if (!str(s.title) || !web(s.url)) E(`sources[${i}] 需要 title 與實際打開過的 url`); });

  const need = (ok, key, label) => { total++; if (!ok) missing.push({ key, label }); };
  need(r.land?.length || r.land_none, 'land', '海岸線或地形');
  need(V.tac, 'views.tac', '戰術俯視');
  need(V.prof, 'views.prof', '側視剖面');
  need(V.v3, 'views.v3', '3D');
  need(V.hit, 'views.hit', '命中特寫');
  need(r.actions?.length, 'actions', '單位動作氣泡');
  need(r.tiles?.length, 'tiles', '頁首數字');
  need(r.conditions?.length, 'conditions', '天候與環境');
  need(r.forces?.length, 'forces', '交戰雙方');
  need(r.aar?.length, 'aar', '戰報卡片');
  need(r.report, 'report', '戰報流程圖');
  need(r.disputes?.length || r.disputes_none, 'disputes', '各來源說法不一');
  need(Object.values(units).every(u => u.loadout?.length || u.no_loadout), 'loadout', '每個單位的武裝');
  if (r.status === 'verified' && missing.length) E(`status 是 verified，但還缺：${missing.map(m => m.label).join('、')}`);
  else if (missing.length) warnings.push(`還沒有的內容（頁面會自動收起對應區塊）：${missing.map(m => m.label).join('、')}`);
  return out();
}

/** Accepts one record, an array, or {weapons:[…], battles:[…]}. */
export function splitBundle(v) {
  const list = Array.isArray(v) ? v : isObj(v) && !v.schema && (v.weapons || v.battles) ? [...(v.weapons || []), ...(v.battles || [])] : [v];
  return {
    weapons: list.filter(r => r?.schema === 'lets-weapon/1'),
    battles: list.filter(r => r?.schema === 'lets-battle/1'),
    unknown: list.filter(r => !['lets-weapon/1', 'lets-battle/1'].includes(r?.schema)),
  };
}
