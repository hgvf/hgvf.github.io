// Every icon on the page, on a 24 by 24 grid; flags are 24 by 16. Filled with currentColor, or stroked with it where the path has class "kl-o".
const range = (n) => [...Array(n).keys()], star = (x, y, r) => `M${range(10).map((i) => { const a = Math.PI * (i / 5 - .5), q = i % 2 ? r * .382 : r; return `${(x + q * Math.cos(a)).toFixed(2)} ${(y + q * Math.sin(a)).toFixed(2)}`; }).join('L')}z`;
const arrow = '<path class="kl-o" d="M12 20.500v-17M5.500 10 12 3.500l6.500 6.500"/>', turn = (deg, g) => `<g transform="rotate(${deg} 12 12)">${g}</g>`;
const bars = (n) => [['M2.500 15.500h5V21h-5z'], ['M9.500 9.500h5V21h-5z'], ['M16.500 3.500h5V21h-5z']].map(([d], i) => `<path${i < n ? '' : ' opacity=".28"'} d="${d}"/>`).join('');
const thermo = (name, top) => `<g class="kl-${name}"><path class="kl-o" d="M8.500 13.600V5a3.500 3.500 0 0 1 7 0v8.600a5 5 0 1 1-7 0z"/><circle cx="12" cy="17.300" r="2.900"/><path d="M10.900 ${top}h2.200v12h-2.200z"/></g>`;

export const ICON = {
  // batted balls and swings
  barrel: '<path d="M7.500 2.500h9c2 3 3 6.200 3 9.500s-1 6.500-3 9.500h-9c-2-3-3-6.200-3-9.500s1-6.500 3-9.500z"/><path class="kl-hoop" d="M4 8.300h16M4 15.700h16"/>',
  hard: '<path d="M14 1.500 4 14h6.500L9 22.500 20 9.500h-7z"/>',
  fast: '<path d="M22 2a3.400 3.400 0 0 0-4.900.1L8.600 12.100 4.700 17.600 3 17.900l-1 2L4.100 22l2-1 .3-1.700 5.500-3.900 10-8.500A3.400 3.400 0 0 0 22 2z"/>',
  // what the game was like
  home: '<path d="M12 2.500 1.800 11.600h3V21h5v-6.200h4.400V21h5v-9.400h3z"/>',
  away: turn(45, '<path d="M12 1c1 0 1.600 1 1.600 2.400v5.700l8.900 5.200v2.300l-8.900-2.700v5l2.500 1.900V22.500L12 21.400l-4.100 1.100v-1.700l2.500-1.900v-5l-8.900 2.700v-2.300l8.900-5.200V3.400C10.400 2 11 1 12 1z"/>'),
  sun: '<circle cx="12" cy="12" r="4.800"/><path class="kl-o" d="M12 1.500v3M12 19.500v3M1.500 12h3M19.500 12h3M4.600 4.600l2.100 2.100M17.300 17.300l2.100 2.100M4.600 19.400l2.100-2.100M17.300 6.700l2.100-2.100"/>',
  moon: '<path d="M21.500 14.600A10 10 0 1 1 9.400 2.500a8 8 0 0 0 12.100 12.100z"/>',
  dome: '<path d="M2 17.500C2 11 6.300 6 12 6s10 5 10 11.500zM1 19h22v2.500H1z"/>',
  roof: '<path d="M2 17.500C2 11.500 5.800 6.800 10.700 6.100v11.400zM22 17.500c0-6-3.800-10.700-8.700-11.400v11.400zM1 19h22v2.500H1z"/>',
  wind: '<path class="kl-o" d="M2.500 8.500h10a2.800 2.800 0 1 0-2.700-3.500M2.500 12.500h16a3 3 0 1 1-2.900 3.800M2.500 16.500h7.300a2.500 2.500 0 1 1-2.400 3.200"/>',
  out: arrow, in: turn(180, arrow),
  side: '<path class="kl-o" d="M2.500 12h19M8 6.500 2.500 12 8 17.500M16 6.500l5.500 5.500-5.500 5.500"/>',
  vary: '<path class="kl-o" d="M19.500 8.500A8.500 8.500 0 1 0 20.500 12M20.500 3.500v5.500H15"/>',
  hot: thermo('hot', 5), cold: thermo('cold', 13),
  // answers
  yes: '<path class="kl-o" d="M4 12.800 9.500 18.300 20.500 6.200"/>', no: '<path class="kl-o" d="M6 6l12 12M18 6 6 18"/>', half: '<path class="kl-o" d="M3 14.200c2.700-5.200 6.200-5.200 9-2.200s6.300 3 9-2.200"/>', anti: '<path class="kl-o" d="M3 8.500h17L15 3.500M21 15.500H4l5 5"/>',
  // how far a number can be trusted, and whether it runs ahead of the game or behind it
  bars3: bars(3), bars1: bars(1), bars0: bars(0),
  lead: '<path class="kl-o" d="M4 5l7 7-7 7M12.500 5l7 7-7 7"/>', lag: '<path class="kl-o" d="M20 5l-7 7 7 7M11.500 5l-7 7 7 7"/>', now: '<circle cx="12" cy="12" r="6.500"/>',
  candles: '<path class="kl-o" d="M7 2.500v19M17 2.500v19"/><path d="M3.500 8h7v9h-7zM13.500 5h7v9h-7z"/>',
};

