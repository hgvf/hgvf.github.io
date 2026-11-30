// live.js — 「最新行情」：輸入真實代號，抓最近 N 根日 K（不用題庫），套用策略的影子帳戶
// （完全照規則），看歷史進出場與最新一根的狀態。
//
// 資料：watchlist-worker 的 /chart?ohlc=1（Yahoo v8 chart，還原權值價）。
// 代號索引：config/tickers.json（tools/build_tickers.py 產生）；索引裡找不到時退回
// worker 的 /search（Yahoo 自動完成）。
import { $, $$, esc, fmt, fmtInt, fmtPct, fmtR, sign, toast, MARKET_NAME } from './ui.js';
import { shortName, rulesBlock, fmtMoney } from './describe.js';
import { allStrategies, strategyById } from './strategies.js';
import { ChartView, TOOLS, TOOL_INDS, lineChart, timeOf } from './chart.js';
import { qm } from './glossary.js';
import {
  makeBars, prepare, simulate, accountStats, buyHold, computeIndicators, maxWarmup, normalizeSpec,
  applyRiskLimit, deepClone, INDICATORS, CATEGORIES,
} from '../engine/index.js';

const WORKER_URL = 'https://watchlist-worker.kwtang8618.workers.dev';
const DAYS = [60, 120, 250, 500];
const RISK_OPTS = [[0.005, '0.5%'], [0.01, '1%'], [0.02, '2%'], [0, '照策略']];
const EQUITY = 1000000;
const BOARD = { '.TW': '上市', '.TWO': '上櫃', '.T': '東證', '.KS': 'KOSPI', '.KQ': 'KOSDAQ', '': '' };
const MKT_ORDER = { TW: 0, JP: 1, KR: 2, US: 3 };
const EXIT_TXT = { stop: '停損', trail: '移動停損', target: '停利', time_stop: '時間停損', exit_signal: '賣訊' };

const lsGet = (k, d) => { try { return JSON.parse(localStorage.getItem(k) || 'null') ?? d; } catch { return d; } };
const lsSet = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* ignore */ } };
const getLive = () => ({ presetId: 'donchian-breakout-v1', days: 250, risk: 0.01, ...lsGet('bc.live', {}) });
const setLive = patch => lsSet('bc.live', { ...getLive(), ...patch });

let L = null;                         // 目前畫面的狀態（圖表要在離開時銷毀）
export function stopLive() {
  if (!L) return;
  L.chart?.destroy(); L.eq?.remove();
  L = null;
}

// ── 代號索引 ──
let tickersP = null;
function loadTickers() {
  tickersP ||= fetch('config/tickers.json', { cache: 'no-cache' }).then(r => (r.ok ? r.json() : { t: [] })).catch(() => ({ t: [] }))
    .then(d => (d.t || []).map(([code, name, market, suffix]) => ({ code, name, market, suffix, yahoo: code + suffix })));
  return tickersP;
}

/** 美股：英文代號前綴（不足時再找公司名的字首）；其他市場：只認數字代號前綴。 */
export function searchTickers(list, raw, limit = 12) {
  const q = raw.trim().toUpperCase();
  if (!q) return [];
  const digit = /^\d/.test(q);
  let hits = list.filter(x => (digit ? x.market !== 'US' : x.market === 'US') && x.code.startsWith(q));
  hits.sort((a, b) => (b.code === q) - (a.code === q) || a.code.length - b.code.length || MKT_ORDER[a.market] - MKT_ORDER[b.market] || a.code.localeCompare(b.code));
  if (!digit && hits.length < limit && q.length >= 2) {
    const re = new RegExp(`(^|[\\s&(-])${q.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}`, 'i');
    const seen = new Set(hits.map(x => x.yahoo));
    hits = hits.concat(list.filter(x => x.market === 'US' && !seen.has(x.yahoo) && re.test(x.name)).slice(0, limit - hits.length));
  }
  return hits.slice(0, limit);
}

