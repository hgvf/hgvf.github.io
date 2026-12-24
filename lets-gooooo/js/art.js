// art.js — replaceable artwork. A file dropped into art/<slot>.(svg|png|webp|jpg|gif|avif|mp4|webm|glb) and
// indexed by tools/lets.mjs build wins; without one the page keeps its built-in drawing. See docs/ART_GUIDE.md.
import { getJSON, ROOT } from './store.js';
let files = {};
export const artReady = getJSON('data/generated/art.json').then(a => { files = a.files; }).catch(() => {});
export const artFile = slot => files[slot] ? ROOT + 'art/' + files[slot] : null;
export function artTag(slot, alt = '') {
  const f = artFile(slot); if (!f) return '';
  const a = alt.replace(/[&"<>]/g, '');
  return /\.(mp4|webm)$/.test(f) ? `<video src="${f}" autoplay loop muted playsinline aria-label="${a}" data-slot="${slot}"></video>` : `<img src="${f}" alt="${a}" loading="lazy" data-slot="${slot}">`;
}
