// main.js — loads the records, draws the catalog, and starts the detail app.
import { loadWeapons, loadBattleIndex, spec as loadSpec, getJSON, esc, country } from '../js/store.js';
import { validateWeapon, linkedIds } from '../js/validate.js';
import { adapt } from '../js/adapt.js';
import { spin } from './spin.js';
import { artReady, artTag, artFile, shapeOf } from '../js/art.js';
import { openAdd } from '../js/add.js';
import { typeLabel, makerIndex, makerCatalog, withUnknown } from '../js/classify.js';
import { createApp } from './app.js';
import { createSheet } from './sheet.js';
import { createOrg, orgHash } from './org.js';

const $ = i => document.getElementById(i);
const GROUP = { strike: '反艦／對地飛彈', sam: '防空飛彈', airdefense: '防空系統', aam: '空對空飛彈', ballistic: '彈道飛彈與火箭', bomb: '炸彈', atgm: '反裝甲飛彈', infantry: '步兵武器', mine: '地雷與工兵', asw: '反潛武器', drone: '無人機', gun: '艦砲與機砲', artillery: '陸上火砲', ciws: '近迫武器', radar: '雷達', sonar: '聲納', ew: '電子作戰', cms: '戰鬥系統', launcher: '發射器', tube: '魚雷管', engine: '動力', ship: '水面艦', carrier: '航艦', sub: '潛艦', aircraft: '定翼機', heli: '直升機', vehicle: '裝甲車' };

