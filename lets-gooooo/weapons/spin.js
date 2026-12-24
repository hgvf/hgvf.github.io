// spin.js — drag-to-rotate weapon models drawn as pixel art. One WebGL canvas is shared by every weapon page.
// Models are art/spin/<id>.bin, written by tools/art/kit.py pack(). Nose toward +X, up +Z.
import { ROOT } from '../js/store.js';
const load = src => new Promise((ok, no) => { const s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = no; document.head.append(s); });
const RAD = Math.PI / 180, SS = 3, clamp = (v, a, b) => Math.min(b, Math.max(a, v)), still = matchMedia('(prefers-reduced-motion: reduce)');
let T, R, eng, job = 0;
const cache = new Map();

async function model(url) {
  if (cache.has(url)) return cache.get(url);
  const r = await fetch(url); if (!r.ok) throw new Error(url);
  const buf = await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(), n = new DataView(buf).getUint32(4, true), H = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 8, n)));
  const V = H.parts.reduce((s, p) => s + p.v, 0), I = H.parts.reduce((s, p) => s + p.i, 0); let p = 8 + n, i = p + V * 6 + (V * 6 % 4 ? 4 - V * 6 % 4 : 0), q = i + I * 4;
  const G = new T.Group(), pts = [];
  for (const m of H.parts) {
    const g = new T.BufferGeometry(), P = new Int16Array(buf, p, m.v * 3), f = Float32Array.from(P, v => v / 32767); g.setAttribute('position', new T.BufferAttribute(f, 3)); g.setAttribute('normal', new T.BufferAttribute(new Int8Array(buf, q, m.v * 3), 3, true)); g.setIndex(new T.BufferAttribute(new Uint32Array(buf, i, m.i), 1));
    const o = new T.Mesh(g, paint(m, H)); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; G.add(o); for (let k = 0; k < f.length; k += 3) pts.push([f[k], f[k + 1], f[k + 2]]); p += m.v * 6; i += m.i * 4; q += m.v * 3;
  }
  // Only points that stick out in some direction matter for framing.
  const keep = new Set(); for (let a = 0; a < 36; a++) for (let e = -4; e <= 4; e++) { const d = dir(a * 10, e * 22.5); let b = -9, w = 0; pts.forEach((v, k) => { const s = v[0] * d[0] + v[1] * d[1] + v[2] * d[2]; if (s > b) b = s, w = k; }); keep.add(w); }
  const out = { G, H, hull: [...keep].map(k => pts[k]) }; cache.set(url, out); if (cache.size > 12) { const [k, old] = cache.entries().next().value; old.G.traverse(o => { o.geometry?.dispose(); o.material?.dispose(); }); cache.delete(k); } return out;
}
/** Base colour with mottling or a second camouflage colour, computed in the model's own space so it turns with the model. */
function paint(m, H) {
  const c = new T.Color('#' + m.c).convertSRGBToLinear(), k = new T.Color('#' + (m.k || m.c)).convertSRGBToLinear(), M = new T.MeshStandardMaterial({ color: 0xffffff, roughness: Math.max(.35, m.r), metalness: m.m * .3, side: T.DoubleSide, shadowSide: T.DoubleSide });
  M.onBeforeCompile = s => {
    Object.assign(s.uniforms, { cA: { value: c }, cB: { value: k }, amp: { value: m.k ? -1 : m.a }, nk: { value: (m.k ? 9 : 26) * H.h / H.size } });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vO;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvO = position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vO; uniform vec3 cA, cB; uniform float amp, nk;
float h3(vec3 p){ p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float n3(vec3 x){ vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y), mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }`)
      .replace('#include <color_fragment>', 'float nz = n3(vO * nk + 7.) * .65 + n3(vO * nk * 2.1 + 3.) * .35; diffuseColor.rgb = amp < 0. ? mix(cB, cA, smoothstep(.47, .5, nz)) : cA * (1. + amp * clamp((nz - .5) * 4., -1., 1.));');
  }; return M;
}
const dir = (a, e) => [Math.cos(a * RAD) * Math.cos(e * RAD), Math.sin(a * RAD) * Math.cos(e * RAD), Math.sin(e * RAD)];

function engine() {
  const canvas = document.createElement('canvas'); canvas.className = 'spin'; canvas.tabIndex = 0; canvas.setAttribute('role', 'img');
  R = new T.WebGLRenderer({ canvas, alpha: true, premultipliedAlpha: false }); R.setClearColor(0, 0); R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap; R.autoClear = true;
  const scene = new T.Scene(), cam = new T.OrthographicCamera(-1, 1, 1, -1, .1, 12), sun = new T.DirectionalLight(0xfff0dc, 1.55), fill = new T.DirectionalLight(0xc4d8ff, .4), sky = new T.HemisphereLight(0xc3d4ea, 0x8b8f95, .62); cam.matrixAutoUpdate = false;
  sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024); Object.assign(sun.shadow.camera, { left: -1.75, right: 1.75, top: 1.75, bottom: -1.75, near: .1, far: 9 }); sun.shadow.bias = -.002; sun.shadow.normalBias = .012; scene.add(sun, sun.target, fill, fill.target, sky);
  const rt = new T.WebGLRenderTarget(4, 4, { minFilter: T.NearestFilter, magFilter: T.NearestFilter }); rt.texture.encoding = T.sRGBEncoding;
  // Shrink SS×SS samples to one pixel, limit the colours, draw a one-pixel outline: the same steps as kit.pixel().
  const post = new T.ShaderMaterial({ depthTest: false, uniforms: { t: { value: rt.texture }, px: { value: new T.Vector2() } }, vertexShader: 'void main(){ gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: `uniform sampler2D t; uniform vec2 px;
vec4 cell(vec2 c){ vec4 s = vec4(0.); for (int y = 0; y < ${SS}; y++) for (int x = 0; x < ${SS}; x++) { vec4 q = texture2D(t, (c * ${SS}. + vec2(float(x), float(y)) + .5) / px); s += vec4(q.rgb * q.a, q.a); } return s; }
void main(){ vec2 c = floor(gl_FragCoord.xy); vec4 s = cell(c); float n = ${SS * SS}.;
 if (s.a > n * .4) { vec3 k = s.rgb / s.a; k = (k - .5) * 1.12 + .5; float l = dot(k, vec3(.299, .587, .114)); k = mix(vec3(l), k, 1.25); float q = floor(clamp(l, 0., 1.) * 15. + .5) / 15.; k += q - l; gl_FragColor = vec4(floor(clamp(k, 0., 1.) * 31. + .5) / 31., 1.); }
 else { float e = max(max(cell(c + vec2(1, 0)).a, cell(c - vec2(1, 0)).a), max(cell(c + vec2(0, 1)).a, cell(c - vec2(0, 1)).a)); gl_FragColor = e > n * .4 ? vec4(.118, .094, .078, 1.) : vec4(0.); } }` });
  const quad = new T.Mesh(new T.PlaneGeometry(2, 2), post), flat = new T.Scene(); quad.frustumCulled = false; flat.add(quad);
  const s = { canvas, m: null, az: 0, el: 0, va: 0, ve: 0, drag: null, raf: 0, w: 0, h: 0, home: [0, 0], onTurn: null };
  const fit = () => { const w = canvas.clientWidth, h = canvas.clientHeight; if (!w || !h) return false; const k = w < 500 ? 2 : 3, W = Math.round(w / k), H = Math.round(h / k); if (W !== s.w || H !== s.h) { s.w = W; s.h = H; R.setSize(W, H, false); rt.setSize(W * SS, H * SS); post.uniforms.px.value.set(W * SS, H * SS); } return true; };
  const draw = () => {
    if (!s.m || !fit()) return;
    const d = dir(s.az, s.el), r = [-Math.sin(s.az * RAD), Math.cos(s.az * RAD), 0], u = [d[1] * r[2] - d[2] * r[1], d[2] * r[0] - d[0] * r[2], d[0] * r[1] - d[1] * r[0]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
    let x0 = 9, x1 = -9, y0 = 9, y1 = -9; for (const p of s.m.hull) { const x = dot(p, r), y = dot(p, u); x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
    // Long ships seen end-on would be tiny, so come closer, but never more than 2.4 times.
    const a = s.w / s.h, half = Math.max((y1 - y0) / 2, (x1 - x0) / 2 / a, Math.min(1, 1 / a) / 2.4) * 1.16, V = v => new T.Vector3(...v), mix = (a_, b_, c_) => V(r).multiplyScalar(a_).add(V(u).multiplyScalar(b_)).add(V(d).multiplyScalar(c_));
    cam.left = -half * a; cam.right = half * a; cam.top = half; cam.bottom = -half; cam.updateProjectionMatrix(); cam.matrix.makeBasis(V(r), V(u), V(d)).setPosition(mix((x0 + x1) / 2, (y0 + y1) / 2, 5)); cam.updateMatrixWorld(true);
    sun.position.copy(mix(-1.7, 2.9, 2.6)); fill.position.copy(mix(3, .4, 2)); sky.position.copy(V(u));
    R.setRenderTarget(rt); R.clear(); R.render(scene, cam); R.setRenderTarget(null); R.render(flat, cam);
  };
  const tick = () => {
    s.raf = 0; if (!s.drag) { s.az += s.va; s.el = clamp(s.el + s.ve, -90, 90); s.va *= .92; s.ve *= .92; if (Math.abs(s.va) + Math.abs(s.ve) < .05) s.va = s.ve = 0; }
    draw(); if (s.va || s.ve) ask();
  }, ask = () => { s.raf ||= requestAnimationFrame(tick); };
  const turn = (dx, dy) => { s.az -= dx; s.el = clamp(s.el + dy, -90, 90); s.onTurn?.(); ask(); };
  canvas.addEventListener('pointerdown', e => { if (e.button || s.drag) return; canvas.setPointerCapture(e.pointerId); s.drag = { id: e.pointerId, x: e.clientX, y: e.clientY, t: e.timeStamp }; s.va = s.ve = 0; canvas.classList.add('on'); });
  canvas.addEventListener('pointermove', e => { const g = s.drag; if (!g || g.id !== e.pointerId) return; const k = 200 / Math.max(260, Math.min(700, canvas.clientWidth)), dx = (e.clientX - g.x) * k, dy = (e.clientY - g.y) * k; turn(dx, dy); s.va = -dx; s.ve = dy; Object.assign(g, { x: e.clientX, y: e.clientY, t: e.timeStamp }); });
  const up = e => { if (!s.drag || s.drag.id !== e.pointerId) return; if (still.matches || e.type !== 'pointerup' || e.timeStamp - s.drag.t > 60) s.va = s.ve = 0; s.va = clamp(s.va, -9, 9); s.ve = clamp(s.ve, -6, 6); s.drag = null; canvas.classList.remove('on'); ask(); };
  canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
  canvas.addEventListener('keydown', e => { const k = { ArrowLeft: [-10, 0], ArrowRight: [10, 0], ArrowUp: [0, -10], ArrowDown: [0, 10] }[e.key]; if (k) { e.preventDefault(); turn(...k); } else if (e.key === 'Home') { e.preventDefault(); s.reset(); } });
  canvas.addEventListener('dblclick', () => s.reset()); new ResizeObserver(ask).observe(canvas);
  s.reset = () => { [s.az, s.el] = s.home; s.va = s.ve = 0; ask(); };
  s.show = (m, wake) => { if (s.m) scene.remove(s.m.G); s.m = m; scene.add(m.G); s.home = [m.H.az, m.H.el]; s.reset(); if (wake && !still.matches) { s.az += 40; s.va = -3.2; } };
  s.clear = () => { if (s.m) scene.remove(s.m.G); s.m = null; };
  Object.defineProperty(s, 'angle', { get: () => [s.az, s.el] }); s.look = (a, e) => { s.az = a; s.el = e; s.va = s.ve = 0; draw(); };
  return s;
}

/** Put the turnable model into `box`. Resolves false (leaving the box as it was) when WebGL or the file is missing. */
export async function spin(box, url, label, onTurn) {
  const id = ++job;
  try {
    if (!T) { if (!window.THREE) await load(ROOT + 'vendor/three/three.min.js'); T = window.THREE; }
    const first = !eng; eng ||= engine(); const m = await model(url); if (id !== job || !box.isConnected) return false;
    const c = eng.canvas; c.setAttribute('aria-label', `${label} 3D 模型，拖曳或用方向鍵轉動`); eng.onTurn = onTurn; box.append(c); eng.show(m, first); box.classList.add('live'); return true;
  } catch (e) { console.warn('3D 模型無法顯示', e); return false; }
}
export const spinner = () => eng;