const SUFFIX_MKT = [['.TWO', 'TW'], ['.TW', 'TW'], ['.KS', 'KR'], ['.KQ', 'KR'], ['.T', 'JP']];
function fromYahoo(symbol, name) {
  for (const [suf, m] of SUFFIX_MKT) if (symbol.endsWith(suf)) return { code: symbol.slice(0, -suf.length), name, market: m, suffix: suf, yahoo: symbol };
  if (symbol.includes('.') || symbol.includes('=') || symbol.startsWith('^')) return null;
  return { code: symbol, name, market: 'US', suffix: '', yahoo: symbol };
}
const remoteCache = new Map();
async function remoteSearch(q) {
  if (remoteCache.has(q)) return remoteCache.get(q);
  const p = fetch(`${WORKER_URL}/search?q=${encodeURIComponent(q)}`).then(r => (r.ok ? r.json() : { quotes: [] }))
    .then(d => (d.quotes || []).map(x => fromYahoo(x.symbol, x.name)).filter(Boolean)).catch(() => []);
  remoteCache.set(q, p);
  return p;
}

// ── 行情 ──
const barCache = new Map();
function rangeFor(nBars) { return nBars <= 230 ? '1y' : nBars <= 480 ? '2y' : nBars <= 1200 ? '5y' : '10y'; }
async function fetchBars(yahoo, nBars) {
  const range = rangeFor(nBars), key = `${yahoo}|${range}`;
  if (barCache.has(key)) return barCache.get(key);
  const r = await fetch(`${WORKER_URL}/chart?symbols=${encodeURIComponent(yahoo)}&range=${range}&interval=1d&ohlc=1`);
  const j = await r.json().catch(() => null);
  if (!r.ok || !j?.ok) throw new Error(`行情抓取失敗${j?.error ? `：${j.error}` : `（HTTP ${r.status}）`}`);
  const e = j.data?.[yahoo];
  if (!e) throw new Error(`查無 ${yahoo} 的行情（代號錯誤、已下市，或資料源暫時沒有回應）`);
  let b = e.bars, approx = false;
  if (!b?.c?.length) {                 // worker 還沒部署 ohlc 版：只有收盤價
    approx = true;
    const c = e.series.map(x => x.close);
    b = { t: e.series.map(x => x.date), o: c, h: c, l: c, c, v: c.map(() => 0) };
  }
  const out = { name: e.name, currency: e.currency, bars: b, approx, fetchedAt: Date.now() };
  barCache.set(key, out);
  return out;
}

