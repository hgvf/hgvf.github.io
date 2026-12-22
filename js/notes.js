/* notes.js — single source of truth for the Note folder (學習筆記，內文放在 HackMD).
   Used by the SPA (index.html → page-note + its sidebar folder) and by the
   shared report sidebar (partials/sidebar.html via js/sidebar.js).

   ▸ 填連結：把 HackMD 網址貼到 url: '' 的引號裡。留空會顯示「連結待補」，不會變成壞連結。
   ▸ 新增主題：在 TOPICS 複製一整個 { ... } 區塊來改。

     name        — 卡片標題 / 側欄文字（必填）
     url         — HackMD 連結
     icon        — 一個 emoji
     tagline     — 標題下的小字（可留空）
     description — 卡片上的簡介（可留空，會顯示預留的文字框）
     tags        — 標籤，頁面上方的篩選按鈕會自動產生 */

export const TOPICS = [
  {
    name: 'Agentic RAG 系統',
    icon: '🤖',
    url: '',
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

function cardHTML(t) {
  return `
    <article class="sp-card nt-card">
      <div class="nt-head">
        <span class="sp-icon" aria-hidden="true">${esc(t.icon || '📝')}</span>
        <span class="sp-head-text">
          <span class="sp-name">${esc(t.name)}</span>
          ${t.tagline ? `<span class="sp-tagline">${esc(t.tagline)}</span>` : ''}
        </span>
      </div>
      ${t.description
        ? `<p class="nt-desc">${esc(t.description)}</p>`
        : '<p class="nt-desc-empty">簡介待補</p>'}
      ${t.tags?.length ? `<div class="sp-tags nt-tags">${t.tags.map(g =>
        `<button type="button" class="sp-tag nt-tag" data-tag="${esc(g)}">${esc(g)}</button>`).join('')}</div>` : ''}
      <div class="sp-foot nt-foot">
        ${t.url
          ? `<a class="sp-link" href="${esc(t.url)}" target="_blank" rel="noopener"><span>HackMD</span>${ICON_EXTERNAL}</a>`
          : '<span class="sp-link nt-link-pending">連結待補</span>'}
      </div>
    </article>`;
}

/** Render the Note page: search + tag filter on top, one card per topic. */
export function renderNotePage(container) {
  if (!container) return;
  const tags = [...new Set(TOPICS.flatMap(t => t.tags || []))];
  container.innerHTML = `
    <div class="nt-toolbar">
      <input type="search" class="nt-search" placeholder="搜尋主題、簡介或標籤" aria-label="搜尋筆記">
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
  let activeTag = '';

  const applyFilter = () => {
    const q = search.value.trim().toLowerCase();
    const has = s => String(s ?? '').toLowerCase().includes(q);
    let shown = 0;
    cards.forEach((card, i) => {
      const t = TOPICS[i];
      const hit = (!activeTag || t.tags?.includes(activeTag))
        && (!q || [t.name, t.tagline, t.description, ...(t.tags || [])].some(has));
      card.hidden = !hit;
      if (hit) shown++;
    });
    noMatch.hidden = shown > 0;
    container.querySelectorAll('[data-tag]').forEach(b => {
      const on = b.dataset.tag === activeTag;
      b.classList.toggle('active', on);
      b.setAttribute('aria-pressed', String(on));
    });
  };

  search.addEventListener('input', applyFilter);
  container.addEventListener('click', e => {
    const b = e.target.closest('[data-tag]');
    if (!b) return;
    activeTag = b.dataset.tag === activeTag ? '' : b.dataset.tag;
    applyFilter();
  });
  applyFilter();
}
