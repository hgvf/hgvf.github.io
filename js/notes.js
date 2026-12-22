/* notes.js — single source of truth for the Note folder (學習筆記，內文放在 HackMD).
   Used by the SPA (index.html → page-note + its sidebar folder) and by the
   shared report sidebar (partials/sidebar.html via js/sidebar.js).

   ▸ 填連結：把 HackMD 網址貼到 url: '' 的引號裡。留空會顯示「連結待補」，不會變成壞連結。
   ▸ 新增主題：在 TOPICS 複製一整個 { ... } 區塊來改。

     name        — 卡片標題 / 側欄文字（必填）
     url         — HackMD 連結
     icon        — 一個 emoji
     tagline     — 標題下的小字（可留空）
     description — 卡片上的簡介（留空時用 HackMD 開頭第一段代替）
     tags        — 標籤，頁面上方的篩選按鈕會自動產生

   ▸ 章節、筆記數、論文數、更新時間都從 HackMD 自動讀取（js/hackmd.js），筆記要設成公開可讀。
     章節 = H2，筆記 = H2 底下的 H3，論文 = 不重複的 arXiv / DOI / ACL 等連結。 */

import { cachedNote, fetchNote } from './hackmd.js';
import { createNoteMap } from './notemap.js';

export const TOPICS = [
  {
    name: 'Agentic RAG 系統',
    icon: '🤖',
    url: 'https://hackmd.io/@hgvf/rylTiBIb7l',
    tagline: '',
    description: '',
    tags: ['RAG', 'Agent', 'LLM'],
  },
  {
    name: 'Medical AI',
    icon: '🩺',
    url: '',
    tagline: '',
    description: '',
    tags: ['Medical'],
  },
];