// ── 畫面 ──
export async function renderLive(root, arg) {
  stopLive();
  L = {};
  const st = getLive();
  const strategies = allStrategies();
  const groups = [...CATEGORIES.map(c => [c, strategies.filter(s => s.builtin && s.category === c)]),
    ['我的策略', strategies.filter(s => !s.builtin)]].filter(([, l]) => l.length);
  const recent = lsGet('bc.liveRecent', []);
  root.innerHTML = `
  <div class="live">
    <section class="card live-form">
      <h2>最新行情 <span class="sub">輸入代號 → 抓最近 N 根日 K → 照策略規則跑一次，看進出場</span></h2>
      <div class="live-fields">
        <div class="field tk-field"><label class="lbl" for="tk">股票代號</label>
          <div class="tk-box">
            <input id="tk" class="input mono" placeholder="2330、AAPL、7203、005930" autocomplete="off" autocapitalize="characters" spellcheck="false" maxlength="12"
              role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="tkList">
            <ul class="tk-list" id="tkList" role="listbox" hidden></ul>
          </div>
          <div class="sub" id="tkHint">美股輸入英文代號；台股、日股、韓股輸入數字代號</div>
          ${recent.length ? `<div class="tk-recent">${recent.map(x => `<button class="chip chip-xs" data-recent="${esc(x.yahoo)}"><b class="mono">${esc(x.code)}</b> ${esc(x.name)}</button>`).join('')}</div>` : ''}
        </div>
        <div class="field"><span class="lbl">K 棒數（最近 N 個交易日）</span><div class="chips" data-k="days">
          ${DAYS.map(n => `<button class="chip${st.days === n ? ' on' : ''}" data-v="${n}">${n}</button>`).join('')}
        </div></div>
        <div class="field"><span class="lbl">每筆最多賠（1R）${qm('R')}</span><div class="chips" data-k="risk">
          ${RISK_OPTS.map(([v, n]) => `<button class="chip${st.risk === v ? ' on' : ''}" data-v="${v}">${n}</button>`).join('')}
        </div></div>
      </div>
      <div class="field"><span class="lbl">策略</span>
        <div class="pick-groups" data-k="presetId">
          ${groups.map(([g, l]) => `<div class="pick-row"><span class="pick-cat">${esc(g)}</span><div class="chips">
            ${l.map(s => `<button class="chip chip-s${st.presetId === s.id ? ' on' : ''}" data-v="${esc(s.id)}">${esc(shortName(s))}</button>`).join('')}</div></div>`).join('')}
        </div>
      </div>
      <div class="start-row"><button class="btn btn-primary btn-lg" id="bRun">分析 ▶</button></div>
    </section>
    <div id="liveOut"></div>
  </div>`;

  const input = $('#tk', root), list = $('#tkList', root), hint = $('#tkHint', root);
  const tickers = await loadTickers();
  let sel = null, items = [], active = -1, seq = 0;

  const label = x => `${x.code}　${x.name}`;
  const draw = () => {
    list.hidden = !items.length;
    input.setAttribute('aria-expanded', String(!list.hidden));
    list.innerHTML = items.map((x, i) => `<li role="option" class="${i === active ? 'on' : ''}" data-i="${i}" aria-selected="${i === active}">
      <b class="mono">${esc(x.code)}</b><span class="tk-name">${esc(x.name)}</span><span class="tag tk-mkt">${esc(MARKET_NAME[x.market] || x.market)}${BOARD[x.suffix] ? `·${BOARD[x.suffix]}` : ''}</span></li>`).join('');
  };
  const choose = x => {
    sel = x; items = []; active = -1; seq++; draw();
    input.value = label(x);
    hint.textContent = `${MARKET_NAME[x.market]}${BOARD[x.suffix] ? ` ${BOARD[x.suffix]}` : ''} · Yahoo 代號 ${x.yahoo}`;
  };
  const suggest = async () => {
    const q = input.value.trim();
    sel = null;
    if (/[^A-Za-z0-9.\- ]/.test(q)) { items = []; draw(); hint.innerHTML = '<span class="neg">只能輸入代號：美股用英文代號，台股、日股、韓股用數字</span>'; return; }
    hint.textContent = '美股輸入英文代號；台股、日股、韓股輸入數字代號';
    items = searchTickers(tickers, q); active = items.length ? 0 : -1; draw();
    // 索引裡沒有（例如韓股、剛上市）→ 問 worker
    const my = ++seq, Q = q.toUpperCase();
    if (q.length >= (/^\d/.test(q) ? 4 : 1) && items.length < 3) {
      await new Promise(r => setTimeout(r, 250));
      if (my !== seq) return;
      const extra = (await remoteSearch(Q)).filter(x => (/^\d/.test(Q) ? x.market !== 'US' : x.market === 'US') && x.code.toUpperCase().startsWith(Q) && !items.some(y => y.yahoo === x.yahoo));
      if (my !== seq || !extra.length) return;
      items = items.concat(extra).slice(0, 12); if (active < 0) active = 0; draw();
    }
  };
  input.addEventListener('input', suggest);
  input.addEventListener('focus', () => { if (!sel && input.value.trim()) suggest(); else input.select(); });
  input.addEventListener('keydown', e => {
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      if (!items.length) return;
      e.preventDefault();
      active = (active + (e.key === 'ArrowDown' ? 1 : -1) + items.length) % items.length; draw();
      list.children[active]?.scrollIntoView({ block: 'nearest' });
    } else if (e.key === 'Enter') {
      e.preventDefault();
      if (items[active]) { choose(items[active]); run(); } else run();
    } else if (e.key === 'Escape') { items = []; draw(); }
  });
  list.addEventListener('mousedown', e => {
    const li = e.target.closest('[data-i]'); if (!li) return;
    e.preventDefault(); choose(items[+li.dataset.i]); run();
  });
  input.addEventListener('blur', () => setTimeout(() => { items = []; draw(); }, 120));
  $$('[data-recent]', root).forEach(b => b.addEventListener('click', () => {
    const x = recent.find(r => r.yahoo === b.dataset.recent);
    if (x) { choose(x); run(); }
  }));
  $$('[data-k]', root).forEach(g => g.addEventListener('click', e => {
    const b = e.target.closest('[data-v]'); if (!b) return;
    $$('[data-v]', g).forEach(x => x.classList.toggle('on', x === b));
    const k = g.dataset.k, v = b.dataset.v;
    setLive({ [k]: k === 'presetId' ? v : +v });
    if (L?.last) run();                 // 已經有結果：換參數直接重算
  }));
  $('#bRun', root).addEventListener('click', () => run());

  /** 輸入框裡的字 → 代號（沒從清單選的時候） */
  const resolve = async () => {
    if (sel) return sel;
    const q = input.value.trim().split(/\s/)[0].toUpperCase();
    if (!q) return null;
    const exact = tickers.filter(x => x.code === q && (/^\d/.test(q) ? x.market !== 'US' : x.market === 'US'));
    if (exact.length === 1) return exact[0];
    if (exact.length > 1) { items = exact; active = 0; draw(); input.focus(); toast(`${q} 在多個市場都有，請選一個`); return null; }
    const remote = (await remoteSearch(q)).filter(x => x.code.toUpperCase() === q);
    if (remote.length === 1) return remote[0];
    if (!/^\d/.test(q) && /^[A-Z][A-Z0-9.-]{0,9}$/.test(q)) return { code: q, name: q, market: 'US', suffix: '', yahoo: q.replace('.', '-') };
    toast('找不到這個代號，請從下拉清單選擇');
    return null;
  };

  const out = $('#liveOut', root);
  const run = async () => {
    const tk = await resolve();
    if (!tk) return;
    choose(tk);
    const s = getLive();
    const btn = $('#bRun', root); btn.disabled = true;
    out.innerHTML = `<div class="card empty">抓取 ${esc(tk.yahoo)} 最近 ${s.days} 根日 K…</div>`;
    try {
      const spec = deepClone(strategyById(s.presetId));
      delete spec.builtin;
      const warm = maxWarmup(normalizeSpec(spec).indicators) + 5;
      const data = await fetchBars(tk.yahoo, s.days + warm + 30);
      if (!L) return;                                   // 使用者已離開頁面
      lsSet('bc.liveRecent', [{ code: tk.code, name: tk.name, market: tk.market, suffix: tk.suffix, yahoo: tk.yahoo }, ...lsGet('bc.liveRecent', []).filter(r => r.yahoo !== tk.yahoo)].slice(0, 8));
      if (tk.name === tk.code && data.name) tk.name = data.name;
      history.replaceState(null, '', `#/live/${encodeURIComponent(tk.yahoo)}`);
      L.last = { tk, s };
      renderResult(out, tk, spec, s, data, warm);
    } catch (err) {
      console.error(err);
      out.innerHTML = `<div class="card empty">${esc(err.message)}</div>`;
    } finally { btn.disabled = false; }
  };

  if (arg) {
    const y = decodeURIComponent(arg).toUpperCase();
    const hit = tickers.find(x => x.yahoo.toUpperCase() === y) || fromYahoo(y, y);
    if (hit) { choose(hit); run(); }
  }
}