try {
  const [S, map, terms, wish, makers] = await Promise.all([loadSpec(), loadWeapons(), getJSON('data/spec/terms.json'), getJSON('data/spec/backlog.json'), getJSON('data/spec/makers.json'), artReady]);
  const D = adapt(map, S, terms), linked = linkedIds(Object.values(map)), check = Object.fromEntries(Object.values(map).map(r => [r.id, validateWeapon(r, S, { linked })]));
  const MKALL = withUnknown(map, makers.makers), ix = makerIndex(MKALL);
  for (const m of Object.values(MKALL)) { m.country_zh = m.country && country(m.country); for (const p of m.products || []) p.type = typeLabel(p, S); }
  const MK = { all: MKALL, of: makerCatalog(map, ix), split: ix.split };
  const backlog = wish.filter(b => !map[b.id]);
  const pct = id => Math.round(check[id].done / check[id].total * 100);
  const at0 = orgHash(location.hash.slice(1)), fresh = !location.hash, quiz0 = location.hash === '#quiz';   // read now: app.start() rewrites the hash
  let cur = null, fam = 'all', role = '', mk = '', q = '', cc = '', sort = 'cat';

  function specBox(id) {
    const r = map[id], v = check[id], p = pct(id), n = v.missing.length;
    const head = { demo: '展示用資料', draft: '草稿', verified: '規格已查齊' }[r.status];
    return `<div class="sbox"><div class="top"><b>${head}</b><span class="meter"><i class="${p === 100 ? 'ok' : ''}" style="width:${p}%"></i></span><span>${v.done}/${v.total}</span></div>
     ${r.summary ? `<p>${esc(r.summary)}</p>` : ''}${n ? `<details><summary>還缺 ${n} 項規格</summary><div class="miss">${v.missing.map(m => `<span>${esc(m.label)}</span>`).join('')}</div></details>` : ''}
     ${r.todo?.length ? `<p><b>待查證</b> ${r.todo.map(esc).join('；')}</p>` : ''}
     ${r.status === 'verified' ? '' : `<button data-fill="${id}">請 agent 補齊</button>`}</div>`;
  }
  const app = createApp(D, { NAMES: GROUP, EQG: S.equip_groups, ART: id => artTag(`weapons/${id}`, map[id].name.zh), SHAPE: id => shapeOf(id) || (map[id].class && shapeOf(map[id].class)), SPIN: spin, MODEL: (id, f) => artFile('spin/' + (id === 'burke' ? 'burke-' + f : id)) || (map[id].class && artFile('spin/' + map[id].class)), CUT: f => artFile('cutaway/burke-' + f), specBox, MK, onAdd: p => openAdd('weapons', { preset: p }), onShow: () => view('cut'), onOpen: id => { cur = id; sheet(id); document.title = `${map[id].name.zh} · 軍武裝備速查`; document.querySelectorAll('.wc').forEach(b => b.setAttribute('aria-current', String(b.dataset.e === id))); } });

  const sheet = createSheet($('rec'), { map, spec: S, esc, tag: app.tag, flag: app.flag, flagBtn: app.flagBtn, country, mkHtml: app.mkHtml, slotsOf: id => D.E[id].eq.map(s => ({ ...s, items: s.items.map(([i, name, note, src]) => ({ id: i, name, note, src })) })) });

  function cards() {
    const all = Object.values(map), hay = r => [r.name.zh, r.name.en, S.categories[r.category].zh, typeLabel(r, S), r.maker, ...(r.countries || []).map(country), ...(r.aliases || []), ...(r.signature || []).map(s => s.name)].join(' ').toLowerCase();
    const base = all.filter(r => (!cc || r.countries?.includes(cc)) && (!mk || MK.of[mk].some(x => x.id === r.id)) && q.split(/\s+/).every(w => hay(r).includes(w)));
    const g = r => S.categories[r.category].group, order = Object.keys(GROUP);
    const cnt = {}; base.forEach(r => { cnt[g(r)] = (cnt[g(r)] || 0) + 1; });
    $('cats').innerHTML = [['all', '全部', base.length], ...order.filter(k => cnt[k]).map(k => [k, GROUP[k], cnt[k]])].map(([k, l, n]) => `<button data-fam="${k}" aria-pressed="${k === fam}">${l}<small>${n}</small></button>`).join('');
    // second row: 用途／世代 inside the chosen family
    const inFam = base.filter(r => fam === 'all' || g(r) === fam), rc = {}; inFam.forEach(r => { const l = typeLabel(r, S); rc[l] = (rc[l] || 0) + 1; }); if (!rc[role]) role = '';
    $('roles').innerHTML = fam === 'all' || Object.keys(rc).length < 2 ? '' : Object.entries(rc).map(([l, n]) => `<button data-role="${esc(l)}" aria-pressed="${l === role}">${esc(l)}<small>${n}</small></button>`).join('');
    const list = inFam.filter(r => !role || typeLabel(r, S) === role).sort((a, b) => sort === 'yr' ? (a.year ?? 9999) - (b.year ?? 9999) : sort === 'low' ? pct(a.id) - pct(b.id) : order.indexOf(g(a)) - order.indexOf(g(b)) || (a.year ?? 9999) - (b.year ?? 9999));
    $('cn').textContent = `${list.length} 項`;
    $('cards').innerHTML = list.map(r => `<button class="wc" data-e="${r.id}" aria-current="${r.id === cur}"><span class="wpic">${artTag(`weapons/${r.id}`, r.name.zh) || app.pic(r.id, 44, 40)}</span><b>${esc(r.name.zh)}</b><small>${esc(r.name.en)}</small><small>${esc(typeLabel(r, S))}${r.year || r.year_text ? ' · ' + esc(String(r.year ?? r.year_text.text)) : ''}</small>${r.signature?.length ? `<span class="wsig">${r.signature.map(s => `<i>${esc(s.name)}</i>`).join('')}</span>` : ''}<span class="full"><span class="meter"><i class="${pct(r.id) === 100 ? 'ok' : ''}" style="width:${pct(r.id)}%"></i></span>${r.status === 'demo' ? '展示用' : r.status === 'draft' ? '草稿' : '已查齊'}</span></button>`).join('') || '<p>沒有符合的項目，換個篩選試試。</p>';
  }
  const ccs = [...new Set(Object.values(map).flatMap(r => r.countries || []))].sort((a, b) => country(a).localeCompare(country(b), 'zh-Hant'));
  $('cc').innerHTML = '<option value="">所有使用國</option>' + ccs.map(c => `<option value="${c}">${esc(country(c))}</option>`).join('');
  $('cm').innerHTML = '<option value="">所有廠商</option>' + Object.keys(MK.of).sort((a, b) => MK.of[b].length - MK.of[a].length || MKALL[a].en.localeCompare(MKALL[b].en)).map(m => `<option value="${m}">${esc(MKALL[m].en)}（${MK.of[m].length}）</option>`).join('');
  $('cm').addEventListener('change', e => { mk = e.target.value; fam = 'all'; cards(); });
  $('roles').addEventListener('click', e => { const b = e.target.closest('[data-role]'); if (b) { role = b.dataset.role === role ? '' : b.dataset.role; cards(); } });
  const org = createOrg($('vOrg'), { map, spec: S, esc, flag: app.flag, country, cards: app.mkCards, makerIds: r => ix.ids(r.maker), makerName: app.mkName });
  app.setOrg(org);
  const scr = { cat: 0, org: 0, quiz: 0 }; let now = 'cut', quiz = null;
  /** The quiz and the battle list it draws from load the first time somebody opens it. */
  const openQuiz = () => (quiz ??= Promise.all([import('./quiz.js'), loadBattleIndex({ fresh: false }).catch(() => ({}))]).then(([m, b]) => m.createQuiz($('vQuiz'), { map, spec: S, esc, flag: app.flag, flagBtn: app.flagBtn, country, slots: id => D.E[id].eq, art: id => artFile('weapons/' + id), battles: Object.values(b) }))).then(z => z.show());
  /** Switch between the weapon's main view, 目錄, 國家與單位 and 測驗; the lists keep their scroll position. True when this call left a list. */
  const view = (v, top) => {
    const was = now; if (was !== 'cut' && was !== v) scr[was] = scrollY;
    now = v; $('vCat').hidden = v !== 'cat'; $('vOrg').hidden = v !== 'org'; $('vQuiz').hidden = v !== 'quiz'; $('panel').hidden = v === 'quiz'; document.querySelector('.main').classList.toggle('solo', v === 'quiz'); $('vCut').hidden = $('more').hidden = v !== 'cut'; $('flights').hidden = v !== 'cut' || cur !== 'burke'; $('views').querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.view === v)));
    if (v === 'quiz') openQuiz();
    if (v === 'org') history.replaceState(null, '', '#' + org.hash()); else if (v === 'quiz') history.replaceState(null, '', '#quiz'); else if ((was === 'org' || was === 'quiz') && cur) history.replaceState(null, '', '#' + cur);
    if (was !== v || top) scrollTo(0, v === 'cut' || top ? 0 : scr[v]);
    return was !== 'cut' && v === 'cut';
  };
  const goOrg = (c, k) => { org.show(c, k); view('org', true); };
  document.addEventListener('click', e => { const b = e.target.closest('[data-org]'); if (b) { app.leave(); goOrg(b.dataset.org, b.dataset.svc); } });
  addEventListener('hashchange', () => { const h = orgHash(location.hash.slice(1)); if (h) goOrg(...h); else if (location.hash === '#quiz') { app.leave(); view('quiz', true); } });
  $('views').addEventListener('click', e => { const b = e.target.closest('[data-view]'); if (b) view(b.dataset.view); });
  $('cats').addEventListener('click', e => { const b = e.target.closest('[data-fam]'); if (b) { fam = b.dataset.fam; role = ''; cards(); } });
  $('cq').addEventListener('input', e => { q = e.target.value.trim().toLowerCase(); fam = 'all'; cards(); });
  $('cc').addEventListener('change', e => { cc = e.target.value; fam = 'all'; cards(); });
  $('cs').addEventListener('change', e => { sort = e.target.value; cards(); });
  $('add').addEventListener('click', () => openAdd('weapons'));
  $('panel').addEventListener('click', e => { const b = e.target.closest('[data-fill]'); if (b) openAdd('weapons', { record: map[b.dataset.fill] }); });
  if (location.hash === '#add') openAdd('weapons');
  $('todo').innerHTML = backlog.length ? `<h2 style="margin-top:20px">待補條目</h2><div class="cards">${backlog.map((b, i) => `<button class="wc" data-back="${i}"><span class="wpic">${app.ico(S.categories[b.category].icon, 28)}</span><b>${esc(b.zh)}</b><small>${esc(b.en)}</small><span class="full">請 agent 新增</span></button>`).join('')}</div>` : '';
  $('todo').addEventListener('click', e => { const b = e.target.closest('[data-back]'); if (b) openAdd('weapons', { preset: backlog[+b.dataset.back] }); });
  let saved = {}; try { saved = JSON.parse(localStorage.getItem('lets-weapons') || '{}'); } catch { /* first visit */ }
  app.start(saved);
  org.show(...(at0 || saved.org || []));
  if (at0) view('org'); else if (quiz0) view('quiz'); else if (fresh && ['cat', 'org', 'quiz'].includes(saved.view)) view(saved.view);
  addEventListener('pagehide', () => { try { localStorage.setItem('lets-weapons', JSON.stringify({ ...app.snapshot(), view: now, org: org.state() })); } catch { /* storage off */ } });
  cards();
} catch (e) {
  console.error(e);
  $('panel').innerHTML = `<p style="padding:20px">資料讀取失敗，請重新整理。<br><small>${esc(e.message)}</small></p>`;
}
