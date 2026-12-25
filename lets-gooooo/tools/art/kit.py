"""kit.py — small modelling kit on top of Blender's bpy. Units are metres, nose / bow toward +X, up is +Z.
Shapes are collected per material and turned into one mesh each, so a ship with 200 parts still renders in seconds."""
import bpy, bmesh, math, os
from contextlib import contextmanager
from mathutils import Vector as V, Matrix
from PIL import Image, ImageEnhance
import numpy as np

# name: (sRGB colour, mottling 0-1, roughness, metal, optional second camouflage colour)
MAT = {
 'navy': ('8a9498', .12, .7, 0), 'navyd': ('6d777b', .12, .7, 0), 'deck': ('565d5f', .15, .9, 0), 'rn': ('97a3a8', .1, .7, 0), 'rndeck': ('5c6a62', .15, .9, 0), 'flight': ('4a4f52', .2, .95, 0),
 'boot': ('26282a', .1, .8, 0), 'red': ('8a3328', .15, .8, 0), 'white': ('eceae2', .06, .6, 0), 'cream': ('d8d2c0', .08, .7, 0), 'black': ('232527', .15, .7, 0), 'glass': ('1c2c38', .0, .15, 0), 'canopy': ('2d4452', .0, .1, .3),
 'steel': ('8d8f8e', .15, .45, .5), 'gun': ('4b4f52', .15, .5, .5), 'rubber': ('26261f', .15, .95, 0), 'copper': ('b0703a', .2, .4, .7), 'brass': ('b4924a', .15, .4, .6), 'orange': ('d9622b', .1, .7, 0), 'yellow': ('d8ac3a', .1, .7, 0),
 'green': ('5d6640', .22, .8, 0), 'olive': ('6b6a48', .2, .8, 0), 'nato': ('56643f', .1, .8, 0, '3a3128'), 'sand': ('b79f74', .15, .85, 0), 'sandd': ('97815a', .15, .85, 0), 'brick': ('525c37', .2, .85, 0),
 'jet': ('8e9aa2', .1, .6, 0), 'jetd': ('6b7780', .1, .6, 0), 'jetb': ('7f97a6', .1, .6, 0, '9fb0b8'), 'roc': ('8a979c', .1, .6, 0, '768489'), 'radome': ('b9bab4', .05, .6, 0), 'desert': ('c2a57c', .1, .8, 0, '8f6f4c'), 'ednavy': ('46525c', .12, .6, 0),
 'sub': ('3b4144', .15, .75, 0), 'subd': ('2a2e30', .15, .8, 0), 'conc': ('b5ab98', .15, .95, 0), 'dirt': ('a48b63', .25, 1, 0), 'wood': ('7a5636', .2, .9, 0), 'panel': ('5b7f8c', .05, .5, 0), 'screen': ('58c2c4', .0, .3, 0), 'army': ('4d5238', .15, .8, 0),
 'jungle': ('5f6b47', .1, .8, 0, '86714f'), 'metal': ('b4bbbd', .06, .4, .45), 'stealth': ('3d4246', .05, .6, 0),
}
SEG, MINR, T, BUF, MARK = 1.0, 0.0, Matrix(), {}, {}
lin = lambda h: tuple(((c / 255) / 12.92 if c <= 10 else ((c / 255 + .055) / 1.055) ** 2.4) for c in bytes.fromhex(h))

THREADS = 0
def start(size, seg=1.0):
    """Clear the scene. `size` is the model's length: details thinner than about a pixel are fattened to stay visible."""
    global SEG, MINR, T, BUF, MARK
    SEG, MINR, T, BUF, MARK = seg, size / 200 * .42, Matrix(), {}, {}
@contextmanager
def at(x=0, y=0, z=0, yaw=0, pitch=0, roll=0, s=1):
    global T
    old = T; T = T @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(-math.radians(pitch), 4, 'Y') @ Matrix.Rotation(math.radians(roll), 4, 'X') @ Matrix.Scale(s, 4)
    try: yield
    finally: T = old
def mark(name, x=0, y=0, z=0): MARK.setdefault(name, []).append(tuple(T @ V((x, y, z))))
def add(m, v, f):
    b = BUF.setdefault(m, ([], [])); o = len(b[0]); b[0].extend(T @ V(p) for p in v); b[1].extend([o + i for i in q] for q in f)