function analyze(spec, s, data, warm, market) {
  const B = data.bars, total = B.c.length;
  const play = Math.min(s.days, total - warm);
  if (play < 20) throw new Error(`資料只有 ${total} 根，扣掉指標暖機 ${warm} 根後不夠分析（至少要 20 根）`);
  const from = Math.max(0, total - play - warm * 2);
  const sl = a => a.slice(from);
  const bars = makeBars({ open: sl(B.o), high: sl(B.h), low: sl(B.l), close: sl(B.c), volume: sl(B.v) });
  const dates = sl(B.t);
  applyRiskLimit(spec, s.risk, EQUITY);
  const ctx = prepare({
    // 最新行情以「1 股」為單位（台股零股、日股單元未滿株都能交易），避免高價股一張都買不起而完全沒有交易。
    bars, spec, market, lotSize: 1,
    playStart: bars.n - play, playEnd: bars.n, initialEquity: EQUITY,
  });
  const run = simulate(ctx, { mode: 'shadow' });
  return { ctx, run, dates, play, stats: accountStats(run, ctx), bh: buyHold(ctx) };
}

function renderResult(out, tk, spec, s, data, warm) {
  L.chart?.destroy(); L.eq?.remove();
  const { ctx, run, dates, play, stats: A, bh } = analyze(spec, s, data, warm, tk.market);
  const ps = ctx.playStart, last = ctx.playEnd - 1, S = ctx.series;
  const lastClose = S.close[last], prevClose = S.close[last - 1];
  const chg = (lastClose / prevClose - 1) * 100;
  const cur = data.currency || '';
  const subInds = ctx.spec.indicators.filter(x => INDICATORS[x.type]?.pane === 'sub');
  const priceInds = ctx.spec.indicators.filter(x => INDICATORS[x.type]?.pane === 'price' && x.type !== 'swing');

  out.innerHTML = `
  <div class="rep live-rep">
    <section class="card w4 live-status">
      <div class="sub">${esc(MARKET_NAME[tk.market] || tk.market)}${BOARD[tk.suffix] ? ` · ${BOARD[tk.suffix]}` : ''} · ${esc(tk.yahoo)}</div>
      <div class="sym">${esc(tk.code)} <span class="sym-name">${esc(tk.name)}</span></div>
      <div class="live-px"><span class="mono">${fmt(lastClose)}</span> <span class="mono ${sign(chg)}">${fmtPct(chg)}</span> <span class="sub">${esc(cur)} · ${esc(dates[last])}</span></div>
      ${statusHTML(ctx, run, dates, cur)}
      <p class="sub live-note">最後一根是 ${esc(dates[last])}；盤中抓到的是即時價，收盤後才確定。${data.approx ? '<br><b class="neg">資料源只回傳收盤價（worker 尚未更新），開高低用收盤價代替，停損 / 停利的觸發會不準。</b>' : ''}<br>僅為策略規則的機械式回測，不是投資建議。</p>
    </section>

    <section class="card w8 chart-card live-chart">
      <div class="chart-head">
        <span class="title">${esc(tk.code)} ${esc(tk.name)}</span>
        <span class="tag">${esc(shortName(spec))}</span>
        <span class="sub">${esc(dates[ps])} → ${esc(dates[last])} · ${play} 根</span>
        <span class="grow"></span>
        <div class="ind-toggles" id="liveToggles">
          ${priceInds.length + subInds.length ? `<span class="tg-lbl">策略</span>
          ${priceInds.map(x => `<button class="on" data-ov="${esc(x.id)}"><i class="dot" data-dot="${esc(x.id)}"></i>${esc(x.id)}</button>`).join('')}
          ${subInds.map(x => `<button data-sub="${esc(x.id)}">${esc(x.id)}</button>`).join('')}
          <span class="tg-sep"></span>` : ''}
          <span class="tg-lbl">指標</span>
          ${Object.entries(TOOLS).map(([k, t]) => (t.pane === 'price' ? `<button data-tool="${k}">${t.label}</button>` : `<button data-sub="tool:${k}">${t.label}</button>`)).join('')}
        </div>
      </div>
      <div class="chart-main" id="liveMain"><div class="legend" id="liveLegend"></div></div>
      <div class="chart-sub" id="liveSub" hidden></div>
    </section>

    <section class="card w4">
      <h2>這段期間照規則做 <span class="sub">起始 ${fmtMoney(EQUITY)}</span></h2>
      <div class="tbl-wrap"><table class="tbl">
        <thead><tr><th></th><th>照規則</th><th>買進持有</th></tr></thead>
        <tbody>
          <tr><td>報酬 %</td><td class="${sign(A.returnPct)}">${fmtPct(A.returnPct)}</td><td class="${sign(bh.returnPct)}">${fmtPct(bh.returnPct)}</td></tr>
          <tr><td>最大回撤 ${qm('maxDD')}</td><td>${fmt(A.maxDDPct)}%</td><td>${fmt(maxDD(bh.equity, ps, last))}%</td></tr>
          <tr><td>交易次數</td><td>${A.trades}</td><td>1</td></tr>
          <tr><td>勝率</td><td>${A.trades ? `${fmt(A.winRate, 0)}%` : '—'}</td><td>—</td></tr>
          <tr><td>總 R ${qm('totalR')}</td><td>${fmtR(A.totalR)}</td><td>—</td></tr>
          <tr><td>期望值 R/筆 ${qm('expectancy')}</td><td>${A.trades ? fmtR(A.expectancyR) : '—'}</td><td>—</td></tr>
        </tbody></table></div>
      <h3>策略規則</h3>
      <div class="live-rules">${rulesBlock(spec, { risk: s.risk, equity: EQUITY })}</div>
    </section>

    <section class="card w8">
      <h2>權益曲線 <span class="sub">照規則（藍）· 買進持有（灰）</span></h2>
      <div class="rep-chart" id="liveEq"></div>
    </section>

    <section class="card">
      <h2>逐筆進出場 <span class="sub">點一下跳到那根</span></h2>
      ${tradesHTML(run, dates, ctx)}
    </section>
  </div>`;

  const tools = computeIndicators(ctx.bars, TOOL_INDS);
  L.chart = new ChartView($('#liveMain'), $('#liveSub'), $('#liveLegend'), { playStart: ps, spec: ctx.spec, tools, dates });
  $$('[data-dot]', out).forEach(d => { d.style.background = L.chart.colors[d.dataset.dot] || 'currentColor'; });
  const pref = lsGet('bc.chartTools', {});
  for (const k of pref.price || []) if (TOOLS[k]) $(`[data-tool="${k}"]`, out)?.classList.toggle('on', L.chart.toggleTool(k));
  if (pref.sub && TOOLS[pref.sub.slice(5)]) { $(`[data-sub="${pref.sub}"]`, out)?.classList.add('on'); L.chart.setSub(pref.sub); }
  $('#liveToggles', out).addEventListener('click', e => {
    const ov = e.target.closest('[data-ov]'), sb = e.target.closest('[data-sub]'), tl = e.target.closest('[data-tool]');
    if (ov) ov.classList.toggle('on', L.chart.toggleOverlay(ov.dataset.ov));
    if (tl) tl.classList.toggle('on', L.chart.toggleTool(tl.dataset.tool));
    if (sb) {
      const on = !sb.classList.contains('on');
      $$('[data-sub]', out).forEach(b => b.classList.remove('on'));
      if (on) sb.classList.add('on');
      L.chart.setSub(on ? sb.dataset.sub : null);
    }
  });
  const startMark = { time: timeOf(ps), position: 'belowBar', color: '#9B7E68', shape: 'square', text: `起點 ${dates[ps]}` };
  L.chart.update({ ctx, t: last, run, hint: 'full', markers: [startMark] });
  L.chart.focus(last, Math.min(play + 10, 260));

  const pts = arr => { const o = []; for (let i = ps; i <= last; i++) if (Number.isFinite(arr[i])) o.push({ x: i, y: (arr[i] / EQUITY - 1) * 100 }); return o; };
  L.eq = lineChart($('#liveEq'), [
    { data: pts(run.equity), color: '#2563EB', title: '照規則' },
    { data: pts(bh.equity), color: '#9B7E68', title: 'B&H', width: 1, style: 1 },
  ], { xLabel: b => dates[b] || '' });

  $$('tr[data-bar]', out).forEach(tr => tr.onclick = () => { L.chart.focus(+tr.dataset.bar + 20, 80); $('#liveMain').scrollIntoView({ behavior: 'smooth', block: 'center' }); });
}

