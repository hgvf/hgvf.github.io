// view3d.js — 3D view. three.js is only loaded when the tab is opened. Altitude ×4, models enlarged.
import { at, fixedPos, headingOf, orbitAt, clamp, phase, plain, KY, NM, RAD } from './core.js';
import { ROOT } from '../store.js';
import { artFile } from '../art.js';
const SC = 10, VX = 4, HEX = { a: 0xc2581f, b: 0x2c4f7c, n: 0x5d6b2f, hit: 0xb8281c }, CSS = { a: '#c2581f', b: '#2c4f7c', n: '#5d6b2f', hit: '#b8281c' };
const load = src => new Promise((ok, no) => { const s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = no; document.head.append(s); });

export async function create3d(B, box, bub, S) {
  if (!window.THREE) await load(ROOT + 'vendor/three/three.min.js');
  const T = window.THREE, V = B.views.v3, G = { cam: 'chase', yaw: -.6, pitch: .35, dist: 40 }, [lon0, lat0] = V.origin, KX = 111.32 * Math.cos(lat0 * RAD);
  const w3 = (lo, la, alt = 0) => [(lo - lon0) * KX * SC, alt / 100 * VX, -(la - lat0) * KY * SC];
  const land = V.ground === 'land', R = new T.WebGLRenderer({ antialias: true }); R.setPixelRatio(Math.min(2, devicePixelRatio)); box.append(R.domElement);
  const Sc = new T.Scene(), FOG = 0xbdb4a5; Sc.background = new T.Color(FOG); Sc.fog = new T.Fog(FOG, 40, 900);
  const C = new T.PerspectiveCamera(55, 1.6, .1, 4000); Sc.add(new T.HemisphereLight(0xf1e8d8, 0x3c4a50, 1)); const dl = new T.DirectionalLight(0xfff2dd, .55); dl.position.set(-200, 300, 100); Sc.add(dl);
  const sg = new T.PlaneGeometry(3000, 3000, 70, 70); sg.rotateX(-Math.PI / 2); const sea = new T.Mesh(sg, new T.MeshStandardMaterial({ color: land ? 0xa89878 : 0x56666c, roughness: .85, flatShading: true })); Sc.add(sea); const base = sg.attributes.position.array.slice();
  const labels = [], tmp = new T.Vector3();
  const mat = c => new T.MeshStandardMaterial({ color: c, roughness: .7 });
  const part = (g, geo, c, x = 0, y = 0, z = 0) => { const m = new T.Mesh(geo, mat(c)); m.position.set(x, y, z); g.add(m); return m; };
  function hullGeo(L, W) { const s = new T.Shape(); s.moveTo(-L / 2, -W / 2); s.lineTo(L * .32, -W / 2); s.lineTo(L / 2, 0); s.lineTo(L * .32, W / 2); s.lineTo(-L / 2, W / 2); s.lineTo(-L / 2, -W / 2); const g = new T.ExtrudeGeometry(s, { depth: .9, bevelEnabled: false }); g.rotateX(-Math.PI / 2); g.translate(0, -.45, 0); return g; }
  function label(txt, color) {
    const cv = document.createElement('canvas'); cv.width = 512; cv.height = 96; const c = cv.getContext('2d'); c.font = 'bold 44px Inter, "Noto Sans TC", sans-serif'; const w = c.measureText(txt).width + 36;
    c.fillStyle = 'rgba(248,240,227,.88)'; c.beginPath(); c.roundRect ? c.roundRect((512 - w) / 2, 14, w, 68, 20) : c.rect((512 - w) / 2, 14, w, 68); c.fill(); c.fillStyle = color; c.textAlign = 'center'; c.fillText(txt, 256, 64);
    const sp = new T.Sprite(new T.SpriteMaterial({ map: new T.CanvasTexture(cv), depthTest: false, fog: false })); sp.scale.set(12, 2.25, 1); sp.renderOrder = 9; Sc.add(sp); labels.push(sp); return sp;
  }
  function ground(u) {
    const g = new T.Group(), cv = u.size === 'CV', L = cv ? 18 : u.size === 'FF' ? 9 : u.size === 'PC' ? 6 : 10, W = cv ? 2.6 : 1.3, c = u.star ? 0x8e979a : 0x7d878b, bx = (a, b, d) => new T.BoxGeometry(a, b, d);
    if (u.kind === 'sub') { const h = part(g, new T.CylinderGeometry(.6, .6, 8, 12), 0x4a5458); h.rotation.z = Math.PI / 2; part(g, bx(1.4, 1.2, .5), 0x4a5458, .5, .9); return g; }
    if (u.kind !== 'ship') { const c2 = HEX[u.side]; part(g, bx(3, .8, 1.8), c2, 0, .4); if (u.kind === 'tank') { part(g, bx(1.4, .6, 1.2), c2, -.1, 1.1); part(g, bx(2.4, .15, .15), 0x4f5a5e, 1.6, 1.1); } if (u.kind === 'sam') { const m = part(g, bx(2.6, .3, .3), 0xe8e4dc, 0, 1.5); m.rotation.z = .7; } return g; }
    g.add(new T.Mesh(hullGeo(L, W), mat(c)));
    if (cv) { part(g, bx(L * .95, .2, W * 1.15), 0x5a6266, 0, .55); part(g, bx(2.4, 2, .7), c, 1, 1.6, W * .45); return g; }
    part(g, bx(L * .42, 1.1, W * .8), 0xa4abad, -L * .04, 1); part(g, bx(.8, 1.3, .6), 0x6e777a, -L * .02, 2.1); part(g, new T.CylinderGeometry(.06, .08, 2.6), 0x4f5a5e, -L * .14, 2.6); part(g, bx(1.2, .35, .12), 0x4f5a5e, -L * .14, 3.9);
    if (u.radome) part(g, new T.SphereGeometry(.32, 12, 8), 0xe8e4dc, L * .18, 2.1); part(g, bx(.6, .35, .5), 0x6e777a, L * .36, .7); return g;
  }
  function flyer(u) {
    if (u.kind === 'sub') return ground(u);
    const g = new T.Group();
    if (u.kind === 'msl') {
      part(g, new T.CylinderGeometry(.035, .035, .6, 8), 0xf2efe8).rotation.z = Math.PI / 2; const n = part(g, new T.ConeGeometry(.035, .12, 8), 0x3d4649, .36); n.rotation.z = -Math.PI / 2;
      const f = new T.Mesh(new T.SphereGeometry(.06, 8, 6), new T.MeshBasicMaterial({ color: 0xffb347 })); f.position.x = -.33; g.add(f); g.scale.setScalar(2.2); return g;
    }
    const big = u.kind === 'prop', c = big ? new T.Color(HEX[u.side]).lerp(new T.Color(0x888070), .4) : HEX[u.side];
    part(g, new T.CylinderGeometry(.09, .13, 1.2, 8), c).rotation.z = Math.PI / 2; part(g, new T.ConeGeometry(.09, .35, 8), c, .77).rotation.z = -Math.PI / 2;
    if (u.kind === 'heli') { part(g, new T.BoxGeometry(1.6, .02, .1), 0x3d4649, 0, .25); part(g, new T.BoxGeometry(.1, .02, 1.6), 0x3d4649, 0, .25); } else part(g, new T.BoxGeometry(.42, .03, big ? 1.6 : .95), c, -.05);
    part(g, new T.BoxGeometry(.25, .35, .03), c, -.5, .17); g.scale.setScalar(big ? 1.6 : 1.2); return g;
  }
  const line = c => { const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(1800), 3)); g.setDrawRange(0, 0); const l = new T.Line(g, new T.LineBasicMaterial({ color: c, transparent: true, opacity: .85 })); l.frustumCulled = false; Sc.add(l); return l; };
  const O = {};
  for (const [id, u] of Object.entries(B.units)) {
    const o = O[id] = { u, objs: [] };
    if (u.pos) { const m = ground(u), h = new T.Group(); h.add(m); const lb = label(plain(u.label || u.short || u.zh), u.star ? CSS.hit : CSS[u.side]); lb.position.y = 6; h.add(lb); h.userData.u = id; o.model = m; o.objs = [h]; Sc.add(h); }
    else { for (let i = 0; i < (u.orbit?.count || 1); i++) { const g = flyer(u); g.userData.u = id; Sc.add(g); o.objs.push(g); } if (u.track && V.trail?.[id] !== 0) o.line = line(u.kind === 'msl' ? 0xf6f1e7 : HEX[u.side]); if (u.label_3d) o.label = label(plain(u.label_3d), u.kind === 'msl' ? CSS.hit : CSS[u.side]); }
  }
  // optional .glb replacements: art/models/<drawing or kind>.glb, nose along +X
  const wants = Object.values(O).map(o => [o, artFile(`models/${o.u.drawing}`) || artFile(`models/${o.u.kind}`)]).filter(x => x[1]);
  if (wants.length) load(ROOT + 'vendor/three/GLTFLoader.js').then(() => { const L = new T.GLTFLoader(); for (const [o, f] of wants) for (const h of o.objs) L.load(f, g => { const old = o.model || h, box = new T.Box3().setFromObject(old), len = box.getSize(new T.Vector3()).length(), n = g.scene; n.traverse(m => { if (m.material && !m.material.userData.lit) { m.material.userData.lit = 1; m.material.metalness = 0; m.material.color.convertLinearToSRGB(); } }); n.scale.setScalar(len / (new T.Box3().setFromObject(n).getSize(new T.Vector3()).length() || 1) / (old.scale.x || 1)); old.clear(); old.add(n); }); }).catch(() => {});
  for (const r of V.rings || []) { const g = new T.BufferGeometry().setFromPoints(Array.from({ length: 181 }, (_, i) => { const a = i / 90 * Math.PI, q = r.nm * NM * SC; return new T.Vector3(Math.cos(a) * q, .3, Math.sin(a) * q); })), l = new T.Line(g, new T.LineBasicMaterial({ color: HEX[r.side], transparent: true, opacity: .5 })), p = w3(...r.at); l.position.set(p[0], 0, p[2]); Sc.add(l); }
  const cv = document.createElement('canvas'); cv.width = cv.height = 64; const cx = cv.getContext('2d'), gr = cx.createRadialGradient(32, 32, 2, 32, 32, 30); gr.addColorStop(0, '#fff'); gr.addColorStop(1, 'rgba(255,255,255,0)'); cx.fillStyle = gr; cx.fillRect(0, 0, 64, 64); const puff = new T.CanvasTexture(cv);
  const burning = Object.values(O).filter(o => o.u.burn);
  for (const o of burning) o.puffs = Array.from({ length: 70 }, () => { const sp = new T.Sprite(new T.SpriteMaterial({ map: puff, transparent: true, depthWrite: false })); sp.visible = false; Sc.add(sp); return sp; });
  const FX = (V.effects || []).map(e => { const m = e.k === 'splash' ? new T.Mesh(new T.CylinderGeometry(.4, 1.2, 1, 12, 1, true), new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, side: T.DoubleSide })) : new T.Mesh(new T.SphereGeometry(1, 16, 12), new T.MeshBasicMaterial({ color: 0xffb347, transparent: true, fog: false })); m.visible = false; Sc.add(m); return { ...e, m, p: w3(...e.at) }; });
  new ResizeObserver(() => { const w = box.clientWidth, h = box.clientHeight; if (!w || !h) return; R.setSize(w, h, false); C.aspect = w / h; C.updateProjectionMatrix(); }).observe(box);
  let drag = null, moved = 0; const ray = new T.Raycaster(), mv = new T.Vector2(), el = R.domElement; el.style.touchAction = 'none';
  el.addEventListener('pointerdown', e => { drag = [e.clientX, e.clientY]; moved = 0; el.setPointerCapture(e.pointerId); });
  el.addEventListener('pointermove', e => { if (!drag) return; const dx = e.clientX - drag[0], dy = e.clientY - drag[1]; moved += Math.abs(dx) + Math.abs(dy); if (moved < 5) return; if (G.cam !== 'free') G.setCam('free'); G.yaw -= dx * .008; G.pitch = clamp(G.pitch + dy * .006, .05, 1.45); drag = [e.clientX, e.clientY]; });
  el.addEventListener('pointerup', e => { const was = drag; drag = null; if (!was || moved >= 5) return; const r = el.getBoundingClientRect(); mv.set((e.clientX - r.left) / r.width * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1); ray.setFromCamera(mv, C); for (const h of ray.intersectObjects(Sc.children, true)) { let o = h.object; while (o && !o.userData.u) o = o.parent; if (o?.visible) { S.pick(o.userData.u, e.clientX, e.clientY); return; } } });
  el.addEventListener('wheel', e => { e.preventDefault(); G.dist = clamp(G.dist * (e.deltaY > 0 ? 1.1 : .9), 6, 600); }, { passive: false });
  G.setCam = c => { G.cam = c; S.onCam(c); };
  G.zoom = k => { if (k === '0') { G.dist = 40; G.setCam('chase'); } else { if (G.cam !== 'free') G.setCam('free'); G.dist = clamp(G.dist * (k === 'in' ? .75 : 1.33), 6, 600); } };
  let html = '';
  G.draw = t => {
    const now = performance.now() / 1000;
    for (const [id, o] of Object.entries(O)) {
      const u = o.u;
      if (u.pos) { const p = fixedPos(u, t), w = w3(p[0], p[1]), h = o.objs[0]; h.position.set(w[0], 0, w[2]); h.visible = !(u.sunk != null && t >= u.sunk); o.w = w; o.model.rotation.y = Math.PI / 2 - headingOf(u, t) * RAD; const k = u.list && t >= u.list[0] ? clamp((t - u.list[0]) / (u.list[1] - u.list[0]), 0, 1) : 0; o.model.rotation.x = k * .5; h.position.y = -k * .6; if (u.kind === 'ship') o.model.position.y = Math.sin(now * 1.3 + w[0]) * .06; continue; }
      if (u.orbit) { o.objs.forEach((g, i) => { const q = orbitAt(u.orbit, t, i * 14); g.visible = !!q; if (!q) return; const w = w3(q[0], q[1], q[2]); g.position.set(...w); g.rotation.y = -(t * (u.orbit.deg_per_min || 6) + i * 14) * RAD - Math.PI / 2; }); continue; }
      const g = o.objs[0], c = at(u.track, t); o.p = null; g.visible = !!c && !(u.sunk != null && t >= u.sunk);
      if (c) { const p = w3(...c); g.position.set(p[0], p[1] + .3, p[2]); const n = w3(...(at(u.track, Math.min(u.track.at(-1)[0], t + .05)) || c)), dx = n[0] - p[0], dz = n[2] - p[2]; if (Math.hypot(dx, dz) > 1e-4) g.rotation.y = Math.atan2(-dz, dx); o.p = p; }
      if (o.label) { o.label.visible = !!c; if (c) o.label.position.set(o.p[0], o.p[1] + (u.kind === 'msl' ? 1 : 2), o.p[2]); }
      if (o.line) { const msl = u.kind === 'msl', a = o.line.geometry.attributes.position.array, end = u.track.at(-1)[0], t0 = Math.max(u.track[0][0], msl ? 0 : t - (V.trail?.[id] ?? 8)); let n = 0; if (t < end + 3) for (let k = t0; k <= Math.min(t, end) && n < 600; k += Math.max(.02, (t - t0) / 590)) { const q = at(u.track, k); if (!q) continue; const p = w3(...q); a.set([p[0], p[1] + .3, p[2]], n * 3); n++; } o.line.geometry.attributes.position.needsUpdate = true; o.line.geometry.setDrawRange(0, n); o.line.visible = n > 1; }
    }
    for (const e of FX) { const a = t - e.t; if (e.k === 'splash') { e.m.visible = a >= 0 && a < 1; if (e.m.visible) { e.m.position.set(e.p[0], a * 4, e.p[2]); e.m.scale.set(1 + a, 1 + a * 8, 1 + a); e.m.material.opacity = .8 * (1 - a); } } else { e.m.visible = a >= 0 && a < 1.2; if (e.m.visible) { const k = a / 1.2; e.m.position.set(e.p[0], 1, e.p[2]); e.m.scale.setScalar(1 + k * 9); e.m.material.opacity = 1 - k; } } }
    for (const o of burning) { const w = o.w || o.p, I = w && t >= o.u.burn[0][0] ? phase(o.u.burn, t)[1] : 0; o.puffs.forEach((p, i) => { p.visible = i < 70 * I; if (!p.visible) return; const l = (now * .35 + i / 70) % 1, f = l < .12; p.material.color.setHex(f ? 0xff8a2a : 0x5f5851); p.material.opacity = f ? .9 : .55 * (1 - l); const sc = f ? 1.2 : 1.5 + l * 9; p.scale.set(sc, sc, 1); p.position.set(w[0] - .4 + Math.sin(i) * .5 + l * 4, 1 + l * 16, w[2] + Math.cos(i * 1.7) * .6 + l * 2); }); }
    const ox = Math.round(C.position.x / 40) * 40, oz = Math.round(C.position.z / 40) * 40; sea.position.set(ox, 0, oz);
    if (!land) { const a = sg.attributes.position.array; for (let i = 0; i < a.length; i += 3) { const x = base[i] + ox, z = base[i + 2] + oz; a[i + 1] = .1 * Math.sin(x * .05 + now * .9) + .07 * Math.sin(z * .07 + now * 1.3) - .05; } sg.attributes.position.needsUpdate = true; }
    const fid = phase(V.focus, t)[1], F = O[fid], fp = F.p || F.w || w3(lon0, lat0), msl = Object.values(O).find(o => o.u.kind === 'msl' && o.p && t < o.u.track.at(-1)[0]);
    if (G.cam === 'chase' && F.p) { const r = F.objs[0].rotation.y, m = F.u.kind === 'msl', back = m ? 6 : 9; C.position.set(fp[0] - Math.cos(r) * back, fp[1] + (m ? 1.4 : 2.2), fp[2] + Math.sin(r) * back); C.lookAt(fp[0] + Math.cos(r) * 12, fp[1], fp[2] - Math.sin(r) * 12); }
    else if (G.cam === 'bridge' && V.bridge) { const w = O[V.bridge].w; C.position.set(w[0], 2.4, w[2] + 2.2); if (msl) C.lookAt(...msl.p); else C.lookAt(w[0] - 100, 1, w[2]); }
    else { const ch = G.cam === 'chase', d = ch ? 32 : G.dist, y = ch ? now * .08 : G.yaw, p = ch ? .3 : G.pitch; C.position.set(fp[0] + Math.cos(y) * Math.cos(p) * d, fp[1] + Math.sin(p) * d, fp[2] + Math.sin(y) * Math.cos(p) * d); C.lookAt(fp[0], fp[1] + 1, fp[2]); }
    for (const l of labels) { l.getWorldPosition(tmp); const d = tmp.distanceTo(C.position), k = clamp(d / 34, .12, 1.4); l.scale.set(12 * k, 2.25 * k, 1); }
    R.render(Sc, C);
    const W = box.clientWidth, H = box.clientHeight, v = new T.Vector3(), placed = []; let h = '';
    for (const a of S.active(t)) { const o = O[a[1]], g = o.objs[0]; if (!g.visible) continue; g.getWorldPosition(v); if (v.distanceTo(C.position) > 700) continue; v.y += o.u.pos ? 4 : 1.5; v.project(C); if (v.z > 1 || Math.abs(v.x) > 1.1 || Math.abs(v.y) > 1.1) continue; const x = (v.x + 1) / 2 * W, y = (1 - v.y) / 2 * H; let by = y - 30; for (let i = 0; i < 6 && placed.some(p => Math.abs(p[0] - x) < 140 && Math.abs(p[1] - by) < 26); i++) by -= 28; placed.push([x, by]); h += `<span class="b3 s-${o.u.kind === 'msl' ? 'hit' : o.u.side}" style="left:${x.toFixed(0)}px;top:${by.toFixed(0)}px">${a[2]}</span>`; }
    if (h !== html) { bub.innerHTML = h; html = h; }
  };
  return G;
}
