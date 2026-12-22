/* hackmd.js — read a public HackMD note and index it by chapter (used by js/notes.js).
   HackMD serves the raw markdown at <note url>/download with CORS open, so the
   browser can read it directly. Only notes everyone can read are available.

   Counting rules:
     chapter = one H2          note  = one H3 inside that H2
     paper   = one distinct link to a site in PAPER_RULES (or "arXiv:2005.11401") */

/** '#…' and '?…' dropped; null when it isn't a HackMD note url. */
export function noteBaseUrl(url) {
  let u;
  try { u = new URL(url); } catch { return null; }
  if (u.hostname !== 'hackmd.io') return null;
  const seg = u.pathname.split('/').filter(Boolean);
  // /@user/note, /s/note and /c/book carry the id in the second segment.
  const keep = seg[0]?.startsWith('@') || seg[0] === 's' || seg[0] === 'c' ? 2 : 1;
  return seg.length >= keep ? `https://hackmd.io/${seg.slice(0, keep).join('/')}` : null;
}

/** Heading markdown → the text HackMD displays. */
const plain = s => s
  .replace(/!\[[^\]]*\]\([^)]*\)/g, '')
  .replace(/\[([^\]]*)\]\([^)]*\)/g, '$1')
  .replace(/<[^>]+>/g, '')
  .replace(/(\*\*|__|~~|==|`)/g, '')
  .replace(/(^|\s)[*_](\S(?:.*?\S)?)[*_](?=\s|$)/g, '$1$2')
  .trim();

/** Same rule HackMD uses for heading anchors: spaces → '-', ASCII punctuation dropped. */
export const slugify = text => text.trim().replace(/\s+/g, '-')
  .replace(/[!"#$%&'()*+,./:;<=>?@[\\\]^`{|}~]/g, '');

/* ── Papers ────────────────────────────────────────────────────── */
// [host (subdomains match too), path pattern whose first group identifies the paper, id prefix]
const PAPER_RULES = [
  ['arxiv.org', /^\/(?:abs|pdf|html)\/(.+)/, 'arxiv'],
  ['alphaxiv.org', /^\/(?:abs|pdf|overview)\/(.+)/, 'arxiv'],
  ['huggingface.co', /^\/papers\/(.+)/, 'arxiv'],
  ['doi.org', /^\/(10\..+)/, 'doi'],
  ['dl.acm.org', /^\/doi\/(?:abs\/|pdf\/|full\/)?(10\..+)/, 'doi'],
  ['biorxiv.org', /^\/content\/(10\.\d+\/[\d.]+)/, 'doi'],
  ['medrxiv.org', /^\/content\/(10\.\d+\/[\d.]+)/, 'doi'],
  ['aclanthology.org', /^\/([^/]+)/, 'acl'],
  ['pubmed.ncbi.nlm.nih.gov', /^\/(\d+)/, 'pubmed'],
  ['ncbi.nlm.nih.gov', /\/(PMC\d+)/, 'pmc'],
  ['ieeexplore.ieee.org', /^\/(?:abstract\/)?document\/(\d+)/, 'ieee'],
  ['nature.com', /^\/articles\/([^/]+)/, 'nature'],
  ['proceedings.mlr.press', /^\/(v\d+\/[^/]+)/, 'pmlr'],
  ['openaccess.thecvf.com', /\/([^/]+_paper)/, 'cvf'],
  ['neurips.cc', /\/([0-9a-f]{32})-/, 'neurips'],
  ['nips.cc', /\/([0-9a-f]{32})-/, 'neurips'],
];