function maxDD(eq, s, e) {
  let peak = -Infinity, m = 0;
  for (let i = s; i <= e; i++) { if (!Number.isFinite(eq[i])) continue; peak = Math.max(peak, eq[i]); m = Math.max(m, (peak - eq[i]) / peak); }
  return m * 100;
}

/** 最新一根收盤後，規則要你做什麼。 */
function statusHTML(ctx, run, dates, cur) {
  const last = ctx.playEnd - 1, adv = run.advice[last] || {}, S = ctx.series;
  const pos = adv.pos;
  const buy = (adv.pendingOrders || []).find(o => o.side === 'buy');
  const sell = (adv.pendingOrders || []).find(o => o.side === 'sell');
  const stopNext = run.stopLine[last];
  const targets = run.targetLines.map(t => t[last]).filter(Number.isFinite);
  const recentSig = run.signals.filter(i => i > last - 5);
  const box = (cls, title, body) => `<div class="live-act ${cls}"><div class="live-act-t">${title}</div>${body}</div>`;
  if (buy || (adv.entrySignal && !pos)) {
    const sg = adv.suggest || {};
    return box('buy', '▲ 最新一根出現買訊', `<dl class="kv">
      <dt>動作</dt><dd>下一個交易日${ctx.spec.fill.mode === 'this_close' ? '（收盤價）' : '開盤'}買進</dd>
      <dt>建議股數</dt><dd>${fmtInt(buy?.qty ?? sg.qty)}</dd>
      <dt>參考價（今收）</dt><dd>${fmt(S.close[last])} ${esc(cur)}</dd>
      <dt>初始停損</dt><dd class="neg">${fmt(sg.stop)}（${fmtPct((sg.stop / S.close[last] - 1) * 100)}）</dd>
    </dl>`);
  }
  if (pos) {
    const tr = run.trades.find(t => t.open);
    const exitMsg = sell ? `<div class="live-warn">⚠ 規則要求下一個交易日${sell.fraction != null && sell.fraction < 0.999 ? `賣出 ${Math.round(sell.fraction * 100)}%` : '全部賣出'}（${esc(EXIT_TXT[adv.exitAll?.reason] || '賣訊')}）</div>` : '';
    return box(sell ? 'sell' : 'hold', sell ? '▼ 持有中・出現賣訊' : '● 持有中', `${exitMsg}<dl class="kv">
      <dt>進場</dt><dd>${esc(dates[tr?.entryBar] || '')} @ ${fmt(tr?.entryPrice)}</dd>
      <dt>股數 / 均價</dt><dd>${fmtInt(pos.size)} / ${fmt(pos.avgPrice)}</dd>
      <dt>未實現</dt><dd class="${sign(pos.unrealizedPnl)}">${fmtR(pos.unrealizedR)}（${fmtPct((S.close[last] / pos.avgPrice - 1) * 100)}）</dd>
      <dt>下一根停損線</dt><dd class="neg">${fmt(stopNext)}</dd>
      ${targets.length ? `<dt>停利線</dt><dd class="pos">${targets.map(x => fmt(x)).join(' / ')}</dd>` : ''}
      <dt>已持有</dt><dd>${pos.barsHeld} 根</dd>
    </dl>`);
  }
  const lastExit = run.trades.filter(t => !t.open).at(-1);
  return box('flat', '○ 空手，等待買訊', `<p class="sub">${recentSig.length ? `近 5 根有買訊（${recentSig.map(i => esc(dates[i])).join('、')}）但已出場或被冷卻期擋下。` : '最近 5 根沒有買訊。'}${lastExit ? `<br>上一筆：${esc(dates[lastExit.exitBar] || '')} ${esc(EXIT_TXT[lastExit.exitReason] || '出場')}，${fmtR(lastExit.R)}` : ''}</p>`);
}

