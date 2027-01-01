// boot.js — starts the downloads while the rest of the scripts are still on their way. main.js finds them in getJSON's cache.
import { getJSON, loadWeapons, loadWeapon, spec } from '../js/store.js';
const quiet = p => p.catch(() => {});   // main.js reports what went wrong
quiet(loadWeapons()); quiet(spec());
for (const f of ['generated/art', 'spec/terms', 'spec/backlog', 'spec/makers']) quiet(getJSON(`data/${f}.json`));
let id = location.hash.slice(1).replace(/^vs-/, '');
if (!id || /^(?:org|maker|sim)(?:-|$)|^(?:add|quiz)$/.test(id)) try { id = JSON.parse(localStorage.getItem('lets-weapons')).cur; } catch { id = 'burke'; }
if (/^[a-z0-9-]+$/.test(id || '')) quiet(loadWeapon(id));
