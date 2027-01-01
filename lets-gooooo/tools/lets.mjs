#!/usr/bin/env node
// lets.mjs — data tool for Let's gooooo. No dependencies; needs Node 18+.
//   node lets-gooooo/tools/lets.mjs validate [file.json …]   check files (default: everything in data/)
//   node lets-gooooo/tools/lets.mjs import file.json …       validate, split into data/, rebuild
//   node lets-gooooo/tools/lets.mjs build                    regenerate data/generated/ + skill tables
//   node lets-gooooo/tools/lets.mjs spec <category> [single]  print the specs a category (or one ship) needs
//   node lets-gooooo/tools/lets.mjs gaps [category]          list what each weapon still lacks
//   node lets-gooooo/tools/lets.mjs pull                     copy records added on the site (Firestore) into data/
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { validateWeapon, validateBattle, splitBundle, weaponFields, equipSlots, linkedIds } from '../js/validate.js';
import { makerIndex } from '../js/classify.js';
import { battleSummary, lightWeapon } from '../js/store.js';
import { extendSchedule, twDay } from '../js/daily.js';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const P = (...a) => path.join(ROOT, ...a);
const read = f => JSON.parse(fs.readFileSync(f, 'utf8'));
const write = (f, v) => { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, JSON.stringify(v, null, 1) + '\n'); };
const SPEC = read(P('data/spec/weapon-spec.json'));
const dir = k => fs.readdirSync(P('data', k)).filter(f => f.endsWith('.json')).sort().map(f => ({ file: P('data', k, f), rec: read(P('data', k, f)) }));
const clone = v => JSON.parse(JSON.stringify(v));

function report(name, v) {
  console.log(`${v.errors.length ? '✗' : '✓'} ${name}  ${v.done}/${v.total}${v.level ? ` · ${v.level}` : ''}`);
  v.errors.forEach(e => console.log(`    錯誤：${e}`)); v.warnings.forEach(e => console.log(`    提醒：${e}`));
  return v.errors.length;
}
const known = (extra = []) => new Set([...dir('weapons').map(x => x.rec.id), ...extra.map(w => w.id)]);

function validateAll(files, quiet) {
  let bad = 0; const items = files.length ? files.flatMap(f => { const b = splitBundle(read(f)); b.unknown.forEach(() => { console.log(`✗ ${f}：schema 不認得`); bad++; }); return [...b.weapons, ...b.battles]; })
    : [...dir('weapons'), ...dir('battles')].map(({ file, rec }) => { if (path.basename(file, '.json') !== rec.id) { console.log(`✗ ${file}：檔名要跟 id 一樣`); bad++; } return rec; });
  const W = items.filter(r => r.schema === 'lets-weapon/1'), ids = known(W), linked = linkedIds([...dir('weapons').map(x => x.rec), ...W]);
  for (const r of items) {
    const v = r.schema === 'lets-battle/1' ? validateBattle(r, { knownWeapons: ids }) : validateWeapon(r, SPEC, { known: ids, linked });
    if (files.length && r.status === 'demo') v.errors.push('新增的資料不可以用 demo，請填 draft 或 verified');
    if (!quiet || v.errors.length || v.warnings.length) bad += report(r.id, v);
  }
  if (!files.length) links(items.filter(r => r.schema === 'lets-weapon/1'));
  if (quiet && !bad) console.log(`✓ ${items.length} 筆資料格式正確`);
  return bad;
}

/** Makers the site knows, and links written on both sides (one is enough: the other page is filled in automatically). */
function links(W) {
  const m = Object.fromEntries(W.map(w => [w.id, w])), ix = makerIndex(read(P('data/spec/makers.json')).makers), unk = W.filter(w => w.maker && !ix.ids(w.maker).length);
  if (unk.length) console.log(`    提醒：製造商不在 data/spec/makers.json，廠商頁只會有名字：${unk.map(w => `${w.id}「${w.maker}」`).join('、')}`);
  const carries = (a, id) => Object.entries(a?.equip || {}).some(([k, v]) => k !== 'platform' && Array.isArray(v) && v.some(x => x.id === id));
  for (const w of W) for (const x of Array.isArray(w.equip?.platform) ? w.equip.platform : []) if (x.id && carries(m[x.id], w.id)) console.log(`    提醒：${x.id} 已經寫了搭載 ${w.id}，${w.id} 的搭載平台不用再寫一次`);
}