function tradesHTML(run, dates, ctx) {
  if (!run.trades.length) return '<p class="sub">這段期間沒有任何進場訊號。換長一點的 N 或換個策略試試。</p>';
  const rows = run.trades.slice().reverse().map(t => {
    const sells = t.fills.filter(f => f.side === 'sell');
    const sq = sells.reduce((a, f) => a + f.qty, 0);
    const exitPx = sq ? sells.reduce((a, f) => a + f.qty * f.price, 0) / sq : ctx.series.close[t.exitBar];
    const hold = (t.exitBar ?? ctx.playEnd - 1) - t.entryBar + 1;
    return `<tr class="click" data-bar="${t.entryBar}">
      <td>#${t.id}</td><td class="mono">${esc(dates[t.signalBar] || '')}</td><td class="mono">${esc(dates[t.entryBar] || '')}</td><td class="mono">${fmt(t.entryPrice)}</td><td class="mono neg">${fmt(t.initialStop)}</td>
      <td>${t.adds || '—'}</td>
      <td class="mono">${t.open ? '<span class="tag">持有中</span>' : esc(dates[t.exitBar] || '')}</td><td class="mono">${t.open ? fmt(ctx.series.close[t.exitBar]) : fmt(exitPx)}</td>
      <td>${t.open ? '—' : esc(EXIT_TXT[t.exitReason] || t.exitReason || '')}</td><td>${hold}</td>
      <td class="mono ${sign(t.R)}">${fmtR(t.R)}${t.open ? '*' : ''}</td><td class="mono ${sign(t.pnl)}">${fmtPct((exitPx / t.entryPrice - 1) * 100)}</td></tr>`;
  }).join('');
  return `<div class="tbl-wrap"><table class="tbl"><thead><tr><th>批</th><th>訊號日</th><th>進場日</th><th>進場價</th><th>初始停損</th><th>加碼</th><th>出場日</th><th>出場價</th><th>原因</th><th>持有根數</th><th>R</th><th>漲跌</th></tr></thead><tbody>${rows}</tbody></table></div>
  <p class="sub" style="margin-top:6px">* 尚未出場，以最新收盤價計算。成交規則與遊戲相同：訊號在收盤後判斷，${ctx.spec.fill.mode === 'this_close' ? '當根收盤成交' : '下一根開盤成交'}；停損 / 停利盤中觸價即成交。</p>`;
}
