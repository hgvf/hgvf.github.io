// quiz.js — 「武器測驗」: picks weapons and turns their records into clues, hardest first. No DOM; the screen is weapons/quiz.js.
import { typeLabel } from './classify.js';
import { WIDE } from './orgs.js';

export const POINTS = [100, 80, 60, 40, 20];   // by how many clue steps were open when the answer was right
export const STEPS = POINTS.length, ROUND = 10;
const MIN_PEERS = 8;                           // a kind with fewer entries would give the answer away in the menu

/** Weapons worth asking about: has a picture, is not one ship of a class, and has enough peers. `level` 'known' keeps the ones people meet in battles. */
export function pool(map, { hasArt, battles = [], scope = '', level = 'known' }) {
  const all = Object.values(map), n = {}, seen = {};
  for (const r of all) n[r.category] = (n[r.category] || 0) + 1;
  for (const b of battles) for (const id of b.weapons || []) seen[id] = (seen[id] || 0) + 1;
  const fame = r => (r.combat?.length || r.fights || 0) + (seen[r.id] || 0) * 3 + Math.min(r.countries.length, 12) / 2 + (r.signature?.length ? 1 : 0);
  const cats = scope ? WIDE.find(([l]) => l === scope)?.[1] || [] : null;
  return all.filter(r => !r.class && n[r.category] >= MIN_PEERS && hasArt(r.id) && (!cats || cats.includes(r.category)) && (level !== 'known' || fame(r) >= 5)).map(r => r.id);
}
export const scopes = (map, opt) => WIDE.map(([l]) => [l, pool(map, { ...opt, scope: l }).length]).filter(([, n]) => n >= ROUND);