def segs(n): return max(6, int(n * SEG))
def rings(m, R, cap=True):
    """Skin a list of equal-length closed rings."""
    n = len(R[0]); f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(R) - 1) for j in range(n)]
    if cap: f += [tuple(range(n)), tuple(range((len(R) - 1) * n, len(R) * n))]
    add(m, [p for r in R for p in r], f)
def box(x, y, z, a, b, c, m): rings(m, [[(x + i * a / 2, y + j * b / 2, z + k * c / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for k in (-1, 1)])
def blk(x0, x1, w, z0, z1, m, f=0, b=0, s=0, y=0):
    """Deckhouse: base x0..x1 by w wide; the top is pulled in by f (front), b (back) and s (each side)."""
    rings(m, [[(x0, y - w / 2, z0), (x1, y - w / 2, z0), (x1, y + w / 2, z0), (x0, y + w / 2, z0)], [(x0 + b, y - w / 2 + s, z1), (x1 - f, y - w / 2 + s, z1), (x1 - f, y + w / 2 - s, z1), (x0 + b, y + w / 2 - s, z1)]])
def cyl(p, q, r, m, r2=None, n=18, fat=True):
    p, q = V(p), V(q); d = (q - p).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); r2 = r if r2 is None else r2
    if fat: r = max(r, MINR); r2 = max(r2, MINR * .6)
    n = segs(n); rings(m, [[c + (u * math.cos(k * math.tau / n) + w * math.sin(k * math.tau / n)) * t for k in range(n)] for c, t in ((p, r), (q, r2))])
def body(st, m, n=22):
    """Fuselage from stations (x, half width, half height, centre z, squareness)."""
    n = segs(n); R = []
    for s in st:
        x, a, b, zc, p = (*s, 0, 2)[:5] if len(s) == 3 else (*s, 2)[:5]; g = 2 / p; R.append([(x, a * math.copysign(abs(math.cos(t)) ** g, math.cos(t)), zc + b * math.copysign(abs(math.sin(t)) ** g, math.sin(t))) for t in (k * math.tau / n for k in range(n))])
    rings(m, R)
def prism(xz, y0, y1, m, s=0):
    """Side profile extruded across the beam."""
    rings(m, [[(x, y, z) for x, z in xz] for y in (y0, y1)])
def plan(xy, z0, z1, m): rings(m, [[(x, y, z) for x, y in xy] for z in (z0, z1)])
def _rib(r, ax):
    x0, x1, y, z, t = r; t = max(t, MINR * 1.1) / 2; c = x0 - x1; S = [(x0, 0), (x0 - .25 * c, t), (x1 + .3 * c, t), (x1, t * .3), (x1, -t * .3), (x1 + .3 * c, -t), (x0 - .25 * c, -t)]
    return [(a, y, z + b) if ax == 'z' else (a, y + b, z) for a, b in S]
def fin(a, b, m): rings(m, [_rib(a, 'y'), _rib(b, 'y')])
def wing(a, b, m): rings(m, [_rib(a, 'z'), _rib(b, 'z')])
def wings(a, b, m):
    """Both sides. A rib is (leading x, trailing x, y, z, thickness)."""
    for s in (-1, 1): wing((a[0], a[1], s * a[2], *a[3:]), (b[0], b[1], s * b[2], *b[3:]), m)
def cross(xr0, xr1, xt0, xt1, r, h, t, m, n=4, a0=45, tip=None):
    """n fins around the X axis from radius r to r+h."""
    for k in range(n):
        with at(roll=a0 + k * 360 / n): fin((xr0, xr1, 0, r * .7, t), (xt0, xt1, 0, r + h, t * .6), m)
def sph(x, y, z, r, m, rz=None, half=False, n=18):
    n = segs(n); k = max(5, n // 2); rz = rz or r; a0 = 0 if half else -math.pi / 2
    rings(m, [[(x + max(.001, math.cos(a)) * r * math.cos(j * math.tau / n), y + max(.001, math.cos(a)) * r * math.sin(j * math.tau / n), z + rz * math.sin(a)) for j in range(n)] for a in (a0 + (math.pi / 2 - a0) * i / k for i in range(k + 1))])
def tube(pts, r, m, n=8):
    for a, b in zip(pts, pts[1:]): cyl(a, b, r, m, n=n)
def dish(r, m='navyd', deep=.35):
    """Reflector facing +X, centred on the origin."""
    cyl((-r * deep, 0, 0), (0, 0, 0), r * .3, m, r); cyl((0, 0, 0), (r * .55, 0, 0), r * .07, 'gun'); box(-r * deep, 0, 0, r * .35, r * .6, r * .7, m)
def lattice(z0, z1, w0, w1, m='navyd', bays=4, r=.12, legs=4):
    L = [[(math.cos(k * math.tau / legs + math.pi / 4) * w, math.sin(k * math.tau / legs + math.pi / 4) * w, z) for k in range(legs)] for w, z in ((w0 + (w1 - w0) * i / bays, z0 + (z1 - z0) * i / bays) for i in range(bays + 1))]
    for a, b in zip(L, L[1:]):
        for k in range(legs): cyl(a[k], b[k], r, m, n=6); cyl(a[k], b[(k + 1) % legs], r * .7, m, n=6)
def tyre(x, y, z, r, w, hub='army'):
    s = 1 if y > 0 else -1; cyl((x, y - s * w / 2, z), (x, y + s * w / 2, z), r, 'rubber', n=24); cyl((x, y, z), (x, y + s * (w / 2 + .02), z), r * .58, hub, n=18); cyl((x, y, z), (x, y + s * (w / 2 + .05), z), r * .2, 'gun', n=10)
def belt(xf, xr, zf, zr, R, y, w, road, rw, m, lift=0, skirt=None, bot=(None, None)):
    """Tracked running gear on one side; `road` lists road-wheel x positions."""
    s = 1 if y > 0 else -1; bf, br = bot[0] or road[0] + .2, bot[1] or road[-1] - .2; P = [(xf + R * math.sin(a), zf + R * math.cos(a)) for a in (math.pi * i / 10 * .82 for i in range(11))] + [(bf, .05), (br, .05)] + [(xr - R * math.sin(a), zr + R * math.cos(a)) for a in (math.pi * .82 * (1 - i / 10) for i in range(11))]
    P.append(P[0]); step = .16 / SEG; acc = 0
    for a, b in zip(P, P[1:]):
        d = math.dist(a, b); g = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        while acc < d:
            t = acc / d
            with at(a[0] + (b[0] - a[0]) * t, y, a[1] + (b[1] - a[1]) * t, pitch=g): box(0, 0, 0, step * .84, w, .06, 'gun')
            acc += step
        acc -= d
    for x in road:
        cyl((x, y - s * w * .3, rw + .08), (x, y + s * w * .42, rw + .08), rw, 'rubber', n=24); cyl((x, y, rw + .08), (x, y + s * w * .45, rw + .08), rw * .78, m, n=20); cyl((x, y, rw + .08), (x, y + s * w * .53, rw + .08), rw * .3, m, n=12)
    for x, z in ((xf, zf), (xr, zr)): cyl((x, y - s * w * .3, z), (x, y + s * w * .42, z), R * .84, m, n=20); cyl((x, y, z), (x, y + s * w * .5, z), R * .35, 'gun', n=12)

def _material(n, plain=False):
    h, amp, rough, metal, *cam = MAT[n]; c = lin(h); m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Base Color'].default_value = (*c, 1)
    if plain or not amp: return m
    N, R, C = t.nodes.new('ShaderNodeTexNoise'), t.nodes.new('ShaderNodeValToRGB'), t.nodes.new('ShaderNodeTexCoord'); size = MINR / .42 * 200; N.inputs['Scale'].default_value = (9 if cam else 26) / size; N.inputs['Detail'].default_value = 2 if cam else 6
    e = R.color_ramp.elements; e[0].position, e[1].position = (.5, .53) if cam else (.32, .68); e[0].color = (*(lin(cam[0]) if cam else [x * (1 - amp) for x in c]), 1); e[1].color = (*(c if cam else [min(1, x * (1 + amp)) for x in c]), 1)
    t.links.new(C.outputs['Object'], N.inputs['Vector']); t.links.new(N.outputs[0], R.inputs[0]); t.links.new(R.outputs[0], b.inputs['Base Color']); return m
def realise(plain=False):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    for n, (v, f) in BUF.items():
        d = bpy.data.meshes.new(n); d.from_pydata(v, [], f); bm = bmesh.new(); bm.from_mesh(d); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for q in bm.faces: q.smooth = True
        if plain: bmesh.ops.triangulate(bm, faces=bm.faces)
        bm.to_mesh(d); bm.free(); d.set_sharp_from_angle(angle=math.radians(38)); d.materials.append(_material(n, plain)); sc.collection.objects.link(bpy.data.objects.new(n, d))
    return sc
def shoot(az, el, w=200, h=100, ss=5, samples=16, roll=0, path='/tmp/r.png'):
    """Orthographic render framed on the model. Returns an RGBA image and a function that projects a 3D point to 0-1 image coordinates."""
    sc = bpy.context.scene
    for o in [o for o in sc.objects if o.type in ('LIGHT', 'CAMERA')]: bpy.data.objects.remove(o)
    a, e = math.radians(az), math.radians(el); d = V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); q = (-d).to_track_quat('-Z', 'Y').to_matrix() if abs(el) < 89 else Matrix.Identity(3)
    q = q @ Matrix.Rotation(math.radians(roll), 3, 'Z'); r, u = q @ V((1, 0, 0)), q @ V((0, 1, 0)); P = np.array([p for v, _ in BUF.values() for p in v]); X, Y, Z = P @ np.array(r), P @ np.array(u), P @ np.array(d)
    sx, sy = np.ptp(X), np.ptp(Y); px = max(sx / w, sy / h); gw, gh = math.ceil(sx / px) + 2, math.ceil(sy / px) + 2; cx, cy = (X.max() + X.min()) / 2, (Y.max() + Y.min()) / 2
    cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; cam.type = 'ORTHO'; far = float(np.ptp(Z)) + 20; cam.clip_end = far * 3; co.location = r * cx + u * cy + d * (float(Z.max()) + 10); co.rotation_mode = 'QUATERNION'; co.rotation_quaternion = q.to_quaternion(); cam.ortho_scale = max(gw, gh) * px
    def sun(az, el, en, c):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = en; l.color = c; l.angle = .06; o = bpy.data.objects.new('s', l); g, k = math.radians(az), math.radians(el); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = V((math.cos(g) * math.cos(k), math.sin(g) * math.cos(k), math.sin(k))).to_track_quat('Z', 'Y'); sc.collection.objects.link(o)
    sun(-115, 46, 4.4, (1, .94, .84)); sun(15, 25, 1.3, (.75, .85, 1))
    w_ = bpy.data.worlds.new('w'); sc.world = w_; w_.use_nodes = True; bg = w_.node_tree.nodes['Background']; bg.inputs[0].default_value = (.6, .7, .82, 1); bg.inputs[1].default_value = .6
    sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.render.threads_mode, sc.render.threads = ('FIXED', THREADS) if THREADS else ('AUTO', 1); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.render.film_transparent = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = gw * ss, gh * ss, 100; sc.render.filepath = path; bpy.ops.render.render(write_still=True); im = Image.open(path).convert('RGBA'); im.load()
    return im, lambda p: (((V(p).dot(r) - cx) / px + gw / 2) / gw, (gh / 2 - (V(p).dot(u) - cy) / px) / gh)
def pack(path, size, az, el):
    """Write the scene for weapons/spin.js: gzip of 'LGM1', header length, JSON header, then per material int16 positions, uint32 indices, int8 normals."""
    import gzip, json, struct
    M = []
    for o in [o for o in bpy.context.scene.objects if o.type == 'MESH']:
        d = o.data; d.calc_loop_triangles(); nl = len(d.loops); vi, co, no, tr = np.empty(nl, 'i4'), np.empty(len(d.vertices) * 3, 'f4'), np.empty(nl * 3, 'f4'), np.empty(len(d.loop_triangles) * 3, 'i4')
        d.loops.foreach_get('vertex_index', vi); d.vertices.foreach_get('co', co); d.corner_normals.foreach_get('vector', no); d.loop_triangles.foreach_get('loops', tr); M.append((o.name.split('.')[0], co.reshape(-1, 3)[vi], no.reshape(-1, 3), tr))
    A = np.concatenate([p for _, p, _, _ in M]); c = (A.max(0) + A.min(0)) / 2; h = float(np.ptp(A, axis=0).max() / 2); parts, P, I, N = [], [], [], []
    for n, p, q, t in M:
        k, inv = np.unique(np.hstack([np.round((p - c) / h * 32767), np.round(q * 127)]).astype('<i2'), axis=0, return_inverse=True); t = inv.reshape(-1)[t].reshape(-1, 3); t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])].astype('<u4'); m = MAT[n]
        parts.append({'v': len(k), 'i': t.size, 'c': m[0], 'a': m[1], 'r': m[2], 'm': m[3], **({'k': m[4]} if len(m) > 4 else {})}); P.append(k[:, :3].tobytes()); I.append(t.tobytes()); N.append(k[:, 3:].astype('i1').tobytes())
    head = json.dumps({'h': round(h, 4), 'size': size, 'az': az, 'el': el, 'parts': parts}, separators=(',', ':')).encode(); head += b' ' * (-len(head) % 4); pos = b''.join(P); pos += bytes(-len(pos) % 4)
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'wb').write(gzip.compress(b'LGM1' + struct.pack('<I', len(head)) + head + pos + b''.join(I) + b''.join(N), 9, mtime=0))
def etch(rects, m='gun'):
    """Outline rectangles (x0, x1, y0, y1) on whatever surface is seen from below."""
    from mathutils.bvhtree import BVHTree
    v = [V(p) for b in BUF.values() for p in b[0]]; f, o = [], 0
    for a, b in BUF.values(): f += [[o + i for i in q] for q in b]; o += len(a)
    B = BVHTree.FromPolygons(v, f); lo = min(p.z for p in v) - 1; w = MINR * .9
    for x0, x1, y0, y1 in rects:
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            Q = []
            for i in range(9): x, y = a[0] + (b[0] - a[0]) * i / 8, a[1] + (b[1] - a[1]) * i / 8; hit = B.ray_cast(V((x, y, lo)), V((0, 0, 1)))[0]; Q.append(hit and (x, y, hit.z))
            for p, q in zip(Q, Q[1:]):
                if p and q and abs(p[2] - q[2]) < .5: cyl(p, q, w * .5, m, n=5, fat=False)
