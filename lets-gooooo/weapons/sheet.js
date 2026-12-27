// sheet.js — the full record under the picture: grouped 規格表 (every required field, sourced, not
// found, or still missing) and the ship-by-ship 逐艦名冊. Reads the raw records, not the compact tables.
import { weaponFields, carried } from '../js/validate.js';
import { typeLabel } from '../js/classify.js';

const COLS = [['pennant', '舷號'], ['fleet', '所屬部隊'], ['homeport', '母港'], ['commissioned', '服役'], ['decommissioned', '除役'], ['note', '結局與備註'], ['batch', '批次'], ['builder', '建造'], ['ordered', '下訂'], ['laid_down', '動工'], ['launched', '下水']];
const TONE = { active: 'ok', trials: 'wip', building: 'wip', ordered: 'wip', planned: 'wip', reserve: 'old', decommissioned: 'old', scrapped: 'old', target: 'old', cancelled: 'old', transferred: 'mv', museum: 'mv', sunk: 'hit', lost: 'hit', unknown: 'old' };

export function createSheet(root, { map, spec, esc, tag, flag, flagBtn, country, mkHtml, slotsOf }) {
  let rec = null, cc = '', st = '';
  const n = v => typeof v === 'number' ? v.toLocaleString('en-US') : v;
  // a source key belongs to the record it is written in
  const src = (r, k) => tag(r.sources?.[k] ? `${r.id}:${k}` : 'Q');

  function cell(r, f) {
    const c = r.specs?.[f.key], by = c?.value == null ? carried(f, slotsOf(r.id)) : null;
    if (by) return carry(by);
    if (!c) return `<dd class="no">待補</dd>`;
    if (c.na) return `<dd class="na">不適用<small>${esc(c.na)}</small></dd>`;
    if (c.value == null) return `<dd class="no" title="${esc((c.searched || []).join('、'))}">查不到<small>已查 ${(c.searched || []).length} 處</small></dd>`;
    const u = f.unit ? ` ${f.unit}` : '', main = f.type === 'number' ? n(c.value) + u : c.value;
    const more = [f.type === 'number' ? c.text : '', c.note].filter(Boolean).join('；');
    return `<dd>${esc(main)}${src(r, c.src)}${more ? `<small>${esc(more)}</small>` : ''}</dd>`;
  }
  /** Answered by the 搭載 slots: each item opens its page, one source dot per source. */
  function carry(by) {
    if (by.none) return `<dd>${esc(by.none)}${tag(by.src)}</dd>`;
    const L = by.items.slice(0, 6), g = [];
    for (const x of L) (g.find(y => y[0] === x.src) || (g.push([x.src, []]), g[g.length - 1]))[1].push(x);
    return `<dd>${g.map(([s, xs]) => xs.map(x => (x.id ? `<button class="mkl" data-e="${x.id}">${esc(x.name)}</button>` : esc(x.name)) + (x.note ? `<small class="in">（${esc(x.note)}）</small>` : '')).join('、') + tag(s)).join('、')}${by.items.length > L.length ? `<small>另有 ${by.items.length - L.length} 項，見右側「搭載元件與彈藥」</small>` : ''}</dd>`;
  }
  function specs(r) {
    const need = weaponFields(spec, r.category, r.single, r.role), by = Object.fromEntries(need.map(f => [f.key, f]));
    for (const k in r.specs || {}) if (!by[k] && spec.fields[k]) by[k] = { key: k, ...spec.fields[k] };
    const used = new Set(), blocks = spec.sheet.map(([t, keys]) => [t, keys.filter(k => by[k] && !used.has(k) && used.add(k))]);
    blocks.push(['其他', Object.keys(by).filter(k => !used.has(k))]);
    const facts = (r.facts || []).map(f => `<div><dt>${esc(f[0])}</dt><dd>${esc(f[1])}${src(r, f[2])}</dd></div>`).join('');
    const head = [['分類', esc(typeLabel(r, spec)) + (r.generation?.src ? src(r, r.generation.src) + (r.generation.note ? `<small>${esc(r.generation.note)}</small>` : '') : '')], ['建造／製造', r.maker && mkHtml(r.maker)], ['使用國', esc((r.countries || []).map(country).join('、'))]].filter(x => x[1]).map(([a, b]) => `<div><dt>${a}</dt><dd>${b}</dd></div>`).join('');
    return `<section class="box glass sheet"><h2>規格表</h2><div class="sgrid">` +
      `<div class="sg"><h3>基本</h3><dl>${head}</dl></div>` +
      blocks.filter(b => b[1].length).map(([t, ks]) => `<div class="sg"><h3>${t}</h3><dl>${ks.map(k => `<div><dt>${esc(by[k].label)}</dt>${cell(r, by[k])}</div>`).join('')}</dl></div>`).join('') +
      (facts ? `<div class="sg"><h3>補充</h3><dl>${facts}</dl></div>` : '') + '</div></section>';
  }

  const listOf = r => r.ships?.length ? r : map[r.class]?.ships?.length ? map[r.class] : null;
  function roster(r) {
    const L = listOf(r);
    if (!L) return spec.categories[r.category].roster && !r.single ? `<section class="box glass ros"><h2>逐艦名冊</h2><p class="none">還沒有名冊。按右側「請 agent 補齊」可以取得抓資料的指令。</p></section>` : '';
    const all = L.ships, inCc = s => !cc || s.country === cc || s.to === cc, inSt = s => !st || s.status === st;
    const tally = (f, a) => a.reduce((m, s) => (f(s).forEach(k => { m[k] = (m[k] || 0) + 1; }), m), {});
    const cs = tally(s => [...new Set([s.country, s.to].filter(Boolean))], all), ss = tally(s => [s.status], all.filter(inCc));
    const rows = all.filter(s => inCc(s) && inSt(s)), cols = COLS.filter(([k]) => all.some(s => s[k]));
    const chip = (a, v, on, html) => `<button data-${a}="${v}" aria-pressed="${on}">${html}</button>`;
    return `<section class="box glass ros"><h2>逐艦名冊<small>${esc(L.ships_title || L.name.zh)} · ${all.length} 艘${L.ships_asof ? ` · 查核至 ${esc(L.ships_asof)}` : ''}</small></h2>${L.ships_note ? `<p class="rn">${esc(L.ships_note)}</p>` : ''}` +
      (Object.keys(cs).length > 1 ? `<div class="rf" role="group" aria-label="國家">${chip('rcc', '', !cc, `全部國家<b>${all.length}</b>`)}${Object.entries(cs).map(([k, c]) => chip('rcc', k, k === cc, `${flag(k, 13)} ${esc(country(k))}<b>${c}</b>`)).join('')}</div>` : '') +
      `<div class="rf" role="group" aria-label="狀態">${Object.keys(spec.ship_status).filter(k => ss[k]).map(k => chip('rst', k, k === st, `<i class="dot ${TONE[k]}"></i>${spec.ship_status[k]}<b>${ss[k]}</b>`)).join('')}</div>` +
      `<div class="rt" tabindex="0" role="region" aria-label="逐艦名冊表格"><table><thead><tr><th>艦名</th><th>狀態</th>${cols.map(c => `<th>${c[1]}</th>`).join('')}</tr></thead><tbody>` +
      rows.map(s => {
        const name = `<b>${esc(s.zh || s.name)}</b>${s.zh ? `<small>${esc(s.name)}</small>` : ''}`, me = s.id && s.id === rec.id;
        return `<tr${me ? ' class="me" aria-current="true"' : ''}><th scope="row"><span class="nm">${flagBtn(s.country, 13)}${s.id && map[s.id] && !me ? `<button data-e="${esc(s.id)}">${name}</button>` : `<span>${name}</span>`}</span></th><td><span class="stt"><i class="dot ${TONE[s.status]}"></i>${spec.ship_status[s.status]}</span>${s.to ? `<span class="to">→ ${flagBtn(s.to, 12)}</span>` : ''}</td>` +
          cols.map(([k]) => `<td class="c-${k}">${s[k] ? esc(s[k]) + (k === 'fleet' && s.fleet_src ? src(L, s.fleet_src) : '') : '<span class="dash">—</span>'}${k === cols[cols.length - 1][0] ? src(L, s.src) : ''}</td>`).join('') + '</tr>';
      }).join('') + `</tbody></table></div></section>`;
  }
  /** 部隊編制: who flies, drives or fires it, where, and how many. */
  function units(r) {
    if (!spec.categories[r.category].units) return '';
    const L = r.units || [], cols = [['branch', '軍種'], ['base', '駐地'], ['qty', '數量'], ['period', '期間'], ['note', '備註']].filter(([k]) => L.some(u => u[k] != null && u[k] !== ''));
    if (!L.length) return r.units_note ? `<section class="box glass ros"><h2>部隊編制</h2><p class="rn">${esc(r.units_note)}</p></section>` : `<section class="box glass ros"><h2>部隊編制</h2><p class="none">還沒有編制資料。按右側「請 agent 補齊」可以取得抓資料的指令。</p></section>`;
    return `<section class="box glass ros"><h2>部隊編制<small>${L.length} 個單位${r.units_asof ? ` · 查核至 ${esc(r.units_asof)}` : ''}</small></h2>${r.units_note ? `<p class="rn">${esc(r.units_note)}</p>` : ''}` +
      `<div class="rt" tabindex="0" role="region" aria-label="部隊編制表格"><table><thead><tr><th>單位</th><th>狀態</th>${cols.map(c => `<th>${c[1]}</th>`).join('')}</tr></thead><tbody>` +
      L.map(u => `<tr><th scope="row"><span class="nm">${flagBtn(u.country, 13)}<span><b>${esc(u.zh || u.name)}</b><small>${esc(u.zh ? u.name : country(u.country))}</small></span></span></th><td><span class="stt"><i class="dot ${{ active: 'ok', converting: 'wip', planned: 'wip' }[u.status] || 'old'}"></i>${spec.unit_status[u.status]}</span></td>` +
        cols.map(([k], i) => `<td class="c-${k}">${u[k] != null && u[k] !== '' ? esc(u[k]) : '<span class="dash">—</span>'}${i === cols.length - 1 ? src(r, u.src) : ''}</td>`).join('') + '</tr>').join('') + '</tbody></table></div></section>';
  }
  function draw() { root.innerHTML = rec ? specs(rec) + roster(rec) + units(rec) : ''; }
  root.addEventListener('click', e => {
    const b = e.target.closest('[data-rcc],[data-rst]'); if (!b) return;
    if ('rcc' in b.dataset) { cc = b.dataset.rcc; st = ''; } else st = st === b.dataset.rst ? '' : b.dataset.rst;
    const y = root.querySelector('.rt')?.scrollLeft; root.querySelector('.ros').outerHTML = roster(rec); if (y) root.querySelector('.rt').scrollLeft = y;
  });
  return id => { if (rec?.id !== id) { cc = ''; st = ''; } rec = map[id]; draw(); };
}