const box = (x, y, w, h, c) => `<path fill="${c}" d="M${x} ${y}h${w}v${h}h${-w}z"/>`, rows = (...R) => { let y = 0; return R.map(([h, c]) => { const s = box(0, y, 24, h, c); y += h; return s; }).join(''); }, cols = (...R) => R.map((c, i) => box(8 * i, 0, 8, 16, c)).join('');
const stripes = (a, tri) => rows([3.2, a], [3.2, '#fff'], [3.2, a], [3.2, '#fff'], [3.2, a]) + `<path fill="${tri}" d="M0 0 13.400 8 0 16z"/><path fill="#fff" d="${star(4.6, 8.2, 3.4)}"/>`;
export const FLAG = {
  日本: box(0, 0, 24, 16, '#fff') + '<circle cx="12" cy="8" r="4.800" fill="#bc002d"/>',
  台灣: box(0, 0, 24, 16, '#d8000f') + box(0, 0, 12, 8, '#12256b') + `<path fill="#fff" d="M${range(24).map((i) => { const a = Math.PI * i / 12, q = i % 2 ? 1.900 : 3.200; return `${(6 + q * Math.sin(a)).toFixed(2)} ${(4 - q * Math.cos(a)).toFixed(2)}`; }).join('L')}z"/>`,
  南韓: box(0, 0, 24, 16, '#fff') + '<g transform="rotate(33.7 12 8)"><path fill="#cd2e3a" d="M8 8a4 4 0 0 1 8 0z"/><path fill="#0f64cd" d="M8 8a4 4 0 0 0 8 0z"/><circle cx="10" cy="8" r="2" fill="#cd2e3a"/><circle cx="14" cy="8" r="2" fill="#0f64cd"/></g><path stroke="#111" stroke-width="2.200" d="m3.600 5.400 2.200-3.300M18.200 13.900l2.200-3.300M3.600 10.600l2.200 3.300M18.200 2.100l2.200 3.300"/>',
  多明尼加: box(0, 0, 24, 16, '#fff') + box(0, 0, 10.4, 6.4, '#002d62') + box(13.6, 0, 10.4, 6.4, '#ce1126') + box(0, 9.6, 10.4, 6.4, '#ce1126') + box(13.6, 9.6, 10.4, 6.4, '#002d62') + '<circle cx="12" cy="8" r="1.300" fill="#1a7a3c"/>',
  委內瑞拉: rows([5.4, '#ffcc00'], [5.3, '#00247d'], [5.3, '#cf142b']) + range(8).map((i) => { const a = Math.PI * (1 + (i + .5) / 8); return `<circle cx="${(12 + 5 * Math.cos(a)).toFixed(2)}" cy="${(10.8 + 4.4 * Math.sin(a)).toFixed(2)}" r=".75" fill="#fff"/>`; }).join(''),
  古巴: stripes('#002a8f', '#cf142b'), 波多黎各: stripes('#e4002b', '#0050f0'),
  墨西哥: cols('#006847', '#fff', '#ce1126') + '<ellipse cx="12" cy="8" rx="2" ry="2.300" fill="#8a5a2b"/>',
  加拿大: box(0, 0, 24, 16, '#fff') + box(0, 0, 6, 16, '#d80621') + box(18, 0, 6, 16, '#d80621') + '<path fill="#d80621" d="m12 2.300 1.100 2.100 1.100-.5-.5 3 1.500-1.500.4.900 1.700-.3-.6 1.700.8.500-2.900 2.300.3 1.100-2.600-.4v2.500h-.6v-2.500l-2.600.4.300-1.100-2.900-2.300.8-.5-.6-1.700 1.700.3.400-.9 1.500 1.500-.5-3 1.100.5z"/>',
  哥倫比亞: rows([8, '#fcd116'], [4, '#003893'], [4, '#ce1126']),
  巴拿馬: box(0, 0, 24, 16, '#fff') + box(12, 0, 12, 8, '#d21034') + box(0, 8, 12, 8, '#005293') + `<path fill="#005293" d="${star(6, 4.2, 2.8)}"/><path fill="#d21034" d="${star(18, 12.2, 2.8)}"/>`,
};