/** Ten different weapons; kinds take turns so a big one (surface ships) does not fill the round. Ones asked recently wait. */
export function draw(map, ids, recent = [], n = ROUND, rnd = Math.random) {
  const old = new Set(recent), by = {}; let fresh = ids.filter(id => !old.has(id)); if (fresh.length < n) fresh = ids;
  for (const id of fresh) (by[map[id].category] ??= []).push(id);
  const out = [], take = l => l.splice(Math.floor(rnd() * l.length), 1)[0];
  while (out.length < n && Object.keys(by).length) {
    const cats = shuffle(Object.keys(by), rnd);
    for (const c of cats) { if (out.length === n) break; out.push(take(by[c])); if (!by[c].length) delete by[c]; }
  }
  return shuffle(out, rnd);
}
export const shuffle = (l, rnd = Math.random) => { const a = [...l]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

// ── hiding the name ──
const PLAIN = new Set('class type improved modified group batch missile missiles tank tanks main battle infantry fighting vehicle fighter aircraft carrier frigate destroyer submarine cruiser corvette patrol boat boats ship vessel attack fast radar sonar naval cannon rifle machine assault helicopter torpedo system light heavy medium self propelled self-propelled howitzer launcher rocket bomb guided anti air defense defence engine turbine mine coast guard trainer transport support armored armoured personnel combat multirole long range short surface strike heavyweight lightweight mortar grenade submachine sniper autocannon automatic minehunter minesweeper minelayer amphibious landing dock replenishment oiler cutter nuclear powered ballistic cruise anti-ship anti-tank air-to-air air-to-surface maritime early warning tanker electronic multipurpose loitering munition reconnaissance family project mark mod series advanced general purpose with from navy army force royal'.split(' '));
const KIND = /(?:級|型|式|號|改|族|系列|家族|計畫|專案|飛彈|導彈|巡防艦|驅逐艦|護衛艦|巡洋艦|戰鬥艦|戰艦|航空母艦|航艦|潛艦|潛艇|快艇|砲艇|巡邏艦|巡邏艇|巡邏機|補給艦|登陸艦|獵雷艦|掃雷艦|佈雷艦|救難艦|偵察艦|巡視船|戰鬥機|攻擊機|轟炸機|運輸機|教練機|預警機|加油機|偵察機|攔截機|直升機|無人機|戰車|裝甲車|裝甲運兵車|步兵戰鬥車|步兵戰車|步槍|自動步槍|狙擊槍|機槍|衝鋒槍|火箭筒|榴彈發射器|榴彈砲|自走砲|加農砲|加榴砲|迫擊砲|機砲|艦砲|火箭砲|雷達|聲納|魚雷|炸彈|水雷|地雷|系統|主力|反艦|防空|反潛|空對空|空對地|對地|巡弋|彈道|洲際|潛射|導引|遊蕩彈藥|攻擊|核動力|多用途|通用|輕型|重型|中型|超音速|自動|自走|輪式|履帶|海上|海軍|艦載|肩射|野戰|中程|短程|長程|遠程|飛彈快艇|飛彈艇)$/;
const re = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

/** Every spelling that would give the weapon away: names, aliases, model numbers and the bare proper name. */
export function secrets(r) {
  const out = new Set(), add = s => { s = s?.trim(); if (s && (/[\u3400-\u9fff]/.test(s) ? s.length >= 2 : s.replace(/[^\p{L}\p{N}]/gu, '').length >= 2)) out.add(s); };
  const latin = s => { for (let w of s.split(/[\s()（）/／,，、・:"“”「」]+/)) {
    w = w.replace(/-class$/i, '').replace(/^[-–.]+|[-–.]+$/g, ''); if (!w || /^\d{1,3}$/.test(w)) continue;
    if (/\d/.test(w)) { if (/\p{L}/u.test(w) && !/^\d+(mm|cm|kg|km|m)$/i.test(w)) { add(w); add(w.match(/^\p{L}+[-. ]?\d+/u)?.[0]); } } else if (w.length >= 4 && !PLAIN.has(w.toLowerCase())) add(w);
  } };
  for (const n of [r.name.zh, r.name.en, ...(r.aliases || [])]) {
    add(n); latin(n.replace(/[\u3400-\u9fff]+/g, ' '));
    for (let w of n.match(/[\u3400-\u9fff·]+/g) || []) { for (let k; (k = w.replace(KIND, '')) !== w;) w = k; if (!/^(?:中國|美國|英國|法國|德國|蘇聯|俄國|俄羅斯|日本|印度|海軍|空軍|陸軍|改良|基本|標準|早期|後期)?$/.test(w)) add(w); }
  }
  return [...out].sort((a, b) => b.length - a.length);
}
const HIDE = '▇▇▇';
/** `text` with every secret blacked out. A space or hyphen inside a model number may be missing or different. */
export function mask(text, words) {
  let s = String(text ?? '');
  for (const w of words) {
    const zh = /[\u3400-\u9fff]/.test(w), body = zh ? re(w) : re(w).replace(/(?:\\?[-–]|\s)+/g, '[-–\\s]?').replace(/(\p{L})(\d)/gu, '$1[-–\\s]?$2');
    s = s.replace(new RegExp(zh ? body : `(?<![\\p{Script=Latin}\\d])${body}(?![a-z]{3})`, 'giu'), HIDE);
  }
  return s.replace(/▇▇▇(?:[-–\s·]*▇▇▇)+/g, HIDE);
}
/** 「F-○○○ ○○」: length and first character only. */
export const shape = name => { let first = true; return [...name].map(c => /[\p{L}\p{N}]/u.test(c) ? first ? (first = false, c) : '○' : c).join(''); };

// ── clues ──
const ARMS = ['strike', 'sam', 'aam', 'atgm', 'missile', 'payload', 'munition', 'bomb', 'gun', 'torpedo', 'asw', 'tube', 'ciws', 'mg', 'launcher', 'ammo'];
const NUM = ['range', 'range_gun', 'base_range_km', 'eff_range_m', 'speed_mach', 'max_speed_kmh', 'speed_ms', 'speed_kn', 'speed_ship_kn', 'speed_sub_kn', 'detect_range_km', 'displacement_full_t', 'displacement_sub_t', 'length_ship_m', 'length_air_m', 'length_m', 'weight_t', 'weight_kg', 'mtow_kg', 'diameter_cm', 'caliber_mm_main', 'caliber_mm', 'warhead_kg', 'rate_of_fire', 'combat_radius_km', 'endurance_h', 'explosive_kg', 'crew', 'built_count'];
const WORDS = ['guidance', 'warhead_type', 'radar_type', 'band', 'cartridge', 'action', 'propulsion', 'drive_type', 'engine_type', 'mobility', 'loader'];

/** Five steps, each a list of { k, t } (or { k, cc } for flags). Step 0 is on screen from the start. */
export function clues(r, spec, { slots = [], country }) {
  const words = secrets(r), M = t => mask(t, words), F = spec.fields, S = r.specs || {};
  const nums = NUM.filter(k => typeof S[k]?.value === 'number').map(k => `${F[k].label} ${S[k].value.toLocaleString('en-US')}${F[k].unit ? ' ' + F[k].unit : ''}`);
  const text = WORDS.filter(k => typeof S[k]?.value === 'string').map(k => `${F[k].label}：${M(S[k].value).split(/[；。]/)[0]}`);
  const arms = [...new Set(ARMS.flatMap(k => slots.find(s => s.key === k)?.items || []).map(x => M(x[1])))].filter(t => t !== HIDE);
  const say = (k, t) => t ? [{ k, t }] : [], some = (l, a, b) => l.slice(a, b).join('、');
  const isPlat = r.kind === 'platform', hasArms = isPlat && arms.length > 1;
  const war = [...(r.combat || [])].sort((a, b) => a.date < b.date ? -1 : 1).map(w => `${w.date.slice(0, 4)} 年 ${M(w.conflict.replace(/^\d{4}(?:[–-]\d{2,4})? ?年? ?/, ''))}`), sig = (r.signature || []).map(s => `${M(s.name)}：${M(s.text)}`);
  const cat = say('種類', spec.categories[r.category].zh);
  return [
    [...cat, ...(hasArms ? say('武裝', some(arms, 0, 5) + (arms.length > 5 ? '…' : '')) : text.length ? say('特性', some(text, 0, 2)) : []), ...(!hasArms ? say('數字', some(nums, 0, 2)) : [])],
    [{ k: '使用國', cc: r.countries }],
    [...say('用途', typeLabel(r, spec)), ...say('服役', r.year ? `${r.year} 年` : r.year_text && M(r.year_text.text)), ...say('數字', hasArms ? some(nums, 0, 4) : some(nums, 2, 6))],
    [...say('獨有設計', sig[0]), ...say('實戰', [...new Set(war)].slice(0, 3).join('、')), ...(sig.length ? [] : say('用法', r.usage?.[0] && M(r.usage[0].text))), ...say('廠商', r.maker && M(r.maker))],
    [...say('簡介', r.summary && M(r.summary)), ...say('名稱', shape(r.name.zh))],
  ];
}

/** Is `guess` the weapon? One ship of the class counts as the class. */
export const right = (map, guess, id) => guess === id || map[guess]?.class === id || map[guess]?.name.zh === map[id].name.zh;
/** What a wrong guess has in common with the answer. */
export function compare(map, spec, guess, id) {
  const a = map[guess], b = map[id];
  return { same: a.role === b.role && typeLabel(a, spec) === typeLabel(b, spec), shared: a.countries.filter(c => b.countries.includes(c)), year: a.year && b.year ? Math.sign(b.year - a.year) : null };
}
/** Wrong options that look plausible: same kind first, then same use, shared users and close years. */
export function options(map, id, n, skip = [], rnd = Math.random) {
  const a = map[id], like = r => (r.role === a.role ? 3 : 0) + (r.countries.some(c => a.countries.includes(c)) ? 2 : 0) + (r.year && a.year && Math.abs(r.year - a.year) <= 10 ? 1.5 : 0) + rnd();
  const l = Object.values(map).filter(r => r.id !== id && r.category === a.category && !r.class && r.name.zh !== a.name.zh && !skip.includes(r.id)).map(r => [like(r), r.id]).sort((x, y) => y[0] - x[0]).slice(0, n * 3).map(x => x[1]);
  return shuffle([id, ...shuffle(l, rnd).slice(0, n - 1)], rnd);
}
