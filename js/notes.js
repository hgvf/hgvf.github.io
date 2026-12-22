/* notes.js — single source of truth for the Note folder (學習筆記，內文放在 HackMD).
   Used by the SPA (index.html → page-note + its sidebar folder) and by the
   shared report sidebar (partials/sidebar.html via js/sidebar.js).

   ▸ 填連結：把 HackMD 網址貼到 url: '' 的引號裡。留空會顯示「連結待補」，不會變成壞連結。
   ▸ 新增主題：在 TOPICS 複製一整個 { ... } 區塊來改。

     name        — 卡片標題 / 側欄文字（必填）
     url         — 主題首頁的 HackMD 連結
     icon        — 一個 emoji
     tagline     — 標題下的小字（可留空）
     description — 卡片上的簡介（可留空，會顯示預留的文字框）
     tags        — 標籤，頁面上方的篩選按鈕會自動產生
     notes       — 主題底下的各篇筆記 { title, url }，沒有就留 [] */

export const TOPICS = [
  {
    name: 'Agentic RAG 系統',
    icon: '🤖',
    url: '',
    tagline: '',
    description: '',
    tags: ['RAG', 'Agent', 'LLM'],
    notes: [
      { title: '筆記標題 1', url: '' },
      { title: '筆記標題 2', url: '' },
      { title: '筆記標題 3', url: '' },
    ],
  },
  {
    name: 'Medical AI',
    icon: '🩺',
    url: '',
    tagline: '',
    description: '',
    tags: ['Medical'],
    notes: [
      { title: '筆記標題 1', url: '' },
      { title: '筆記標題 2', url: '' },
      { title: '筆記標題 3', url: '' },
    ],
  },
];