/** A stable id per paper (abs/pdf links and versions collapse), or null. */
export function paperId(url) {
  let u;
  try { u = new URL(url); } catch { return null; }
  const host = u.hostname.toLowerCase();
  if (host === 'openreview.net') {
    const id = u.searchParams.get('id');
    return /^\/(forum|pdf)$/.test(u.pathname) && id ? `openreview:${id}` : null;
  }
  for (const [h, re, kind] of PAPER_RULES) {
    if (host !== h && !host.endsWith(`.${h}`)) continue;
    const m = u.pathname.match(re);
    if (!m) continue;
    let id = m[1].replace(/\/+$/, '').replace(/\.pdf$/i, '').toLowerCase();
    if (kind === 'doi') {
      const ax = id.match(/^10\.48550\/arxiv\.(.+)/);
      return ax ? `arxiv:${ax[1]}` : `doi:${id.replace(/v\d+$/, '')}`;
    }
    if (kind === 'arxiv') id = id.replace(/v\d+$/, '');
    return `${kind}:${id}`;
  }
  return null;
}

/** Distinct papers linked in `text`: Map of paper id → url. */
function papersIn(text) {
  const found = new Map();
  const add = (id, url) => { if (!found.has(id)) found.set(id, url); };
  for (const [raw] of text.matchAll(/https?:\/\/[^\s<>"'`\]|]+/g)) {
    // Drop the ')' closing a markdown link, but keep balanced ones (some DOIs have them).
    let url = raw;
    let depth = 0;
    for (let i = 0; i < raw.length; i++) {
      if (raw[i] === '(') depth++;
      else if (raw[i] === ')' && --depth < 0) { url = raw.slice(0, i); break; }
    }
    url = url.replace(/[.,;:!?，。；：、）」]+$/, '');
    const id = paperId(url);
    if (id) add(id, url);
  }
  for (const m of text.matchAll(/\barxiv:\s?(\d{4}\.\d{4,5})/gi)) add(`arxiv:${m[1]}`, `https://arxiv.org/abs/${m[1]}`);
  return found;
}

/* ── Parse ─────────────────────────────────────────────────────── */
/** Bullets / sentences of a note as { depth, text }, without tables, images and bare "Note" labels. */
function pointsOf(lines) {
  const pts = [];
  for (const line of lines) {
    const m = line.match(/^(\s*)(?:[-*+]|\d+[.)])?\s*(.*)$/);
    const text = plain(m[2].replace(/^(?:\[[ xX]\]|>+)\s+/, ''));
    if (!text || /^\|/.test(text) || /^[-*_\s]+$/.test(text) || /^(note|notes|筆記)[:：]?$/i.test(text) || /^(:::|\{%)/.test(text)) continue;
    pts.push({ indent: m[1].replace(/\t/g, '    ').length, text });
  }
  const levels = [...new Set(pts.map(p => p.indent))].sort((a, b) => a - b);
  return pts.map(p => ({ depth: levels.indexOf(p.indent), text: p.text }));
}

/** markdown → { intro, papers:Map, chapters:[{ title, slug, papers:Map, text,
                  notes:[{ title, slug, papers:Map, points }] }] } */
export function parseNote(md) {
  const lines = md.replace(/^\uFEFF/, '').replace(/\r\n?/g, '\n')
    .replace(/^---\n[\s\S]*?\n(?:---|\.\.\.)(?:\n|$)/, '')   // YAML front matter
    .replace(/<!--[\s\S]*?-->/g, '')
    .replace(/<(style|script)\b[\s\S]*?<\/\1>/gi, '')
    .replace(/<a\b[^>]*href="#[^>]*>[\s\S]*?<\/a>/gi, '')     // in-page navigation buttons
    .split('\n');
  const chapters = [];
  const seen = new Map();
  const allLines = [];
  const introLines = [];
  let cur = null, note = null, fence = null;

  const heading = (level, raw) => {
    const title = plain(raw);
    const base = slugify(title);
    const n = seen.get(base) || 0;                     // repeated headings get -1, -2 …
    seen.set(base, n + 1);
    const slug = n ? `${base}-${n}` : base;
    if (level <= 3) note = null;
    if (level === 1) cur = null;                       // an H1 closes the previous chapter
    if (level === 2) chapters.push(cur = { title, slug, notes: [], lines: [] });
    else if (cur) {
      if (level === 3) cur.notes.push(note = { title, slug, lines: [], raw });
      else if (note) note.lines.push(raw);
      cur.lines.push(raw);
    }
    if (level <= 2 && introLines.some(l => l.trim())) introLines.done = true;
    allLines.push(raw);
  };

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    const f = line.match(/^ {0,3}(`{3,}|~{3,})(.*)$/);
    if (fence) {
      if (f && f[1][0] === fence[0] && f[1].length >= fence.length && !f[2].trim()) fence = null;
      continue;
    }
    if (f) { fence = f[1]; continue; }

    const atx = line.match(/^ {0,3}(#{1,6})[ \t]+(.*?)(?:[ \t]+#+)?[ \t]*$/);
    if (atx) { heading(atx[1].length, atx[2]); continue; }
    // Setext headings: text underlined with === (H1) or --- (H2).
    const under = lines[i + 1]?.match(/^ {0,3}(=+|-+)[ \t]*$/);
    if (under && line.trim() && !/^\s*([-*+>|]|\d+[.)]\s)/.test(line) && !lines[i - 1]?.trim()) {
      heading(under[1][0] === '=' ? 1 : 2, line.trim());
      i++;
      continue;
    }
    allLines.push(line);
    note?.lines.push(line);
    if (cur) cur.lines.push(line);
    else if (!chapters.length && !introLines.done) introLines.push(line);
  }

  // Intro = first ordinary paragraph before the chapters.
  const intro = introLines.join('\n').split(/\n\s*\n/).map(p => p.trim())
    .find(p => p && !/^(\[TOC\]|:::|[-*+>|!{]|\d+[.)]\s|#)/i.test(p) && plain(p));
  return {
    intro: intro ? plain(intro).replace(/\s+/g, ' ').slice(0, 160) : '',
    papers: papersIn(allLines.join('\n')),
    chapters: chapters.map(({ lines: l, notes, ...c }) => {
      const text = l.join('\n');
      return {
        ...c,
        notes: notes.map(({ lines: nl, raw, ...m }) => ({ ...m, papers: papersIn(`${raw}\n${nl.join('\n')}`), points: pointsOf(nl) })),
        papers: papersIn(text),
        text: plain(text).replace(/https?:\/\/\S+/g, ' ').replace(/\s+/g, ' '),
      };
    }),
  };
}

/* ── Fetch + cache ─────────────────────────────────────────────── */
const cacheKey = base => `note-md-v1:${base}`;

/** Last successful read from this browser, or null. */
export function cachedNote(url) {
  const base = noteBaseUrl(url);
  if (!base) return null;
  try {
    const c = JSON.parse(localStorage.getItem(cacheKey(base)));
    return c ? { ...parseNote(c.md), updated: c.updated } : null;
  } catch { return null; }
}

/** Fresh read. Rejects when the note is unreachable or not public. */
export async function fetchNote(url) {
  const base = noteBaseUrl(url);
  if (!base) throw new Error('not a HackMD note url');
  const res = await fetch(`${base}/download`, { cache: 'no-cache', credentials: 'omit', signal: AbortSignal.timeout(15000) });
  // A private or missing note answers with an HTML page instead of markdown.
  if (!res.ok || !/markdown|text\/plain/.test(res.headers.get('content-type') || '')) {
    try { localStorage.removeItem(cacheKey(base)); } catch { /* storage unavailable */ }
    throw Object.assign(new Error(`HackMD ${res.status}`), { gone: true });
  }
  const md = await res.text();
  const updated = Date.parse(res.headers.get('last-modified')) || null;
  try { localStorage.setItem(cacheKey(base), JSON.stringify({ md, updated })); } catch { /* full or unavailable */ }
  return { ...parseNote(md), updated };
}
