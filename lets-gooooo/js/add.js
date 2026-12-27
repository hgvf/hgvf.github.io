// add.js — the 新增 dialog shared by 戰例重播 and 武器資料庫.
// Tab 1: a ready-to-copy prompt for an agent. Tab 2: paste its JSON → check → preview / save.
import { spec as loadSpec, getJSON, remote, esc } from './store.js';
import { validateWeapon, validateBattle, splitBundle, weaponFields, equipSlots } from './validate.js';

const RAW = 'https://raw.githubusercontent.com/hgvf/hgvf.github.io/main/skills/';
const SITE = 'https://hgvf.github.io/lets-gooooo/';
const CSS = new URL('../css/add.css', import.meta.url).href;
let auth = { user: null, isAdmin: false }, spec, dlg, tab, kind, focus = null, ready = null;

/** Without a chosen role, says which fields each role adds on top of the common list. */
const roleExtra = (spec, c) => { const l = Object.values(c.roles || {}).filter(v => v.add); return l.length ? `有些用途要多查幾項：${l.map(v => `${v.zh}＋${v.add.map(k => spec.fields[k].label).join('、')}`).join('；')}。\n` : ''; };
export function weaponPrompt(spec, category, name, rec, role) {
  const c = spec.categories[category];
  const miss = rec ? validateWeapon(rec, spec).missing : null;
  return `請幫「Let's gooooo 武器資料庫」${rec ? `補齊「${rec.name.zh}（${rec.name.en}）」` : `新增一筆：${name || '〔填武器名稱與型號〕'}`}。
先讀規格書並照做：${RAW}lets-weapon-json/SKILL.md
（如果你能存取 repo hgvf/hgvf.github.io，改用 skills/lets-gooooo/SKILL.md 的流程直接寫檔。）

分類：${category}（${c.zh}）${role ? `，role 用 "${role}"（${c.roles[role].zh}）` : ''}${rec ? `，id 沿用 "${rec.id}"，原始資料在 ${SITE}data/weapons/${rec.id}.json` : ''}
${role ? '' : roleExtra(spec, c)}role 必填，照實際用途選一個：${Object.entries(c.roles || {}).map(([k, v]) => `${k}＝${v.zh}`).join('、')}。${Object.values(c.roles || {}).some(v => v.gen) ? '戰鬥機另外要填 generation（第幾代）與出處。' : ''}
必須找齊的規格（每一項都要有數值＋出處；真的查不到就填 null 並列出至少 2 個查過的地方，不可以省略或猜；這型本來就不會有的寫 {"na":"理由"}；標「可由 equip 帶入」的，equip 填了就不用再寫）：
${weaponFields(spec, category, rec?.single, role).map(f => `- ${f.key}：${f.label}${f.unit ? `（${f.unit}）` : ''}${f.from ? '（可由 equip 帶入）' : ''}${f.hint ? `　※${f.hint}` : ''}`).join('\n')}
搭載（寫在 equip，每一格都要處理：有裝就列出全部項目，資料庫有的用 id、沒有的用 name；確認沒裝寫 none；查過仍找不到才留 null 並列出查過的地方）：
${equipSlots(spec, category, role).map(f => `- equip.${f.key}：${f.label}　※${f.hint}`).join('\n')}
出處規則：可用 ${spec.source_policy.allowed.join('、')}。不可用 ${[...new Set(Object.values(spec.source_policy.banned))].join('、')}；${[...new Set(Object.values(spec.source_policy.reference_only))].join('、')} 只能參考，不能當出處。
另外要有：${Object.values(spec.common).join('；')}。
branches 寫每個使用國是哪些單位在用，例如 {"JP":["navy"]}，代號：${spec.branches.order.map(k => `${k}＝${spec.branches.zh[k]}`).join('、')}。
${rec ? `目前缺：${miss.map(m => m.label).join('、') || '無'}。原本標 unverified 或 status 是 demo 的數字也要重新查核。\n` : ''}全部處理完 status 才能填 "verified"，否則填 "draft"。
最後只輸出一個 JSON，讓我貼到網站的「新增」。`;
}
export function battlePrompt(name) {
  return `請幫「Let's gooooo 戰例重播」新增一個戰例：${name || '〔填戰例名稱與日期〕'}。
先讀規格書並照做：${RAW}lets-battle-json/SKILL.md
（如果你能存取 repo hgvf/hgvf.github.io，改用 skills/lets-gooooo/SKILL.md 的流程直接寫檔。）
完整範例：${SITE}data/battles/sheffield-1982.json

重點：
- 時間軸、單位航跡、動作、各視角、交戰雙方、戰報、各來源說法不一的地方都要有。
- 用到的每一種武器與平台都要對應武器資料庫的 id（清單：${SITE}data/generated/weapon-ids.json）；沒有的，照武器規格一併新增。
- 位置或時間是推估的要標「示意」，查不到的不要編。
最後只輸出一個 JSON（可以是 {"battles":[…],"weapons":[…]}），讓我貼到網站的「新增」。`;
}

