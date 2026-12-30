// org.js — 「國家與單位」: pick a country, then a service, then its equipment by kind.
import { orgIndex, groupItems, serviceName, homeService } from '../js/orgs.js';

/** ctx: { map, spec, esc, flag, country, cards(items) → html, makerIds(record) → ids, makerName(id) } */
export function createOrg(root, ctx) {
  const { map, spec, esc, flag, country, cards } = ctx, B = spec.branches;
  const REG = Object.fromEntries(Object.entries(B.regions).flatMap(([z, l]) => l.split(' ').map(c => [c, z])));
  let ix, list;
  const reindex = () => { ix = orgIndex(map, spec); list = Object.keys(ix).sort((a, b) => ix[b].ids.length - ix[a].ids.length || country(a).localeCompare(country(b), 'zh-Hant')); };
  reindex();
  let c = '', k = '', q = '', reg = '';

  const name = (c, k) => { const n = serviceName(spec, c, k); return country(c) + n; };
  const svcChips = (c, k, all) => `<div class="chips osvc" role="group" aria-label="單位">${all ? `<button data-org="${c}" aria-pressed="${!k}">全部<small>${ix[c].ids.length}</small></button>` : ''}${Object.entries(ix[c].svc).map(([s, l]) => `<button data-org="${c}" data-svc="${s}" aria-pressed="${s === k}">${esc(serviceName(spec, c, s))}<small>${l.length}</small></button>`).join('')}</div>`;
  /** Equipment of one service (or of the whole country) under short headings. `mark` = ids to show first with a badge. */
  const sections = (c, k, mark, badge) => groupItems(k ? ix[c].svc[k] || [] : ix[c].ids, map, spec).map(([label, ids]) => {
    const l = mark ? [...ids.filter(i => mark.has(i)), ...ids.filter(i => !mark.has(i))] : ids;
    return `<section class="osec"><h4>${esc(label)}<small>${ids.length}</small></h4>${cards(l.map(id => ({ id, main: true, badge: mark?.has(id) ? badge : '' })))}</section>`;
  }).join('');

  function home() {
    const w = q.split(/\s+/).filter(Boolean), hay = c => [country(c), c, ...Object.keys(ix[c].svc).map(s => name(c, s))].join(' ').toLowerCase();
    const hit = list.filter(c => w.every(x => hay(c).includes(x))), regs = Object.keys(B.regions).filter(z => hit.some(c => REG[c] === z)); if (!regs.includes(reg)) reg = '';
    const show = hit.filter(c => !reg || REG[c] === reg);
    root.querySelector('#oreg').innerHTML = [['', '全部', hit.length], ...regs.map(z => [z, z, hit.filter(c => REG[c] === z).length])].map(([v, l, n]) => `<button data-reg="${v}" aria-pressed="${v === reg}">${l}<small>${n}</small></button>`).join('');
    root.querySelector('#ocs').innerHTML = show.map(c => `<button class="oc" data-org="${c}">${flag(c, 22)}<b>${esc(country(c))}</b><i>${ix[c].ids.length}</i><small>${Object.entries(ix[c].svc).map(([s, l]) => `${esc(serviceName(spec, c, s))} ${l.length}`).join('・')}</small></button>`).join('') || '<p>沒有符合的國家，換個字試試。</p>';
  }
  function render() {
    if (!c) {
      root.innerHTML = `<div class="ohd"><h2>國家與單位</h2><p>選一個國家，再看它的陸海空軍各用哪些裝備。</p></div><div class="filters"><div class="chips" id="oreg" role="group" aria-label="地區"></div><div class="frow"><input id="oq" type="search" placeholder="國家或單位，例如 日本、皇家海軍" aria-label="篩選國家或單位" value="${esc(q)}"></div></div><div class="ocs" id="ocs"></div>`;
      return home();
    }
    const n = {}; (k ? ix[c].svc[k] : ix[c].ids).forEach(id => ctx.makerIds(map[id]).filter(m => !m.startsWith('x-')).forEach(m => { n[m] = (n[m] || 0) + 1; }));
    const mk = Object.entries(n).sort((a, b) => b[1] - a[1]).slice(0, 6);
    root.innerHTML = `<div class="ohd"><button class="oback" data-org="">← 所有國家</button><h2>${flag(c, 24)} ${esc(k ? name(c, k) : country(c))}<small>${(k ? ix[c].svc[k] : ix[c].ids).length} 項裝備</small></h2></div>
      ${svcChips(c, k, true)}
      ${mk.length > 1 ? `<div class="mkk omk"><span>主要廠商</span>${mk.map(([m, x]) => `<button class="chipb" data-mk="${m}">${esc(ctx.makerName(m))}<small>${x}</small></button>`).join('')}</div>` : ''}
      ${sections(c, k)}`;
  }
  root.addEventListener('input', e => { if (e.target.id === 'oq') { q = e.target.value.trim().toLowerCase(); home(); } });
  root.addEventListener('click', e => { const b = e.target.closest('[data-reg]'); if (b) { reg = b.dataset.reg; home(); } });
  return {
    reindex, has: (c, k) => !!ix[c] && (!k || !!ix[c].svc[k]), name, svcChips, sections,
    home: (c, from) => homeService(ix, map, spec, c, from), count: (c, k) => ix[c].svc[k].length,
    /** Go to a country (and service); an unknown one falls back to the list. */
    show(nc = '', nk = '') { c = ix[nc] ? nc : ''; k = c && ix[c].svc[nk] ? nk : ''; render(); },
    state: () => [c, k], hash: () => 'org' + (c ? '-' + c + (k ? '-' + k : '') : ''),
  };
}
export const orgHash = h => { const m = /^org(?:-([A-Z]{2})(?:-([a-z]+))?)?$/.exec(h); return m && [m[1] || '', m[2] || '']; };
