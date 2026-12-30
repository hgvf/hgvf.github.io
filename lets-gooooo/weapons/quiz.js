// quiz.js — the 「測驗」 view: a close-up and a few clues first, more on request, a short list of choices last.
import { pool, scopes, draw, clues, options, compare, right, STEPS, POINTS, ROUND } from '../js/quiz.js';
import { typeLabel } from '../js/classify.js';

const KEY = 'lets-quiz', CHOICES = [0, 0, 0, 6, 3], ZOOM = [.2, .32, .48, .72, 1];   // per step: how many options, how much of the picture
const LEVELS = [['known', '常見的武器', '打過仗、進過戰例或很多國家在用'], ['all', '全部', '冷門的也會出現']];

/** ctx: { map, spec, esc, flag, flagBtn, country, slots(id), art(id) → url, battles, full(id) → promise of the whole record, isFull(id) } */
export function createQuiz(root, ctx) {
  const { map, spec, esc, flag, flagBtn, country, art } = ctx, opt = { hasArt: id => !!art(id), battles: ctx.battles };
  let S = { scope: '', level: 'known', best: {}, seen: [], run: null };
  try { S = { ...S, ...JSON.parse(localStorage.getItem(KEY) || '{}') }; } catch { /* first visit */ }
  if (S.run && !S.run.ids?.every(id => map[id])) S.run = null;
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch { /* storage off */ } };
  const bestKey = () => `${S.scope || '全部'}|${S.level}`, sum = r => r.pts.reduce((a, b) => a + b, 0);
  const norm = s => s.toLowerCase().replace(/[\s\-–·・.／/「」()（）]/g, '');
  let img = null, at = null, raf = 0, sel = '', act = -1, cache = {};

  // ── start and end screens ──
  function home() {
    const sc = [['', pool(map, { ...opt, level: S.level }).length], ...scopes(map, { ...opt, level: S.level })]; if (!sc.some(([l]) => l === S.scope)) S.scope = '';
    const b = S.best[bestKey()];
    root.innerHTML = `<div class="ohd"><h2>武器測驗</h2><p>先看局部圖和幾條線索，猜是哪一種武器。猜不出來再看提示，越早猜中分數越高。</p></div>
      <div class="qzset"><h4>範圍</h4><div class="chips" role="group" aria-label="範圍">${sc.map(([l, n]) => `<button data-qs="${l}" aria-pressed="${l === S.scope}">${l || '全部種類'}<small>${n}</small></button>`).join('')}</div>
      <h4>題目</h4><div class="chips" role="group" aria-label="題目難度">${LEVELS.map(([k, l]) => `<button data-ql="${k}" aria-pressed="${k === S.level}">${l}</button>`).join('')}</div><p class="vs">${LEVELS.find(l => l[0] === S.level)[2]}</p>
      <button class="qzgo" data-qgo>開始，共 ${ROUND} 題</button>${b != null ? `<p class="vs">這個範圍的最高分 ${b}／${ROUND * POINTS[0]}</p>` : ''}</div>`;
  }
  function done() {
    const R = S.run, t = sum(R);
    root.innerHTML = `<div class="ohd"><h2>${t} 分<small>滿分 ${ROUND * POINTS[0]}</small></h2><p>${R.record ? '這個範圍的新紀錄。' : S.best[bestKey()] != null ? `這個範圍的最高分是 ${S.best[bestKey()]}。` : ''}點一列看那件武器的完整資料。</p></div>
      <div class="qzend">${R.ids.map((id, i) => `<button class="qzr" data-e="${id}"><img src="${art(id)}" alt="" loading="lazy"><span><b>${esc(map[id].name.zh)}</b><small>${esc(typeLabel(map[id], spec))}</small></span><i class="${R.pts[i] ? 'ok' : 'no'}">${R.pts[i] ? '+' + R.pts[i] : '沒猜中'}</i></button>`).join('')}</div>
      <div class="qzact"><button class="qzgo" data-qgo>再玩一輪</button><button class="chipb" data-qhome>換範圍</button></div>`;
  }
  function start() {
    const ids = draw(map, pool(map, { ...opt, scope: S.scope, level: S.level }), S.seen);
    S.run = { ids, i: 0, step: 0, miss: [], pts: [], opts: null, over: false, focus: null }; S.seen = [...ids, ...S.seen].slice(0, 80); S.run.ids.forEach(id => ctx.full(id).catch(() => {})); render(); top();
  }

  // ── one question ──
  const cur = () => S.run.ids[S.run.i], C = id => cache[id] ??= clues(map[id], spec, { slots: ctx.slots(id) });
  const row = (c, isNew) => `<div class="${isNew ? 'new' : ''}"><dt>${c.k}</dt><dd>${c.cc ? c.cc.slice(0, 10).map(x => `<span class="qzc">${flag(x, 14)} ${esc(country(x))}</span>`).join('') + (c.cc.length > 10 ? `<span class="qzc">等 ${c.cc.length} 國</span>` : '') : esc(c.t)}</dd></div>`;
  function missRow(g) {
    const c = compare(map, spec, g, cur()), out = [c.same ? '用途相同' : '用途不同', c.shared.length ? `共同使用國：${c.shared.slice(0, 4).map(country).join('、')}${c.shared.length > 4 ? ' 等' : ''}` : '沒有共同使用國'];
    if (c.year != null) out.push(c.year ? `答案${c.year < 0 ? '更早' : '更晚'}服役` : '同一年服役');
    return `<li><b>${esc(map[g].name.zh)}</b>${out.join(' · ')}</li>`;
  }
  function question(fresh) {
    const want = cur();
    if (!ctx.isFull(want)) {   // clues need the whole record, not just its line in the index
      const still = () => S.run && !S.run.end && cur() === want;
      root.innerHTML = '<p class="qzwait" role="status">讀取題目…</p>';
      ctx.full(want).then(() => still() && question(fresh), () => { if (still()) root.innerHTML = '<p class="qzwait" role="alert">題目讀取失敗，請檢查網路。</p><div class="qzact"><button class="qzgo" data-qretry>再試一次</button><button class="chipb" data-qquit>離開</button></div>'; });
      return;
    }
    const R = S.run, id = cur(), r = map[id], cl = C(id), now = POINTS[R.step], last = R.step === STEPS - 1, n = CHOICES[R.step];
    if (n && !R.over) {
      if (!R.opts) R.opts = options(map, id, n, R.miss);
      const wrong = R.opts.filter(o => o !== id && !R.miss.includes(o)); if (R.opts.filter(o => !R.miss.includes(o)).length > n) R.opts = R.opts.filter(o => o === id || wrong.slice(0, n - 1).includes(o));
    }
    root.innerHTML = `<div class="qzhd"><b>第 ${R.i + 1}／${ROUND} 題</b><span class="qzpip" aria-hidden="true">${R.ids.map((_, i) => `<i class="${i < R.pts.length ? R.pts[i] ? 'ok' : 'no' : i === R.i ? 'on' : ''}"></i>`).join('')}</span><span>總分 <b>${sum(R)}</b></span><button class="oback" data-qquit>結束這一輪</button></div>
      <div class="qzb"><div class="qzpic stage"><canvas id="qzcv" role="img" aria-label="${R.over ? esc(r.name.zh) : last ? '這件武器的完整外觀' : '這件武器的局部圖'}"></canvas></div>
      <div class="qzq">${R.over ? result(r) : `<h3>這是什麼武器？<small>現在猜中 ${now} 分</small></h3>`}
        ${R.over ? '' : `<dl class="qzcl">${cl.slice(0, R.step + 1).map((s, i) => s.map(c => row(c, fresh && i === R.step && i > 0)).join('')).join('')}</dl>`}
        ${R.over ? '' : `${R.miss.length ? `<ul class="qzms" aria-label="猜過的">${R.miss.map(missRow).join('')}</ul>` : ''}
        ${n ? `<div class="qzop" role="group" aria-label="選一個答案">${R.opts.map(o => `<button data-qa="${o}"${R.miss.includes(o) ? ' disabled' : ''}>${esc(map[o].name.zh)}</button>`).join('')}</div>`
          : `<form class="qzf" id="qzf"><div class="qzcb"><input id="qzi" role="combobox" aria-expanded="false" aria-controls="qzl" aria-autocomplete="list" aria-label="輸入或挑選武器名稱" autocomplete="off" placeholder="輸入名稱或型號"><button type="button" class="qzdd" data-qdd tabindex="-1" aria-label="打開選單">▾</button><ul id="qzl" role="listbox" aria-label="${esc(spec.categories[r.category].zh)}清單" hidden></ul></div><button class="qzgo" type="submit" id="qzs" disabled>猜這個</button></form>`}
        <button class="qzh" data-qhint>${last ? '放棄，看答案' : `再看提示<small>猜中剩 ${POINTS[R.step + 1]} 分</small>`}</button>`}
      </div></div><p class="qzsr" role="status" id="qzst"></p>`;
    picture(id, fresh);
  }
  function result(r) {
    const R = S.run, p = R.pts[R.i];
    return `<div class="qzres ${p ? 'ok' : 'no'}"><small>${p ? `猜中了，+${p} 分` : '這題沒猜中，答案是'}</small><h3>${esc(r.name.zh)}</h3><p class="en">${esc(r.name.en)} · ${esc(typeLabel(r, spec))}${r.year ? ` · ${r.year} 年` : ''}</p></div>
      <div class="hflags">${r.countries.slice(0, 10).map(c => flagBtn(c, 15)).join('')}</div>${r.summary ? `<p>${esc(r.summary)}</p>` : ''}${(r.signature || []).slice(0, 2).map(s => `<div class="sg1"><b>${esc(s.name)}</b><p>${esc(s.text)}</p></div>`).join('')}
      <div class="qzact"><button class="qzgo" data-qnext>${R.i + 1 < ROUND ? '下一題' : '看成績'}</button><button class="chipb" data-e="${r.id}">看完整資料</button></div>`;
  }
  const say = t => { const e = root.querySelector('#qzst'); if (e) e.textContent = t; };
  const top = () => { const y = root.getBoundingClientRect().top; if (y < 0) scrollTo({ top: scrollY + y - 90 }); };
  function close(points) { const R = S.run; R.pts[R.i] = points; R.over = true; R.step = STEPS - 1; question(true); top(); root.querySelector('[data-qnext]')?.focus({ preventScroll: true }); say(points ? `猜中了，加 ${points} 分` : `沒猜中，答案是${map[cur()].name.zh}`); }
  function guess(g) {
    const R = S.run; if (!g || R.over) return; if (right(map, g, cur())) return close(POINTS[R.step]);
    R.miss.push(g); if (R.step === STEPS - 1) return close(0);
    R.step++; question(true); say(`不是${map[g].name.zh}，多給一條提示`); focusAnswer();
  }
  const focusAnswer = () => { if (matchMedia('(hover:hover)').matches) root.querySelector('#qzi,.qzop button:not(:disabled)')?.focus({ preventScroll: true }); };
  function next() {
    const R = S.run; if (R.i + 1 < ROUND) { Object.assign(R, { i: R.i + 1, step: 0, miss: [], opts: null, over: false, focus: null }); question(true); }
    else { R.end = true; const t = sum(R), k = bestKey(); R.record = t > 0 && t > (S.best[k] ?? 0); if (R.record || S.best[k] == null) S.best[k] = t; done(); }
    save(); top();
  }

  // ── the close-up: a window on the picture that widens with every step ──
  function picture(id, move) {
    const cv = root.querySelector('#qzcv'), R = S.run;
    const go = () => {
      if (cur() !== id || !cv.isConnected) return; const W = img.naturalWidth, H = img.naturalHeight, w = cv.clientWidth, h = cv.clientHeight, d = Math.min(devicePixelRatio || 1, 2); if (!w) return;
      cv.width = Math.round(w * d); cv.height = Math.round(h * d); const asp = w / h, full = Math.max(W, H * asp) * 1.06; R.focus ??= spot(img, ZOOM[0] * full / W, asp);
      const win = s => { const a = ZOOM[s] * full, b = a / asp, c = (v, size, whole) => whole <= size ? whole / 2 : Math.min(whole - size / 2, Math.max(size / 2, v)); return [c(R.focus[0] * W, a, W), c(R.focus[1] * H, b, H), a]; };
      const to = win(R.step), from = move && R.step && at?.id === id ? at.w : to, g = cv.getContext('2d'), t0 = performance.now(), still = from === to || matchMedia('(prefers-reduced-motion:reduce)').matches;
      const paint = v => { const k = cv.width / v[2]; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, cv.width, cv.height); g.imageSmoothingEnabled = v[2] * 1.2 > cv.width; g.drawImage(img, cv.width / 2 - v[0] * k, cv.height / 2 - v[1] * k, W * k, H * k); };
      cancelAnimationFrame(raf); at = { id, w: to }; if (still) return paint(to);
      const tick = t => { const p = Math.min(1, (t - t0) / 450), e = 1 - (1 - p) ** 3; paint(from.map((v, i) => v + (to[i] - v) * e)); if (p < 1) raf = requestAnimationFrame(tick); }; raf = requestAnimationFrame(tick);
    };
    if (img?.dataset.id === id && img.complete) return go();
    img = new Image(); img.dataset.id = id; img.onload = () => { go(); save(); }; img.src = art(id);
  }
  /** Somewhere on the weapon with something to see: solid, and with the most change in colour. */
  function spot(im, frac, asp) {
    const w = 120, h = Math.max(1, Math.round(w * im.naturalHeight / im.naturalWidth)), c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0, w, h);
    const p = g.getImageData(0, 0, w, h).data, bw = Math.max(4, Math.round(frac * w)), bh = Math.min(h, Math.max(4, Math.round(bw / asp))), l = [];
    for (let i = 0; i < 90; i++) {
      const x = Math.floor(Math.random() * (w - bw)), y = Math.floor(Math.random() * (h - bh + 1)); let solid = 0, edge = 0;
      for (let b = y; b < y + bh; b++) for (let a = x; a < x + bw - 1; a++) { const o = (b * w + a) * 4; if (p[o + 3] > 128) { solid++; edge += Math.min(120, Math.abs(p[o] - p[o + 4]) + Math.abs(p[o + 1] - p[o + 5]) + Math.abs(p[o + 2] - p[o + 6])); } }
      const s = solid / (bw * bh); l.push([Math.min(s, .75) * 60 + edge / (bw * bh), (x + bw / 2) / w, (y + bh / 2) / h]);
    }
    l.sort((a, b) => b[0] - a[0]); return l[Math.floor(Math.random() * 6)].slice(1);
  }

  // ── typing or picking an answer ──
  const list = q => { const w = norm(q), cat = map[cur()].category; return Object.values(map).filter(r => r.category === cat && !S.run.miss.includes(r.id) && (!w || [r.name.zh, r.name.en, ...(r.aliases || [])].some(n => norm(n).includes(w)))).sort((a, b) => a.name.zh.localeCompare(b.name.zh, 'zh-Hant')); };
  function menu(open, q = '') {
    const ul = root.querySelector('#qzl'), i = root.querySelector('#qzi'); if (!ul) return; act = -1; i.removeAttribute('aria-activedescendant');
    if (open) { const l = list(q); ul.innerHTML = l.map((r, k) => `<li id="qzo${k}" role="option" aria-selected="false" data-qo="${r.id}"><b>${esc(r.name.zh)}</b><small>${esc(r.name.en)}</small></li>`).join('') || '<li class="none">這一類沒有符合的名稱</li>'; ul.scrollTop = 0; }
    ul.hidden = !open; i.setAttribute('aria-expanded', String(open));
  }
  const choose = id => { sel = id; const i = root.querySelector('#qzi'); i.value = map[id].name.zh; root.querySelector('#qzs').disabled = false; menu(false); i.focus({ preventScroll: true }); };
  root.addEventListener('input', e => { if (e.target.id !== 'qzi') return; menu(true, e.target.value); const v = norm(e.target.value), hit = v && list(e.target.value).filter(r => [r.name.zh, r.name.en, ...(r.aliases || [])].some(n => norm(n) === v)); sel = hit?.length === 1 ? hit[0].id : ''; root.querySelector('#qzs').disabled = !sel; });
  root.addEventListener('focusin', e => { if (e.target.id === 'qzi' && !sel && e.target.value) menu(true, e.target.value); });
  root.addEventListener('focusout', e => { if (e.target.closest('.qzcb') && !e.relatedTarget?.closest?.('.qzcb')) menu(false); });
  root.addEventListener('mousedown', e => { if (e.target.closest('#qzl')) e.preventDefault(); });
  root.addEventListener('keydown', e => {
    if (e.target.id !== 'qzi') return; const ul = root.querySelector('#qzl'), its = () => [...ul.querySelectorAll('[data-qo]')];
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault(); if (ul.hidden) menu(true, sel ? '' : e.target.value); const l = its(); if (!l.length) return; l[act]?.setAttribute('aria-selected', 'false'); act = (act + (e.key === 'ArrowDown' ? 1 : -1) + l.length) % l.length;
      l[act].setAttribute('aria-selected', 'true'); l[act].scrollIntoView({ block: 'nearest' }); e.target.setAttribute('aria-activedescendant', l[act].id);
    } else if (e.key === 'Enter' && !ul.hidden) { const l = its(), o = l[act] || (l.length === 1 && l[0]); if (o) { e.preventDefault(); choose(o.dataset.qo); } } else if (e.key === 'Escape' && !ul.hidden) { e.stopPropagation(); menu(false); }
  });
  root.addEventListener('submit', e => { e.preventDefault(); const g = sel; sel = ''; guess(g); save(); });
  root.addEventListener('click', e => {
    const t = s => e.target.closest(s); let b;
    if ((b = t('[data-qs]'))) { S.scope = b.dataset.qs; home(); save(); } else if ((b = t('[data-ql]'))) { S.level = b.dataset.ql; home(); save(); }
    else if (t('[data-qretry]')) question(false); else if (t('[data-qgo]')) start(); else if (t('[data-qhome]') || t('[data-qquit]')) { S.run = null; sel = ''; home(); save(); }
    else if (t('[data-qdd]')) { const ul = root.querySelector('#qzl'), open = ul.hidden; root.querySelector('#qzi').focus({ preventScroll: true }); menu(open); }
    else if ((b = t('[data-qo]'))) choose(b.dataset.qo); else if ((b = t('[data-qa]'))) guess(b.dataset.qa);
    else if (t('[data-qhint]')) { const R = S.run; sel = ''; if (R.step === STEPS - 1) close(0); else { R.step++; question(true); say('多了一條提示'); focusAnswer(); } }
    else if (t('[data-qnext]')) next(); else return;
    save();
  });
  new ResizeObserver(() => { if (S.run && !S.run.end && root.querySelector('#qzcv')) picture(cur(), false); }).observe(root);
  function render() { sel = ''; if (!S.run) home(); else if (S.run.end) done(); else question(false); }
  return { show: render };
}