def glb(path): bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True, export_apply=True, use_selection=False)

def pixel(im, w, h=None, colours=32, contrast=1.25, sat=1.3, outline=True):
    """Shrink a render to w pixels, cut it to a small palette and add a one-pixel outline."""
    h = h or max(1, round(im.height * w / im.width)); a = np.asarray(im).astype('float32'); al = a[..., 3:] / 255; pre = np.dstack([a[..., :3] * al, a[..., 3]]); s = np.dstack([np.asarray(Image.fromarray(pre[..., k]).resize((w, h), Image.BOX)) for k in range(4)])
    m = s[..., 3] > 100; n = np.pad(m, 1).astype(int); m &= sum(n[1 + y:m.shape[0] + 1 + y, 1 + x:m.shape[1] + 1 + x] for x in (-1, 0, 1) for y in (-1, 0, 1)) > 2; c = Image.fromarray((s[..., :3] * 255 / np.maximum(s[..., 3:], 1)).clip(0, 255).astype('uint8')); c = ImageEnhance.Color(ImageEnhance.Contrast(c).enhance(contrast)).enhance(sat)
    pal = Image.fromarray(np.asarray(c)[m][None]).quantize(colours, Image.Quantize.MEDIANCUT, kmeans=4); o = np.dstack([np.asarray(c.quantize(palette=pal, dither=0).convert('RGB')), m * 255]).astype('uint8')
    if not outline: return Image.fromarray(o)
    M = np.pad(o, ((1, 1), (1, 1), (0, 0))); k = M[..., 3] > 0; e = np.zeros_like(k); e[1:] |= k[:-1]; e[:-1] |= k[1:]; e[:, 1:] |= k[:, :-1]; e[:, :-1] |= k[:, 1:]; M[e & ~k] = (30, 24, 20, 255); return Image.fromarray(M)
def save(im, path, k):
    """Nearest-neighbour upscale, stored as a palette PNG."""
    im = im.resize((im.width * k, im.height * k), Image.NEAREST); os.makedirs(os.path.dirname(path), exist_ok=True); im.quantize(64, Image.Quantize.FASTOCTREE).save(path, optimize=True)