const $ = s => dlg.querySelector(s);
async function copy(btn, text) {
  try { await navigator.clipboard.writeText(text); btn.textContent = '已複製'; }
  catch { const t = $('#ga-prompt'); t.focus(); t.select(); btn.textContent = '請按 Ctrl/⌘ C'; }
  setTimeout(() => { btn.textContent = '複製指令'; }, 1600);
}
function draw() {
  dlg.querySelectorAll('[data-tab]').forEach(b => b.setAttribute('aria-selected', String(b.dataset.tab === tab)));
  $('#ga-agent').hidden = tab !== 'agent'; $('#ga-paste').hidden = tab !== 'paste';
}
function prompt_() {
  const n = $('#ga-name')?.value.trim();
  $('#ga-prompt').value = kind === 'weapons' ? weaponPrompt(spec, focus?.category || $('#ga-cat').value, n, focus, focus?.role || $('#ga-role')?.value) : battlePrompt(n);
}
function roles(v = '') {
  const s = $('#ga-role'); if (!s) return;
  s.innerHTML = '<option value="">讓 agent 判斷</option>' + Object.entries(spec.categories[$('#ga-cat').value].roles || {}).map(([k, x]) => `<option value="${k}">${esc(x.zh)}</option>`).join(''); s.value = v;
}
function login() {
  $('#ga-auth').innerHTML = auth.isAdmin ? `<span>已登入，可以儲存</span>` : auth.user
    ? '<span>這個帳號不在白名單，可以檢查與預覽，不能儲存</span>'
    : '<button type="button" class="ga-b" data-act="login">登入後儲存</button><span>沒登入也能檢查、預覽、下載</span>';
  $('[data-act=save]').disabled = !auth.isAdmin || !ready;
}
async function check() {
  ready = null;
  const raw = $('#ga-json').value.trim().replace(/^```(?:json)?\s*|\s*```$/g, ''), box = $('#ga-out');
  $('[data-act=preview]').hidden = $('[data-act=download]').hidden = true;
  if (!raw) { box.innerHTML = ''; login(); return; }
  let v; try { v = JSON.parse(raw); } catch (e) { box.innerHTML = `<p class="ga-bad">這不是有效的 JSON：${esc(e.message)}</p>`; login(); return; }
  const b = splitBundle(v), ids = new Set((await getJSON('data/generated/weapon-ids.json')).map(w => w.id));
  b.weapons.forEach(w => ids.add(w.id));
  const rows = [...b.weapons.map(r => [r, validateWeapon(r, spec, { known: ids })]), ...b.battles.map(r => [r, validateBattle(r, { knownWeapons: ids })])];
  if (rows.length) for (const [r, x] of rows) if (r.status === 'demo') x.errors.push('新增的資料不可以用 demo，請填 draft 或 verified');
  const bad = b.unknown.length > 0 || !rows.length || rows.some(([, x]) => x.errors.length);
  box.innerHTML = (b.unknown.length ? `<p class="ga-bad">有 ${b.unknown.length} 筆看不懂：schema 要是 lets-weapon/1 或 lets-battle/1</p>` : '') + rows.map(([r, x]) => {
    const pc = x.total ? Math.round(x.done / x.total * 100) : 0;
    return `<section class="ga-rec"><h4>${esc(r.name?.zh || r.title?.zh || r.id || '未命名')} <small>${esc(r.id)}</small><b>${pc}%</b></h4><div class="ga-bar"><i style="width:${pc}%"></i></div>
     ${x.errors.length ? `<ul class="ga-bad">${x.errors.slice(0, 30).map(e => `<li>${esc(e)}</li>`).join('')}</ul>` : '<p class="ga-ok">格式正確，可以儲存</p>'}
     ${x.warnings.length ? `<ul class="ga-warn">${x.warnings.slice(0, 20).map(e => `<li>${esc(e)}</li>`).join('')}</ul>` : ''}</section>`;
  }).join('');
  if (!bad) { ready = b; $('[data-act=preview]').hidden = !b.battles.length; $('[data-act=download]').hidden = false; }
  login();
}
async function act(e) {
  const b = e.target.closest('[data-act],[data-tab]'); if (!b) { if (e.target === dlg) dlg.close(); return; }
  if (b.dataset.tab) { tab = b.dataset.tab; draw(); return; }
  const a = b.dataset.act;
  if (a === 'close') dlg.close();
  if (a === 'copy') copy(b, $('#ga-prompt').value);
  if (a === 'check') check();
  if (a === 'login') { const r = await remote(); if (!r) $('#ga-auth').textContent = '現在連不上登入服務，可以先下載 JSON'; else r.signInGoogle().catch(x => { $('#ga-auth').textContent = '登入沒有完成：' + x.message; }); }
  if (a === 'preview') { sessionStorage.setItem('lets-preview', JSON.stringify(ready.battles[0])); window.open(new URL('../replay/battle.html?preview=1', import.meta.url), '_blank'); }
  if (a === 'download') { const u = URL.createObjectURL(new Blob([JSON.stringify(ready, null, 1)], { type: 'application/json' })); Object.assign(document.createElement('a'), { href: u, download: 'lets-gooooo-new.json' }).click(); setTimeout(() => URL.revokeObjectURL(u), 5000); }
  if (a === 'save' && ready) {
    b.disabled = true; b.textContent = '儲存中…';
    try { await (await remote()).save(ready, auth.user); location.reload(); }
    catch (x) { $('#ga-out').insertAdjacentHTML('afterbegin', `<p class="ga-bad">沒有存進去：${esc(x.message)}</p>`); b.textContent = '儲存'; b.disabled = false; }
  }
}
/** openAdd('weapons' | 'battles', { record }) — record = an existing weapon to complete. */
export async function openAdd(k, { record = null, preset = null, start = 'agent' } = {}) {
  kind = k; focus = record; tab = start; ready = null; spec ??= await loadSpec();
  if (!document.querySelector(`link[href="${CSS}"]`)) await new Promise(ok => { const l = Object.assign(document.createElement('link'), { rel: 'stylesheet', href: CSS, onload: ok, onerror: ok }); document.head.append(l); });
  dlg?.remove(); dlg = document.createElement('dialog'); dlg.className = 'ga'; dlg.setAttribute('aria-label', '新增');
  const what = k === 'weapons' ? '武器' : '戰例';
  dlg.innerHTML = `<div class="ga-in"><header><h3>${record ? '補齊 ' + esc(record.name.zh) : '新增' + what}</h3><button type="button" class="ga-x" data-act="close" aria-label="關閉">✕</button></header>
  <div class="ga-tabs" role="tablist"><button type="button" role="tab" data-tab="agent">1 請 agent 找資料</button><button type="button" role="tab" data-tab="paste">2 貼上 JSON</button></div>
  <div id="ga-agent"><div class="ga-row">${record ? '' : `<label>名稱<input id="ga-name" placeholder="${k === 'weapons' ? 'RIM-116 RAM' : '貝爾格拉諾將軍號擊沉 1982-05-02'}"></label>`}
   ${k === 'weapons' && !record ? `<label>分類<select id="ga-cat">${Object.entries(spec.categories).map(([i, c]) => `<option value="${i}">${c.zh}</option>`).join('')}</select></label><label>用途<select id="ga-role"></select></label>` : ''}</div>
   <textarea id="ga-prompt" readonly rows="14" aria-label="給 agent 的指令"></textarea>
   <footer><button type="button" class="ga-b pri" data-act="copy">複製指令</button><span>貼給任何能上網的 agent，再把它給的 JSON 貼到第 2 步</span></footer></div>
  <div id="ga-paste"><textarea id="ga-json" rows="10" placeholder='{"schema":"lets-${k === 'weapons' ? 'weapon' : 'battle'}/1", …}' aria-label="貼上 JSON"></textarea><div id="ga-out" aria-live="polite"></div>
   <footer><button type="button" class="ga-b" data-act="check">檢查</button><button type="button" class="ga-b" data-act="preview" hidden>預覽</button><button type="button" class="ga-b" data-act="download" hidden>下載</button><button type="button" class="ga-b pri" data-act="save" disabled>儲存</button><span id="ga-auth"></span></footer></div></div>`;
  document.body.append(dlg); dlg.addEventListener('click', act);
  $('#ga-agent').addEventListener('input', e => { if (e.target.id === 'ga-cat') roles(); if (e.target.id !== 'ga-prompt') prompt_(); });
  let h; $('#ga-json').addEventListener('input', () => { clearTimeout(h); h = setTimeout(check, 350); });
  if (preset) { if (preset.zh) $('#ga-name').value = `${preset.zh}（${preset.en}）${preset.date ? '，' + preset.date : ''}${preset.id ? `，id 用 ${preset.id}` : ''}`; if (preset.category) $('#ga-cat').value = preset.category; }
  roles(preset?.role);
  draw(); prompt_(); login(); dlg.showModal();
  remote().then(r => r?.onAuth(a => { auth = a; if (dlg.open) login(); }));
}
