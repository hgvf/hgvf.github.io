/* notemap.js — the panel that slides in from the right when a Note card is clicked.
   Draws the parsed HackMD note (js/hackmd.js) as one tree per chapter: the H2 on
   top, its H3 notes as nodes. Clicking a node shows its key points and papers. */

import { noteBaseUrl } from './hackmd.js';

const esc = s => String(s ?? '').replace(/[&<>"']/g, c =>
  ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

const POINTS_SHOWN = 6;
const paperLabel = id => id.replace(/^arxiv:/, 'arXiv:').replace(/^doi:/, 'DOI:');

/** Returns { open(item, chapterSlug), refresh(item) }; item = { topic, note, status } from notes.js. */
export function createNoteMap() {
  const dlg = document.createElement('dialog');
  dlg.className = 'nm';
  dlg.setAttribute('aria-labelledby', 'nmTitle');
  document.body.appendChild(dlg);

  let item = null;
  let selected = null;     // slug of the opened note (H3)
  let drawn = '';          // last markup, so a background refresh without changes is a no-op

  const link = slug => esc(`${noteBaseUrl(item.topic.url)}#${encodeURIComponent(slug)}`);

  const detailHTML = n => {
    const rest = n.points.length - POINTS_SHOWN;
    return `
      <h4>${esc(n.title)}</h4>
      ${n.points.length ? `<ul class="nm-points">${n.points.slice(0, POINTS_SHOWN).map(p =>
        `<li style="--d:${Math.min(p.depth, 3)}">${esc(p.text)}</li>`).join('')}</ul>`
        : '<p class="nm-empty">這篇還沒有內容</p>'}
      ${n.papers.size ? `<div class="nm-papers">${[...n.papers].map(([id, url]) =>
        `<a href="${esc(url)}" target="_blank" rel="noopener">${esc(paperLabel(id))}</a>`).join('')}</div>` : ''}
      <a class="nm-more" href="${link(n.slug)}" target="_blank" rel="noopener">${
        rest > 0 ? `還有 ${rest} 點，到 HackMD 看全文` : '到 HackMD 看全文'} ↗</a>`;
  };

  const chapterHTML = (c, i) => {
    const active = c.notes.find(n => n.slug === selected);
    return `
      <section class="nm-chapter" data-slug="${esc(c.slug)}">
        <a class="nm-root" href="${link(c.slug)}" target="_blank" rel="noopener">${esc(c.title)}
          <small>${c.notes.length} 筆記 · ${c.papers.size} 論文</small></a>
        ${c.notes.length ? `<ul class="nm-leaves">${c.notes.map(n => `
          <li><button type="button" class="nm-leaf${n.points.length ? '' : ' nm-leaf-empty'}" data-note="${esc(n.slug)}"
            aria-expanded="${n === active}" aria-controls="nmDetail${i}">${esc(n.title)}${
            n.papers.size ? `<span class="nm-count">${n.papers.size} 論文</span>` : ''}</button></li>`).join('')}</ul>`
          : '<p class="nm-empty">這章還沒有 H3 筆記</p>'}
        <div class="nm-detail" id="nmDetail${i}"${active ? '' : ' hidden'}>${active ? detailHTML(active) : ''}</div>
      </section>`;
  };

  const draw = () => {
    const { topic: t, note } = item;
    const total = note?.chapters.reduce((s, c) => s + c.notes.length, 0);
    const html = `
      <header class="nm-top">
        <span class="sp-icon" aria-hidden="true">${esc(t.icon || '📝')}</span>
        <div class="nm-heading">
          <h3 class="nm-title" id="nmTitle">${esc(t.name)}</h3>
          ${note ? `<p class="nm-meta">${note.chapters.length} 章 · ${total} 篇筆記 · ${note.papers.size} 篇論文</p>` : ''}
        </div>
        <a class="sp-link" href="${esc(t.url)}" target="_blank" rel="noopener">HackMD ↗</a>
        <button type="button" class="nm-close" aria-label="關閉">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4"><line x1="6" y1="6" x2="18" y2="18"/><line x1="18" y1="6" x2="6" y2="18"/></svg>
        </button>
      </header>
      <div class="nm-body">${note
        ? note.chapters.map(chapterHTML).join('') || '<p class="nm-empty">這份筆記還沒有 H2 章節</p>'
        : `<p class="nm-empty">${item.status === 'failed' ? '目前讀不到章節，請直接開啟 HackMD' : '讀取章節中…'}</p>`}</div>`;
    if (html === drawn) return;
    // Redrawing replaces the focused element; put focus back on its counterpart.
    const focused = dlg.contains(document.activeElement) ? document.activeElement : null;
    const noteSlug = focused?.dataset.note;
    const top = dlg.scrollTop;
    dlg.innerHTML = drawn = html;
    dlg.scrollTop = top;
    if (focused) ([...dlg.querySelectorAll('[data-note]')].find(b => b.dataset.note === noteSlug)
      || dlg.querySelector('.nm-close')).focus({ preventScroll: true });
  };

  dlg.addEventListener('click', e => {
    if (e.target === dlg) {                              // backdrop, or the panel's own blank area
      const r = dlg.getBoundingClientRect();
      if (e.clientX < r.left) dlg.close();
      return;
    }
    if (e.target.closest('.nm-close')) { dlg.close(); return; }
    const leaf = e.target.closest('[data-note]');
    if (!leaf) return;
    selected = selected === leaf.dataset.note ? null : leaf.dataset.note;
    draw();
    dlg.querySelector('.nm-detail:not([hidden])')?.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
  });
  dlg.addEventListener('close', () => { document.documentElement.style.overflow = ''; });

  return {
    open(x, chapterSlug) {
      item = x;
      selected = null;
      draw();
      dlg.showModal();
      document.documentElement.style.overflow = 'hidden';
      dlg.scrollTop = 0;
      if (chapterSlug) [...dlg.querySelectorAll('.nm-chapter')].find(s => s.dataset.slug === chapterSlug)
        ?.scrollIntoView({ block: 'start' });
    },
    refresh(x) { if (dlg.open && item === x) draw(); },
  };
}