const ART = /\.(svg|png|webp|jpe?g|gif|avif|mp4|webm|glb|bin)$/i;
function artFiles(d = P('art'), pre = '') {
  return fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? artFiles(path.join(d, e.name), pre + e.name + '/') : ART.test(e.name) ? [pre + e.name] : []);
}
function build() {
  const W = dir('weapons').map(x => x.rec), B = dir('battles').map(x => x.rec), G = f => P('data/generated', f);
  const meta = fs.existsSync(G('meta.json')) ? read(G('meta.json')) : { synced_at: '' };
  write(G('meta.json'), { synced_at: meta.synced_at || '' });
  // what every visitor downloads; one record per line. The full records are read one by one from data/weapons/.
  const linked = linkedIds(W);
  fs.writeFileSync(G('weapon-index.json'), `{"weapons":[\n${W.map(w => JSON.stringify(lightWeapon(w, SPEC, linked))).join(',\n')}\n]}\n`);
  fs.writeFileSync(G('portal.json'), JSON.stringify({ weapons: W.length, countries: new Set(W.flatMap(w => w.countries || [])).size, daily: W.filter(w => w.kpi?.length).map(w => w.id) }) + '\n');
  write(G('weapon-ids.json'), W.map(w => ({ id: w.id, zh: w.name.zh, en: w.name.en, category: w.category, status: w.status, class: w.class })));
  write(G('battles.json'), { battles: B.map(battleSummary).sort((a, b) => a.date.localeCompare(b.date)) });
  const files = {}; for (const f of artFiles().sort()) files[f.replace(ART, '')] ??= f;
  // page layout needs the proportions of the side/top views: read them from the PNG header
  const shapes = {}; for (const [k, f] of Object.entries(files)) if (k.startsWith('shapes/') && f.endsWith('.png')) { const b = fs.readFileSync(P('art', f)); shapes[k.slice(7)] = [b.readUInt32BE(16), b.readUInt32BE(20)]; }
  const by = Object.fromEntries(W.map(w => [w.id, w])), draws = (w, s) => files[`${s}/${w.id}`] || (s === 'spin' && w.class && by[w.class] && files[`spin/${w.class}`]);
  const bare = W.filter(w => w.id !== 'burke').flatMap(w => ['weapons', 'shapes', 'spin'].filter(s => !draws(w, s)).map(s => `${w.id}（${{ weapons: '主圖', shapes: '比較圖', spin: '3D' }[s]}）`));
  if (bare.length) console.log(`    提醒：還沒有畫圖：${bare.join('、')}`);
  write(G('art.json'), { files, shapes, icons: Object.fromEntries(W.map(w => [w.id, w.kind === 'platform' ? w.icon : '*'])) });
  const atlas = read(P('../war-atlas/data/index.json')), A = Array.isArray(atlas) ? atlas : atlas.battles;
  const pools = { battle: B.map(b => ({ id: b.id, md: b.date.slice(5) })), weapon: W.filter(w => w.kpi?.length).map(w => ({ id: w.id })), atlas: A.map(a => ({ id: a.id, md: /^\d{4}-\d\d-\d\d$/.test(a.date?.start || '') ? a.date.start.slice(5) : null })) };
  write(G('daily.json'), extendSchedule(fs.existsSync(G('daily.json')) ? read(G('daily.json')) : null, pools, twDay(), 400));
  skillTables();
  console.log(`已更新 data/generated：武器 ${W.length}、戰例 ${B.length}、圖檔 ${Object.keys(files).length}`);
}
const roles = c => Object.entries(c.roles || {}).map(([k, v]) => `\`${k}\` ${v.zh}${v.gen ? `（另填 \`generation\`：${v.gen.join('、')}）` : ''}${v.add ? '（要多填，見下）' : ''}`).join('、');
const line = x => `- \`${x.key}\` ${x.label}：${x.type === 'number' ? `數字${x.unit ? `，${x.unit}` : ''}` : '文字'}${x.hint ? `。${x.hint}` : ''}${x.from ? `（可由 ${x.from.map(s => `\`equip.${s}\``).join('、')} 帶入）` : ''}`;
const omit = c => Object.entries(c.roles || {}).filter(([, v]) => v.equip_omit || v.omit).map(([r, v]) => `\`${r}\` 免 ${[...(v.equip_omit || []).map(k => SPEC.equip[k].label), ...(v.omit || []).map(k => SPEC.fields[k].label)].join('、')}`).reduce((a, x) => `${a ? a.slice(0, -1) + '；' : '\n\n不用填的：'}${x}。`, '');
const slotLine = f => `- \`equip.${f.key}\` ${f.label}：${f.hint}`;
/** Keeps the spec tables inside the skill in step with weapon-spec.json. */
function skillTables() {
  const f = P('../skills/lets-weapon-json/SKILL.md'); if (!fs.existsSync(f)) return;
  const t = Object.entries(SPEC.categories).map(([k, c]) => `### \`${k}\` ${c.zh}（kind: \`${c.kind}\`）\n\n\`role\` 選一個：${roles(c)}\n\n${weaponFields(SPEC, k).map(line).join('\n')}\n\n搭載（每一格都要填，寫法見「搭載」一節）：\n\n${equipSlots(SPEC, k).map(slotLine).join('\n')}${omit(c)}${Object.entries(c.roles || {}).filter(([, v]) => v.add).map(([r, v]) => `\n\n\`${r}\` ${v.zh}另外要填：\n\n${v.add.map(x => line({ key: x, ...SPEC.fields[x] })).join('\n')}`).join('')}${c.units ? '\n\n還要附 `units` 部隊編制。' : ''}${c.roster ? '\n\n艦級還要附 `ships` 逐艦名冊。' : ''}`).join('\n\n');
  const s = fs.readFileSync(f, 'utf8');
  fs.writeFileSync(f, s.replace(/(<!-- SPEC:BEGIN[^\n]*-->)[\s\S]*(<!-- SPEC:END -->)/, (_, a, b) => `${a}\n\n${t}\n\n${b}`));
}
function put(b) {
  for (const [k, l] of [['weapons', b.weapons], ['battles', b.battles]]) for (const r of l) { write(P('data', k, r.id + '.json'), r); console.log(`寫入 data/${k}/${r.id}.json`); }
}
async function pull() {
  const project = fs.readFileSync(P('../js/config.js'), 'utf8').match(/projectId:\s*"([^"]+)"/)[1];
  const base = process.env.LETS_FIRESTORE || `https://firestore.googleapis.com/v1/projects/${project}/databases/(default)/documents`;
  const got = { weapons: [], battles: [] }; let last = read(P('data/generated/meta.json')).synced_at || '', skipped = false;
  for (const [k, col] of [['weapons', 'lets_weapons'], ['battles', 'lets_battles']]) {
    const have = Object.fromEntries(dir(k).map(x => [x.rec.id, x.rec]));
    let token = '';
    do {
      const res = await fetch(`${base}/${col}?pageSize=100${token && `&pageToken=${encodeURIComponent(token)}`}`);
      if (!res.ok) throw new Error(`${col} 讀取失敗：HTTP ${res.status}（firestore.rules 部署了嗎？）`);
      const j = await res.json(); token = j.nextPageToken || '';
      for (const d of j.documents || []) {
        const at = d.fields?.updated_at?.stringValue || ''; let r;
        try { r = JSON.parse(d.fields.json.stringValue); } catch { console.log(`略過 ${d.name}：JSON 壞了`); skipped = true; continue; }
        const v = k === 'weapons' ? validateWeapon(r, SPEC) : validateBattle(r);
        if (v.errors.length || r.id !== d.name.split('/').pop()) { console.log(`略過 ${col}/${r.id}：`, v.errors.join('；') || 'id 與文件名稱不同'); skipped = true; continue; }
        if (at > last) last = at;
        if (!have[r.id] || Date.parse(r.revision) > Date.parse(have[r.id].revision)) got[k].push(r);
      }
    } while (token);
  }
  put(got);
  // the watermark tells the site which records the repo already has; hold it back if any record was refused
  if (!skipped) write(P('data/generated/meta.json'), { synced_at: last });
  build();
}

