// art.js — replaceable artwork. A file dropped into art/<slot>.(svg|png|webp|jpg|gif|avif|mp4|webm|glb) and
// indexed by tools/lets.mjs build wins; without one the page keeps its built-in drawing. See docs/ART_GUIDE.md.
import { getJSON, ROOT } from './store.js';
let files = {}, shapes = {}, icons = {};
export const artReady = getJSON('data/generated/art.json').then(a => { files = a.files; shapes = a.shapes || {}; icons = a.icons || {}; }).catch(() => {});
export const artFile = slot => files[slot] ? ROOT + 'art/' + files[slot] : null;
/** Side view (top view for aircraft) used in same-scale comparisons: { src, w, h } or null. */
export const shapeOf = id => shapes[id] && files['shapes/' + id] ? { src: ROOT + 'art/' + files['shapes/' + id], w: shapes[id][0], h: shapes[id][1] } : null;
/** Extra viewpoints of a weapon: [['side', src], …]. */
export const viewsOf = id => ['side', 'front', 'rear', 'top', 'bottom'].map(v => [v, artFile(`views/${id}-${v}`)]).filter(x => x[1]);
/** Picture of a battle's weapon. A gun or bomb whose ref is only the ship or aircraft that carries it gets none, so nobody mistakes the carrier for the weapon. */
export const gearTag = w => w.ref && (icons[w.ref] === '*' || (icons[w.ref] && icons[w.ref] === w.icon)) ? artTag('weapons/' + w.ref, w.zh) : '';
export function artTag(slot, alt = '') {
  const f = artFile(slot); if (!f) return '';
  const a = alt.replace(/[&"<>]/g, '');
  return /\.(mp4|webm)$/.test(f) ? `<video src="${f}" autoplay loop muted playsinline aria-label="${a}" data-slot="${slot}"></video>` : `<img src="${f}" alt="${a}" loading="lazy" data-slot="${slot}">`;
}
