// portal.js — front page: one battle, one weapon and one 戰役地圖集 entry a day, face down until turned over.
import { typeLabel } from './classify.js';
import { getJSON, loadBattleIndex, loadWeapon, spec as loadSpec, esc, country, ROOT } from './store.js';
import { artReady, artTag, artFile } from './art.js';
import { twDay, addDays, pick } from './daily.js';
import { flagLink } from './flags.js';
import { openAdd } from './add.js';

const $ = i => document.getElementById(i), KEY = 'lets-daily', KIND = ['battle', 'weapon', 'atlas'], NAME = { battle: '戰例重播', weapon: '武器資料庫', atlas: '戰役地圖集' };
const store = { get() { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; } }, set(v) { try { localStorage.setItem(KEY, JSON.stringify(v)); } catch { /* private mode */ } } };
const long = d => new Date(d + 'T00:00:00Z').toLocaleDateString('zh-TW', { timeZone: 'UTC', month: 'long', day: 'numeric', weekday: 'short' });
/** Consecutive days, ending today or yesterday, with at least one card turned. */
function streak(seen, today) { let n = 0, d = seen[today]?.length ? today : addDays(today, -1); while (seen[d]?.length) { n++; d = addDays(d, -1); } return n; }

try {
  const [battles, W, S, atlasIx, sched] = await Promise.all([loadBattleIndex({ fresh: false }), getJSON('data/generated/portal.json'), loadSpec(), fetch(ROOT + '../war-atlas/data/index.json', { cache: 'no-cache' }).then(r => r.json()).catch(() => ({ battles: [] })), getJSON('data/generated/daily.json'), artReady]);
  const atlas = Object.fromEntries(atlasIx.battles.map(b => [b.id, b])), pools = { battle: Object.keys(battles), weapon: W.daily, atlas: Object.keys(atlas) };
  const weapons = {};   // full records of the days looked at so far
  let day = twDay(); const first = Object.keys(sched.days).sort()[0];
  const seenOf = d => new Set(store.get()[d] || []);

  const kpi = l => `<div class="kpi">${l.map(([v, t]) => `<span><b>${esc(v)}</b>${esc(t)}</span>`).join('')}</div>`;
  const face = {
    battle(id) { const b = battles[id]; if (!b) return null; const y = +day.slice(0, 4) - +b.date.slice(0, 4); return { href: `replay/battle.html?id=${id}`, go: '播放', title: b.title.zh, sub: `${b.date_label} · ${b.war.zh}`, pic: artTag(`battles/${id}/cover`, b.title.zh) || artTag(`battles/${id}/hit`, b.title.zh) || `<img src="${artFile('icon') || 'art/icon.svg'}" alt="">`, badge: b.date.slice(5) === day.slice(5) ? `${y} 週年` : '', body: `<div class="vs">${Object.values(b.sides).map(s => `<span>${s.countries.map(c => flagLink(c, 13)).join('')} ${esc(s.zh)}</span>`).join('<i>對</i>')}</div><p>${esc(b.result)}</p>${kpi(b.tiles.slice(0, 3).map(t => [t.value, t.label.split(' ')[0]]))}` }; },
    weapon(id) {
      const r = weapons[id]; if (!r) return null; const k = (r.kpi || []).slice(0, 3).map(h => [`${h[1]}${h[2] ? ' ' + h[2] : ''}`, h[0]]);
      return { href: `weapons/index.html#${id}`, go: '看規格', title: r.name.zh, sub: `${r.name.en} · ${typeLabel(r, S)}`, pic: artTag(`weapons/${id}`, r.name.zh) || glyph(r.category), body: `<div class="vs">${(r.countries || []).slice(0, 6).map(x => flagLink(x, 15)).join('')}${r.countries?.length > 6 ? `<i>+${r.countries.length - 6}</i>` : ''}</div>${r.summary ? `<p>${esc(r.summary)}</p>` : ''}${kpi(k)}` };
    },
    atlas(id) { const b = atlas[id]; return b && { href: `../war-atlas/index.html#${id}`, go: '開地圖', title: b.title, sub: b.date?.label || '', pic: `<div class="pinpic"><svg viewBox="0 0 200 100" preserveAspectRatio="xMidYMid slice">${worldBits(b)}</svg></div>`, body: `<div class="vs">${b.sides.map(s => `<span style="color:${/^#[0-9a-f]{3,8}$/i.test(s.color) ? s.color : 'inherit'}">${esc(s.name)}</span>`).join('<i>對</i>')}</div><p>${esc((b.summary || '').slice(0, 96))}…</p>` }; },
  };
  const G = { missile: 'M10 58h118l30-8 22 8-22 8-30-8M40 58L18 36H8l14 22M40 58L18 80H8l14-22M108 58L92 42h-9l9 16M108 58L92 74h-9l9-16', ship: 'M12 62h176l-22 24H34zM52 62V46h72v16M74 46V30h30v16M88 30V12M78 18h20M134 62V52h22v10', aircraft: 'M20 50h110l46-5 8 5-8 5-46-5M104 50L66 16H52l22 34M104 50L66 84H52l22-34M36 50L20 34h-8l8 16M36 50L20 66h-8l8-16', heli: 'M22 20h140M92 20v16M56 58c0-14 16-22 36-22s34 12 34 24-16 18-34 18-36-6-36-20zM126 54h50l8-16M64 88h62', radar: 'M100 88V58M66 88h68M60 20c4 32 36 46 78 34M60 20l40 24M60 20c26-8 66 8 78 34', gun: 'M40 74h64l14-26H64zM114 52l72-26M48 74v14h52V74', sub: 'M12 60c0-12 20-16 50-16h70c32 0 52 6 56 16-4 10-24 16-56 16H62c-30 0-50-4-50-16zM84 44V28h28v16', box: 'M50 24h100v56H50zM50 52h100M75 24v56M100 24v56M125 24v56', vehicle: 'M20 62h150l12 12-18 12H36L18 74zM62 62l12-22h56l12 22M132 48l54-8' };
  const glyph = c => `<svg viewBox="0 0 200 100" class="gl" aria-hidden="true"><path d="${G[{ ship: 'ship', carrier: 'ship', sub: 'sub', aircraft: 'aircraft', drone: 'aircraft', heli: 'heli', radar: 'radar', sonar: 'radar', ew: 'radar', gun: 'gun', ciws: 'gun', launcher: 'box', tube: 'box', engine: 'box', vehicle: 'vehicle', artillery: 'vehicle', infantry: 'gun', cms: 'radar', optic: 'radar', protect: 'box' }[c] || 'missile']}"/></svg>`;
  function worldBits(b) { let s = ''; for (let i = 0; i < 9; i++) s += `<path d="M0 ${i * 13}Q50 ${i * 13 - 9} 100 ${i * 13}T200 ${i * 13}"/>`; const c = b.sides.map(x => /^#[0-9a-f]{3,8}$/i.test(x.color) ? x.color : '#b8562a'); return `${s}<path d="M34 72C64 70 74 56 95 52" class="mv" style="stroke:${c[0]}"/><path d="M168 24C140 28 130 42 107 48" class="mv" style="stroke:${c[1] || '#2c4f7c'}"/><circle cx="101" cy="50" r="6"/>`; }

  async function cards() {
    const ids = pick(sched, day, pools), want = day;
    if (ids[1] && !weapons[ids[1]]) { const r = await loadWeapon(ids[1]).catch(e => console.warn(e)); if (r) weapons[r.id] = r; if (day !== want) return; }
    const seen = seenOf(day), today = twDay();
    $('date').textContent = long(day); $('dayh').textContent = day === today ? '今天的三張' : '這一天的三張';
    $('three').innerHTML = KIND.map((k, i) => { const f = ids[i] && face[k](ids[i]), on = seen.has(k); return !f ? '' : `<article class="fc ${k}${on ? ' on' : ''}"><div class="in"><button class="cover" data-turn="${k}"${on ? ' tabindex="-1" aria-hidden="true"' : ''} aria-label="翻開今天的${NAME[k]}"><span class="dot"></span><b>${NAME[k]}</b><em>翻開</em></button><div class="front"${on ? '' : ' inert'}><div class="pic">${f.pic}${f.badge ? `<span class="badge">${f.badge}</span>` : ''}</div><div class="tx"><small class="k">${NAME[k]}</small><h3>${esc(f.title)}</h3><small>${esc(f.sub)}</small>${f.body}<a class="btn pri" href="${f.href}">${f.go}</a></div></div></div></article>`; }).join('');
    const n = streak(store.get(), today); $('streak').textContent = n > 1 ? `連續 ${n} 天` : ''; document.title = (day === today && seen.size < 3 ? `(${3 - seen.size}) ` : '') + "Let's gooooo";
  }
  $('three').addEventListener('click', e => {
    const b = e.target.closest('[data-turn]'); if (!b) return; const v = store.get(), k = b.dataset.turn; v[day] = [...new Set([...(v[day] || []), k])]; store.set(v);
    const c = b.closest('.fc'), fr = c.querySelector('.front'); c.classList.add('on'); fr.inert = false; b.tabIndex = -1; b.setAttribute('aria-hidden', 'true'); fr.querySelector('a').focus({ preventScroll: true });
    const today = twDay(), left = 3 - (v[day]?.length || 0); document.title = (day === today && left ? `(${left}) ` : '') + "Let's gooooo"; const n = streak(v, today); $('streak').textContent = n > 1 ? `連續 ${n} 天` : '';
  });
  // ---- calendar of past days
  let month = day.slice(0, 7);
  function calendar() {
    const [y, m] = month.split('-').map(Number), lead = new Date(Date.UTC(y, m - 1, 1)).getUTCDay(), n = new Date(Date.UTC(y, m, 0)).getUTCDate(), v = store.get(), today = twDay();
    $('calbox').innerHTML = `<div class="ch"><button class="btn" data-m="-1" aria-label="上個月"${month <= first.slice(0, 7) ? ' disabled' : ''}>‹</button><b>${y} 年 ${m} 月</b><button class="btn" data-m="1" aria-label="下個月"${month >= today.slice(0, 7) ? ' disabled' : ''}>›</button></div><div class="cg">${[...'日一二三四五六'].map(c => `<i>${c}</i>`).join('')}${'<span></span>'.repeat(lead)}${Array.from({ length: n }, (_, i) => { const d = `${month}-${String(i + 1).padStart(2, '0')}`, k = v[d]?.length || 0; return `<button data-day="${d}"${d > today || d < first ? ' disabled' : ''} aria-current="${d === day}" aria-label="${long(d)}，看過 ${k} 張">${i + 1}<small>${[0, 1, 2].map(q => `<u class="${q < k ? 'y' : ''}"></u>`).join('')}</small></button>`; }).join('')}</div>`;
  }
  $('cal').addEventListener('click', () => { const c = $('calbox'); c.hidden = !c.hidden; $('cal').setAttribute('aria-expanded', String(!c.hidden)); if (!c.hidden) calendar(); });
  $('calbox').addEventListener('click', e => { const a = e.target.closest('[data-m]'), d = e.target.closest('[data-day]'); if (a) { const [y, m] = month.split('-').map(Number); month = new Date(Date.UTC(y, m - 1 + +a.dataset.m, 1)).toISOString().slice(0, 7); calendar(); } if (d) { day = d.dataset.day; cards(); calendar(); } });

  const wars = new Set(atlasIx.battles.flatMap(b => b.wars || [])).size, nations = new Set(Object.values(battles).flatMap(b => Object.values(b.sides).flatMap(s => s.countries))).size;
  $('sites').innerHTML = [['battle', 'replay/index.html', '一分鐘一分鐘看一次交戰怎麼發生', [[pools.battle.length, '場戰例'], [nations, '個國家']]], ['weapon', 'weapons/index.html', '規格、同類比較、實戰紀錄與攔截模擬', [[W.weapons, '項裝備'], [W.countries, '個使用國']]], ['atlas', '../war-atlas/index.html', '在地圖上看整場戰役的部隊與戰線', [[pools.atlas.length, '場戰役'], [wars, '場戰爭']]]].map(([k, h, t, n]) => `<a class="site ${k}" href="${h}"><h2>${NAME[k]}</h2><p>${t}</p>${kpi(n)}</a>`).join('');
  document.querySelectorAll('[data-add]').forEach(b => b.addEventListener('click', () => openAdd(b.dataset.add)));
  await cards();
  // a page left open past midnight (Taiwan) moves to the new day by itself
  let last = twDay(); const roll = () => { const t = twDay(); if (t !== last) { if (day === last) day = t; last = t; cards(); } }; setInterval(roll, 60000); document.addEventListener('visibilitychange', () => { if (!document.hidden) roll(); });
  document.body.dataset.ready = '1';
} catch (e) { console.error(e); $('three').innerHTML = `<p>資料讀取失敗，請重新整理。<br><small>${esc(e.message)}</small></p>`; }