const esc = s => String(s ?? '').replace(/[&<>"']/g, c =>
  ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

const ICON_NOTE = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="8" y1="13" x2="16" y2="13"/><line x1="8" y1="17" x2="13" y2="17"/></svg>';
const ICON_EXTERNAL = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/></svg>';
const ICON_CHEVRON = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4"><polyline points="6 9 12 15 18 9"/></svg>';

/* ── Read marks (this browser only), keyed by note url ─────────── */
const READ_KEY = 'note-read-v1';
const loadRead = () => {
  try { return new Set(JSON.parse(localStorage.getItem(READ_KEY)) || []); } catch { return new Set(); }
};
const saveRead = set => {
  try { localStorage.setItem(READ_KEY, JSON.stringify([...set])); } catch { /* storage unavailable */ }
};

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

function noteRowHTML(n) {
  if (!n.url) return `
    <li class="nt-row nt-row-pending">
      <span class="nt-check" aria-hidden="true"></span>
      <span class="nt-row-title">${esc(n.title)}</span><span class="nt-pending">連結待補</span>
    </li>`;
  return `
    <li class="nt-row">
      <input type="checkbox" class="nt-check" data-url="${esc(n.url)}" aria-label="已讀：${esc(n.title)}">
      <a class="nt-row-title" href="${esc(n.url)}" target="_blank" rel="noopener">${esc(n.title)}${ICON_EXTERNAL}</a>
    </li>`;
}

function cardHTML(t, i) {
  const notes = t.notes || [];
  return `
    <article class="sp-card nt-card">
      <button type="button" class="sp-head" aria-expanded="false" aria-controls="ntBody${i}">
        <span class="sp-icon" aria-hidden="true">${esc(t.icon || '📝')}</span>
        <span class="sp-head-text">
          <span class="sp-name">${esc(t.name)}</span>
          ${t.tagline ? `<span class="sp-tagline">${esc(t.tagline)}</span>` : ''}
        </span>
        <span class="sp-chevron">${ICON_CHEVRON}</span>
      </button>
      ${t.description
        ? `<p class="sp-desc">${esc(t.description)}</p>`
        : '<p class="nt-desc-empty">簡介待補</p>'}
      ${t.tags?.length ? `<div class="sp-tags nt-tags">${t.tags.map(g =>
        `<button type="button" class="sp-tag nt-tag" data-tag="${esc(g)}">${esc(g)}</button>`).join('')}</div>` : ''}
      <div class="nt-progress" hidden><span class="nt-bar"><i></i></span><span class="nt-progress-text"></span></div>
      <div class="sp-body" id="ntBody${i}"><div class="sp-body-inner">
        ${notes.length ? `<ul class="nt-list">${notes.map(noteRowHTML).join('')}</ul>` : '<p class="nt-none">還沒有筆記</p>'}
      </div></div>
      <div class="sp-foot">
        <button type="button" class="sp-more" data-n="${notes.length}">${notes.length} 篇筆記</button>
        ${t.url
          ? `<a class="sp-link" href="${esc(t.url)}" target="_blank" rel="noopener"><span>HackMD</span>${ICON_EXTERNAL}</a>`
          : '<span class="sp-link nt-link-pending">連結待補</span>'}
      </div>
    </article>`;
}

/** Render the Note page: search + tag filter on top, one expandable card per topic. */
export function renderNotePage(container) {
  if (!container) return;
  const tags = [...new Set(TOPICS.flatMap(t => t.tags || []))];
  container.innerHTML = `
    <div class="nt-toolbar">
      <input type="search" class="nt-search" placeholder="搜尋主題、筆記或標籤" aria-label="搜尋筆記">
      <div class="nt-filters" role="group" aria-label="依標籤篩選">
        <button type="button" class="nt-chip" data-tag="">全部</button>
        ${tags.map(g => `<button type="button" class="nt-chip" data-tag="${esc(g)}">${esc(g)}</button>`).join('')}
      </div>
    </div>
    <div class="sp-grid">${TOPICS.map(cardHTML).join('')}</div>
    <p class="sp-empty nt-no-match" role="status" hidden>找不到符合的筆記</p>`;

  const cards = [...container.querySelectorAll('.nt-card')];
  const search = container.querySelector('.nt-search');
  const noMatch = container.querySelector('.nt-no-match');
  const read = loadRead();
  let activeTag = '';

  const setOpen = (card, open) => {
    card.classList.toggle('open', open);
    card.querySelector('.sp-head').setAttribute('aria-expanded', String(open));
    // Collapsed rows are only clipped, so keep them out of the tab order.
    card.querySelector('.sp-body').inert = !open;
    const more = card.querySelector('.sp-more');
    more.textContent = open ? '收合' : `${more.dataset.n} 篇筆記`;
  };

  const syncProgress = card => {
    const boxes = [...card.querySelectorAll('input.nt-check')];
    boxes.forEach(b => { b.checked = read.has(b.dataset.url); });
    const done = boxes.filter(b => b.checked).length;
    card.querySelector('.nt-progress').hidden = !boxes.length;
    card.querySelector('.nt-bar i').style.width = boxes.length ? `${done / boxes.length * 100}%` : '0';
    card.querySelector('.nt-progress-text').textContent = `已讀 ${done} / ${boxes.length}`;
  };

  const applyFilter = () => {
    const q = search.value.trim().toLowerCase();
    const has = s => String(s ?? '').toLowerCase().includes(q);
    let shown = 0;
    cards.forEach((card, i) => {
      const t = TOPICS[i];
      const noteHit = (t.notes || []).some(n => has(n.title));
      const hit = (!activeTag || t.tags?.includes(activeTag))
        && (!q || noteHit || [t.name, t.tagline, t.description, ...(t.tags || [])].some(has));
      card.hidden = !hit;
      if (hit) shown++;
      if (hit && q && noteHit) setOpen(card, true);   // reveal the matching note
    });
    noMatch.hidden = shown > 0;
    container.querySelectorAll('[data-tag]').forEach(b => {
      const on = b.dataset.tag === activeTag;
      b.classList.toggle('active', on);
      b.setAttribute('aria-pressed', String(on));
    });
  };

  cards.forEach(card => {
    const flip = () => setOpen(card, !card.classList.contains('open'));
    card.querySelector('.sp-head').addEventListener('click', flip);
    card.querySelector('.sp-more').addEventListener('click', flip);
    card.addEventListener('change', e => {
      if (!e.target.matches('input.nt-check')) return;
      read[e.target.checked ? 'add' : 'delete'](e.target.dataset.url);
      saveRead(read);
      syncProgress(card);
    });
    setOpen(card, false);
    syncProgress(card);
  });
  search.addEventListener('input', applyFilter);
  container.addEventListener('click', e => {
    const b = e.target.closest('[data-tag]');
    if (!b) return;
    activeTag = b.dataset.tag === activeTag ? '' : b.dataset.tag;
    applyFilter();
  });
  applyFilter();
}