let LINKED;
const [cmd, ...args] = process.argv.slice(2);
if (cmd === 'validate') process.exit(validateAll(args, !args.length) ? 1 : 0);
else if (cmd === 'import') {
  if (!args.length) { console.error('要給檔案：lets.mjs import file.json'); process.exit(2); }
  if (validateAll(args)) { console.error('有錯誤，沒有寫入任何檔案。'); process.exit(1); }
  args.forEach(f => put(splitBundle(clone(read(f))))); build();
} else if (cmd === 'build') { if (validateAll([], true)) process.exit(1); build(); }
else if (cmd === 'pull') await pull();
else if (cmd === 'spec') {
  const c = SPEC.categories[args[0]]; if (!c) { console.log(Object.entries(SPEC.categories).map(([k, v]) => `${k}\t${v.zh}`).join('\n')); process.exit(args[0] ? 1 : 0); }
  console.log(`${args[0]} ${c.zh}（kind: ${c.kind}）`); console.log(`- role\t用途分類\t擇一\t${roles(c).replaceAll('`', '')}`); weaponFields(SPEC, args[0], args.includes('single'), args.slice(1).find(x => c.roles?.[x])).forEach(f => console.log(`- ${f.key}\t${f.label}\t${f.unit || f.type}\t${f.hint || ''}`));
  console.log('搭載 equip：'); equipSlots(SPEC, args[0], args.slice(1).find(x => c.roles?.[x])).forEach(f => console.log(`- ${f.key}\t${f.label}\t${f.hint}`));
  console.log('共通：'); for (const k in SPEC.common) console.log(`- ${k}\t${SPEC.common[k]}`);
} else if (cmd === 'gaps') dir('weapons').filter(x => !args[0] || x.rec.category === args[0]).forEach(({ rec }) => { const v = validateWeapon(rec, SPEC, { linked: LINKED ??= linkedIds(dir('weapons').map(x => x.rec)) }); console.log(`${rec.id}\t${rec.status}\t${v.done}/${v.total}\t${v.missing.map(m => m.label).join('、')}`); });
else { console.log(fs.readFileSync(fileURLToPath(import.meta.url), 'utf8').split('\n').slice(1, 8).map(l => l.replace(/^\/\/ ?/, '')).join('\n')); process.exit(2); }