const esc = s => String(s ?? '').replace(/[&<>"']/g, c =>
  ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

const ICON_NOTE = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="8" y1="13" x2="16" y2="13"/><line x1="8" y1="17" x2="13" y2="17"/></svg>';
const ICON_EXTERNAL = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/></svg>';

/** Fill the sidebar folder with one link per topic. A topic without a url yet
    leads to the Note page; the SPA passes `openPage` to switch without a reload. */
export function renderNoteNav(container, base = '', openPage) {
  if (!container) return;
  container.innerHTML = TOPICS.map(t => `
    <a class="nav-item" ${t.url
      ? `href="${esc(t.url)}" target="_blank" rel="noopener"`
      : `href="${esc(base)}index.html#note" data-pending`}>
      <span class="nav-icon">${ICON_NOTE}</span>
      ${esc(t.name)}
    </a>`).join('');
  if (openPage) container.querySelectorAll('[data-pending]').forEach(a =>
    a.addEventListener('click', e => { e.preventDefault(); openPage(); }));
}

const CHAPTERS_SHOWN = 3;

function agoText(ms) {
  const days = Math.floor((Date.now() - ms) / 86400000);
  if (days < 1) return '今天更新';
  if (days < 30) return `${days} 天前更新`;
  if (days < 365) return `${Math.floor(days / 30)} 個月前更新`;
  return `${Math.floor(days / 365)} 年前更新`;
}

/** The text around the first hit, with the hit marked. */
function snippetHTML(text, q) {
  const at = text.toLowerCase().indexOf(q);
  if (at < 0) return '';
  const from = Math.max(0, at - 18);
  const to = at + q.length + 40;
  return `<span class="nt-snippet">${from ? '…' : ''}${esc(text.slice(from, at))}<mark>${
    esc(text.slice(at, at + q.length))}</mark>${esc(text.slice(at + q.length, to))}${to < text.length ? '…' : ''}</span>`;
}

function cardHTML(t) {
  return `
    <article class="sp-card nt-card${t.url ? ' nt-clickable' : ''}">
      <div class="nt-head">
        <span class="sp-icon" aria-hidden="true">${esc(t.icon || '📝')}</span>
        <span class="sp-head-text">
          ${t.url
            ? `<button type="button" class="sp-name nt-open" aria-haspopup="dialog">${esc(t.name)}</button>`
            : `<span class="sp-name">${esc(t.name)}</span>`}
          ${t.tagline ? `<span class="sp-tagline">${esc(t.tagline)}</span>` : ''}
        </span>
      </div>
      <div class="nt-desc-slot"></div>
      ${t.tags?.length ? `<div class="sp-tags nt-tags">${t.tags.map(g =>
        `<button type="button" class="sp-tag nt-tag" data-tag="${esc(g)}">${esc(g)}</button>`).join('')}</div>` : ''}
      <div class="nt-index"></div>
      <div class="sp-foot nt-foot">
        <button type="button" class="sp-more nt-more" aria-expanded="false" hidden></button>
        ${t.url
          ? `<a class="sp-link" href="${esc(t.url)}" target="_blank" rel="noopener"><span>HackMD</span>${ICON_EXTERNAL}</a>`
          : '<span class="sp-link nt-link-pending">連結待補</span>'}
      </div>
    </article>`;
}

/** Render the Note page: totals, search + tag filter, one card per topic with its
    chapter index. HackMD is only contacted once the page is actually shown. */
export function renderNotePage(container) {
  if (!container) return;
  const tags = [...new Set(TOPICS.flatMap(t => t.tags || []))];
  container.innerHTML = `
    <dl class="nt-stats"></dl>
    <p class="nt-stats-note" role="status" hidden></p>
    <div class="nt-toolbar">
      <input type="search" class="nt-search" placeholder="搜尋主題、章節或內文" aria-label="搜尋筆記">
      <div class="nt-filters" role="group" aria-label="依標籤篩選">
        <button type="button" class="nt-chip" data-tag="">全部</button>
        ${tags.map(g => `<button type="button" class="nt-chip" data-tag="${esc(g)}">${esc(g)}</button>`).join('')}
      </div>
    </div>
    <div class="sp-grid">${TOPICS.map(cardHTML).join('')}</div>
    <p class="sp-empty nt-no-match" role="status" hidden>找不到符合的筆記</p>`;

  const $ = s => container.querySelector(s);
  const search = $('.nt-search');
  // status: none (no url) | loading | ok | failed; note = parsed HackMD content
  const items = [...container.querySelectorAll('.nt-card')].map((card, i) => {
    const topic = TOPICS[i];
    const note = topic.url ? cachedNote(topic.url) : null;
    return { card, topic, note, open: false, status: !topic.url ? 'none' : note ? 'ok' : 'loading' };
  });
  let activeTag = '';

  const renderStats = () => {
    const ok = items.filter(x => x.note);
    const failed = items.filter(x => x.status === 'failed').length;
    const num = f => (ok.length ? f().toLocaleString() : '–');
    const chapters = ok.flatMap(x => x.note.chapters);
    $('.nt-stats').innerHTML = [
      ['主題', TOPICS.length],
      ['章節', num(() => chapters.length)],
      ['筆記', num(() => chapters.reduce((s, c) => s + c.notes.length, 0))],
      ['論文', num(() => new Set(ok.flatMap(x => [...x.note.papers.keys()])).size)],
    ].map(([k, v]) => `<div class="nt-stat"><dt>${k}</dt><dd>${v}</dd></div>`).join('');
    const note = $('.nt-stats-note');
    note.hidden = !failed;
    note.textContent = failed ? `有 ${failed} 個主題讀不到，未計入總計` : '';
  };

  const renderCard = (x, q) => {
    const { card, topic: t, note } = x;
    const desc = t.description || note?.intro;
    card.querySelector('.nt-desc-slot').innerHTML = desc
      ? `<p class="nt-desc">${esc(desc)}</p>` : '<p class="nt-desc-empty">簡介待補</p>';

    const index = card.querySelector('.nt-index');
    const more = card.querySelector('.nt-more');
    more.hidden = true;
    if (!note) {
      index.innerHTML = x.status === 'loading' ? '<p class="nt-state">讀取章節中…</p>'
        : x.status === 'failed' ? '<p class="nt-state">目前讀不到章節，請直接開啟 HackMD</p>' : '';
      return;
    }
    const { chapters } = note;
    const total = chapters.reduce((s, c) => s + c.notes.length, 0);
    const max = Math.max(1, ...chapters.map(c => c.notes.length));
    const hits = q ? chapters.filter(c => c.title.toLowerCase().includes(q) || c.text.toLowerCase().includes(q)) : [];
    const list = hits.length ? hits : x.open ? chapters : chapters.slice(0, CHAPTERS_SHOWN);
    index.innerHTML = `
      <p class="nt-meta">${chapters.length} 章 · ${total} 篇筆記 · ${note.papers.size} 篇論文${
        note.updated ? ` · <time datetime="${new Date(note.updated).toISOString()}" title="${esc(new Date(note.updated).toLocaleString('zh-TW'))}">${agoText(note.updated)}</time>` : ''}</p>
      ${hits.length ? `<p class="nt-state">符合的章節 ${hits.length} 個</p>` : ''}
      ${chapters.length ? `<ol class="nt-chapters">${list.map(c => `
        <li><button type="button" class="nt-ch" data-chapter="${esc(c.slug)}">
          <span class="nt-ch-title">${esc(c.title)}</span>
          <span class="nt-ch-count">${c.notes.length} 筆記 · ${c.papers.size} 論文</span>
          <span class="nt-ch-bar" aria-hidden="true"><i style="width:${c.notes.length / max * 100}%"></i></span>
          ${hits.length ? snippetHTML(c.text, q) : ''}
        </button></li>`).join('')}</ol>` : '<p class="nt-state">這份筆記還沒有 H2 章節</p>'}`;
    if (!hits.length && chapters.length > CHAPTERS_SHOWN) {
      more.hidden = false;
      more.textContent = x.open ? '收合' : `展開其餘 ${chapters.length - CHAPTERS_SHOWN} 章`;
      more.setAttribute('aria-expanded', String(x.open));
    }
  };

  const update = () => {
    const q = search.value.trim().toLowerCase();
    let shown = 0;
    items.forEach(x => {
      const { topic: t, note } = x;
      const texts = [t.name, t.tagline, t.description || note?.intro, ...(t.tags || []),
        ...(note?.chapters.flatMap(c => [c.title, c.text]) || [])];
      const hit = (!activeTag || t.tags?.includes(activeTag))
        && (!q || texts.some(s => String(s ?? '').toLowerCase().includes(q)));
      x.card.hidden = !hit;
      if (hit) { shown++; renderCard(x, q); }
    });
    $('.nt-no-match').hidden = shown > 0;
    container.querySelectorAll('[data-tag]').forEach(b => {
      const on = b.dataset.tag === activeTag;
      b.classList.toggle('active', on);
      b.setAttribute('aria-pressed', String(on));
    });
  };

  items.forEach(x => x.card.querySelector('.nt-more').addEventListener('click', () => {
    x.open = !x.open;
    update();
  }));
  search.addEventListener('input', update);
  container.addEventListener('click', e => {
    const b = e.target.closest('[data-tag]');
    if (!b) return;
    activeTag = b.dataset.tag === activeTag ? '' : b.dataset.tag;
    update();
  });

  const map = createNoteMap();
  const refresh = async x => {
    try {
      x.note = await fetchNote(x.topic.url);
      x.status = 'ok';
    } catch (e) {
      console.warn('note load failed:', x.topic.name, e);
      // Offline: keep showing the cached copy. Gone / private: drop it.
      if (e.gone) x.note = null;
      if (!x.note) x.status = 'failed';
    }
    renderStats();
    update();
    map.refresh(x);
  };
  // Anywhere on the card opens the map, except its own links and buttons.
  items.filter(x => x.topic.url).forEach(x => x.card.addEventListener('click', e => {
    const chapter = e.target.closest('[data-chapter]');
    if (!chapter && !e.target.closest('.nt-open') && e.target.closest('a, button')) return;
    if (!chapter && String(getSelection())) return;      // selecting text, not clicking
    map.open(x, chapter?.dataset.chapter);
    refresh(x);                                          // pick up edits made since
  }));

  const io = new IntersectionObserver(entries => {
    if (!entries.some(e => e.isIntersecting)) return;
    io.disconnect();
    items.filter(x => x.topic.url).forEach(refresh);
  });
  io.observe(container);

  renderStats();
  update();
}
