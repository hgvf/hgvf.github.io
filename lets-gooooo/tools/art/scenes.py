"""Battle pictures in pixel art: covers, hit close-ups and the explosion strip.
  python scenes.py [cover hit fx cut] [--only battle-id]      renders sprites once and keeps them in .cache/
Covers are 400×200 pixels ×4, hit close-ups 250×130 ×4 (waterline at y=82, i.e. 330 on the page)."""
import json, math, os, random, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.join(HERE, '..', '..', 'art'); CACHE = os.path.join(HERE, '.cache')
BLACK = (30, 24, 20)

# ---------- sprites ----------
def render(name, az, el, roll=0, full=False, ss=1400):
    """Full-size render of a model from any side, plus the picture positions of its marks and ends."""
    key = f'{CACHE}/{name}_{az}_{el}_{roll}_{int(full)}'
    if not os.path.exists(key + '.json'):
        import kit, ships, gear, land_air
        kit.THREADS = int(os.environ.get('ART_THREADS', 0)); M = {**land_air.MODELS, **ships.MODELS, **gear.MODELS}; m = M[name]; ships.FULL = full; os.makedirs(CACHE, exist_ok=True)
        kit.start(m['size']); m['fn'](); kit.realise(); ships.FULL = False; im, pr = kit.shoot(az, el, w=200, h=200, ss=ss // 200, samples=14, roll=roll, path=tempfile.mkdtemp() + '/r.png'); im.save(key + '.png')
        s = m['size'] / 2; json.dump({**{k: [[float(c) for c in pr(p)] for p in v] for k, v in kit.MARK.items()}, 'stern': [[float(c) for c in pr((-s, 0, 0))]], 'bow': [[float(c) for c in pr((s, 0, 0))]]}, open(key + '.json', 'w'))
    return Image.open(key + '.png').convert('RGBA'), json.load(open(key + '.json'))
def sprite(name, az, el, w, roll=0, flip=False, tint=None, k=1, rot=0, full=False):
    """Pixel sprite w pixels wide."""
    import kit
    im, mk = render(name, az, el, roll, full)
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True); im = im.crop(im.getbbox())
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    s = kit.pixel(im, w)
    if tint: a = np.asarray(s).astype('float32'); a[..., :3] = (a[..., :3] * (1 - k) + a[..., :3] * np.array(tint) / 255 * k).clip(0, 255); s = Image.fromarray(a.astype('uint8'))
    return s
def put(c, s, x, y, clip=None):
    """Paste sprite s with its top-left corner at x, y; clip hides everything below that row."""
    if clip is not None and y + s.height > clip: s = s.crop((0, 0, s.width, max(0, clip - y)))
    c.alpha_composite(s.crop((max(0, -x), max(0, -y), s.width, s.height)), (max(0, x), max(0, y))) if s.height else None

# ---------- painted backgrounds ----------
B4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16
def ramp(w, h, cols, power=1):
    """Vertical colour ramp with ordered dithering between neighbouring colours."""
    v = (np.arange(h) / max(1, h - 1))[:, None] ** power * (len(cols) - 1); t = np.tile(B4, (h // 4 + 1, w // 4 + 1))[:h, :w]; i = np.minimum((np.floor(v) + ((v % 1) > t)).astype(int), len(cols) - 1)
    return Image.fromarray(np.array(cols, 'uint8')[i]).convert('RGBA')
def noise(w, h, scale, seed):
    r = np.random.RandomState(seed); o = np.zeros((h, w))
    for k in range(3): s = max(1, scale >> k); g = r.rand(h // s + 2, w // s + 2); o += np.asarray(Image.fromarray((g * 255).astype('uint8')).resize((w + s, h + s), Image.BICUBIC))[:h, :w] / 255 / 2 ** k
    return o / 1.75
def clouds(c, y0, y1, cols, seed, cover=.5, stretch=4):
    h = y1 - y0; n = noise(c.width // stretch, h, 14, seed); n = np.asarray(Image.fromarray((n * 255).astype('uint8')).resize((c.width, h), Image.BILINEAR)) / 255; e = 1 - np.abs(np.linspace(-1, 1, h))[:, None] ** 2; v = n * (.55 + .45 * e); px = c.load()
    for i, col in enumerate(cols):
        m = v > 1 - cover + i * .055
        for y, x in zip(*np.nonzero(m)): px[int(x), y0 + int(y)] = col
def disc(c, x, y, r, col): ImageDraw.Draw(c).ellipse((x - r, y - r, x + r, y + r), fill=col)
def sea(c, y0, cols, light, seed=1, glint=None):
    """Sea from row y0 down: wave dashes grow towards the viewer. glint=(x, colour) adds a sun or fire reflection."""
    c.paste(ramp(c.width, c.height - y0, cols), (0, y0)); d = ImageDraw.Draw(c); r = random.Random(seed); H = c.height - y0
    for y in range(y0 + 1, c.height):
        t = (y - y0) / H; n = int(c.width / 26 * (1.3 - t * .7))
        for _ in range(n): x = r.randrange(-10, c.width); L = int(2 + t * 14 * r.random() + 1); d.line((x, y, x + L, y), light if r.random() < .28 else cols[min(len(cols) - 1, int(t * len(cols)) + 1)] if r.random() < .5 else cols[max(0, int(t * len(cols)) - 1)])
    if glint:
        for y in range(y0, c.height):
            t = (y - y0) / H; w = 5 + t * 30
            for _ in range(int(4 - t * 2)): x = glint[0] + r.gauss(0, 1) * w * .5; L = 2 + r.random() * 6; d.line((x, y, x + L, y), glint[1])
def wake(c, x0, x1, y, col=(226, 236, 236), seed=3, h=3, drop=0):
    """Foam along the waterline; drop = how much lower the right end is."""
    d = ImageDraw.Draw(c); r = random.Random(seed)
    for x in range(int(x0), int(x1)):
        for k in range(h):
            if r.random() < .62 - k * .16: d.point((x, y + k + round(drop * (x - x0) / max(1, x1 - x0))), col)
def smoke(c, x, y, h, w0, w1, drift, cols, seed=5, n=None, fire=0):
    """Rising smoke made of shaded puffs; fire > 0 lights the lowest part."""
    d = ImageDraw.Draw(c); r = random.Random(seed); n = n or int(h * 1.4)
    P = sorted(((r.random() ** .85, r.gauss(0, 1), r.random()) for _ in range(n)), key=lambda p: -p[0])
    for t, g, q in P:
        cx, cy, R = x + drift * t ** 1.3 + g * (w0 + (w1 - w0) * t) * .28, y - h * t, (w0 + (w1 - w0) * t) * (.22 + .2 * q); i = 0 if g > .35 else 1 if g > -.5 else 2; col = cols[min(i, len(cols) - 1)]
        d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=col); d.ellipse((cx - R, cy - R, cx + R * .35, cy + R * .2), fill=cols[min(i + 1, len(cols) - 1)])
    if fire: flames(c, x, y + 2, w0 * 1.25, h * fire, seed)
def flames(c, x, y, w, h, seed=1):
    d = ImageDraw.Draw(c); r = random.Random(seed)
    for col, k in (((186, 52, 24), 1), ((236, 110, 34), .74), ((255, 190, 72), .46), ((255, 244, 200), .22)):
        for i in range(max(3, int(w / 2.2))): X = x + (i / max(1, int(w / 2.2) - 1) - .5) * w * k * 1.1; hh = h * k * (.45 + .75 * r.random()) * (1 - abs((X - x) / (w * .75)) ** 2 * .7); R = max(1, w * .1 * k + .6); d.polygon([(X - R, y), (X + r.uniform(-1, 1) * R, y - hh), (X + R, y)], fill=col)
def boom(c, x, y, R, seed=1, parts=26):
    d = ImageDraw.Draw(c); r = random.Random(seed)
    for col, k in (((120, 44, 28), 1.12), ((206, 70, 28), 1), ((244, 134, 42), .8), ((255, 206, 92), .56), ((255, 248, 214), .32)):
        for i in range(parts): a = r.random() * math.tau; q = r.random() * R * .62 * k; s = R * .4 * k * (.6 + .5 * r.random()); X, Y = x + math.cos(a) * q, y + math.sin(a) * q * .85; d.ellipse((X - s, Y - s, X + s, Y + s), fill=col)
def trail(c, pts, col, w=1, fade=None, seed=2):
    """Smoke or tracer line through points; fade grows puffs towards the start."""
    for _ in range(3 if len(pts) > 2 else 0): pts = [pts[0]] + [q for (a, b), (e, f) in zip(pts, pts[1:]) for q in ((a * .75 + e * .25, b * .75 + f * .25), (a * .25 + e * .75, b * .25 + f * .75))] + [pts[-1]]
    d = ImageDraw.Draw(c); r = random.Random(seed); P = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]): n = int(max(abs(x1 - x0), abs(y1 - y0), 1)); P += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    for i, (x, y) in enumerate(P): q = 1 - i / len(P); R = w * (.5 + (fade or 0) * q) / 1; j = r.uniform(-1, 1) * R * .4; d.ellipse((x - R, y - R + j, x + R, y + R + j), fill=col if r.random() > .25 or not fade else tuple(min(255, v + 18) for v in col[:3]))
def out(im, path, k=4, colours=128):
    os.makedirs(os.path.dirname(path), exist_ok=True); im = im.resize((im.width * k, im.height * k), Image.NEAREST); im.quantize(colours, Image.Quantize.FASTOCTREE, dither=0).save(path, optimize=True) if im.mode == 'RGBA' else im.quantize(colours, dither=0).save(path, optimize=True); print('ok', os.path.relpath(path, ART), flush=True)

# ---------- covers ----------
W, H = 400, 200
def cover_sheffield():
    c = ramp(W, H, [(58, 78, 104), (92, 114, 136), (138, 154, 162), (186, 186, 172), (222, 206, 172)], .9); clouds(c, 6, 74, [(110, 128, 146), (150, 160, 166), (190, 190, 182)], 4, .62); clouds(c, 60, 100, [(166, 164, 156), (206, 194, 168)], 9, .5, 6)
    sea(c, 104, [(96, 122, 132), (62, 92, 110), (40, 68, 90), (28, 50, 72)], (150, 172, 176), 2); s = sprite('type42', -62, 5, 196, tint=(238, 232, 224), k=1); smoke(c, 262, 86, 92, 14, 58, 96, [(44, 40, 42), (66, 60, 60), (92, 84, 80)], 8, 190); put(c, s, 166, 126 - s.height + 5, 126); flames(c, 262, 101, 22, 22, 4); smoke(c, 262, 90, 30, 9, 20, 16, [(44, 40, 42), (66, 60, 60), (92, 84, 80)], 3, 26); wake(c, 158, 364, 121, drop=5)
    m = sprite('exocet-am39', -100, 4, 30, rot=0); put(c, m, 92, 124); trail(c, [(20, 134), (91, 129)], (232, 228, 214), 1.1, 2.6); boom(c, 91, 129, 3.5, 3, 8)
    put(c, sprite('super-etendard', -58, -24, 132, rot=8), 8, 20); put(c, sprite('super-etendard', -62, -14, 38, tint=(196, 206, 220), k=1, rot=5), 150, 14); return c
def cover_belgrano():
    c = ramp(W, H, [(70, 78, 92), (104, 110, 120), (146, 148, 148), (184, 180, 168)], .9); clouds(c, 0, 66, [(84, 90, 102), (120, 124, 130), (156, 156, 154)], 12, .72); r = random.Random(4); d = ImageDraw.Draw(c)
    g = sprite('ara-general-belgrano', -90, 3, 250, tint=(226, 228, 232), k=1, full=True); dd = sprite('_sumner', -78, 3, 62, tint=(190, 198, 208), k=1); sea(c, 88, [(98, 116, 126), (74, 96, 110)], (164, 176, 178), 3); put(c, dd, 14, 91 - dd.height, 90); wake(c, 12, 78, 90, h=1)
    U = ramp(W, H - 104, [(52, 92, 112), (34, 72, 96), (22, 52, 78), (14, 36, 60), (10, 26, 46)]); c.paste(U, (0, 104)); wl = 104
    for x in range(W): y = wl + round(1.4 * math.sin(x * .16) + .8 * math.sin(x * .37 + 1)); d.line((x, 100, x, y), (84, 108, 120)); d.point((x, y), (196, 212, 212)); d.point((x, y + 1), (110, 146, 158))
    for i in range(7): x = 40 + i * 58; [d.point((x + k // 2 + q, 108 + k), (62, 104, 124)) for k in range(0, 60) for q in range(0, 9, 2) if (k + q) % 3 == 0]
    hw = json.load(open(f'{CACHE}/ara-general-belgrano_-90_3_0_1.json')); y = round(wl - (hw['stern'][0][1] + hw['bow'][0][1]) / 2 * g.height); put(c, g, 142, y); wake(c, 142, 392, 103, h=2)
    put(c, sprite('churchill', -52, 6, 126, tint=(150, 186, 206), k=1), 4, 150)
    for (a, b), w in (((134, 176), 34), ((176, 160), 26), ((214, 146), 20)): t = sprite('_torpedo', -74, 2, w, rot=17); put(c, t, a, b - 8); trail(c, [(a - 42, b + 14), (a + 1, b + t.height - 11)], (150, 190, 204), .7, 1.4, a)
    return c
def cover_latakia():
    c = ramp(W, H, [(10, 16, 36), (16, 26, 52), (28, 42, 72), (52, 62, 88), (84, 82, 96)], 1.1); d = ImageDraw.Draw(c); r = random.Random(7); [d.point((r.randrange(W), r.randrange(80)), r.choice([(230, 232, 220), (150, 160, 180), (110, 122, 150)])) for _ in range(130)]; disc(c, 60, 34, 11, (238, 232, 208)); disc(c, 65, 31, 10, (16, 26, 52)); clouds(c, 44, 96, [(38, 48, 76), (54, 62, 88)], 6, .5, 6)
    X = [(0, 100), (30, 94), (70, 97), (120, 90), (170, 94), (230, 88), (290, 93), (340, 90), (400, 95), (400, 106), (0, 106)]; d.polygon(X, fill=(20, 24, 40)); [d.point((r.randrange(150, 400), r.randrange(97, 104)), r.choice([(255, 214, 120), (255, 240, 190), (236, 150, 70)])) for _ in range(70)]
    sea(c, 104, [(34, 48, 78), (22, 34, 62), (14, 24, 48), (8, 16, 36)], (70, 90, 122), 5, (318, (240, 150, 62)))
    k = sprite('_komar', -112, 5, 64, tint=(120, 122, 150), k=1); smoke(c, 322, 100, 78, 9, 40, -46, [(26, 24, 34), (44, 38, 46), (74, 56, 56)], 4, 120); put(c, k, 288, 112 - k.height + 2, 112); boom(c, 322, 98, 19, 5)
    s = sprite('saar3-class', -58, 8, 210, tint=(152, 164, 200), k=1); put(c, s, 14, 176 - s.height, 173); wake(c, 10, 222, 159, (190, 206, 224), h=4, drop=12); f = sprite('osa-class', -66, 5, 58, tint=(120, 130, 165), k=1, flip=True); put(c, f, 214, 119 - f.height, 118); wake(c, 212, 276, 117, (150, 166, 190), h=1)
    boom(c, 48, 132, 10, 3, 14); trail(c, [(50, 130), (112, 74), (170, 62), (238, 70)], (150, 150, 168), 1.4, 2.2); g = sprite('_gabriel', -80, -6, 26, rot=-9); put(c, g, 236, 64); boom(c, 236, 69, 3, 1, 6)
    trail(c, [(276, 112), (252, 60), (196, 34), (130, 30)], (120, 112, 128), 1.2, 1.8); put(c, sprite('_styx', -100, -4, 24, flip=True, rot=-2, tint=(190, 190, 214), k=1), 110, 25); [(disc(c, x, y, 2, (255, 246, 210)), trail(c, [(x + 1, y + 14), (x, y + 2)], (180, 170, 170), .6)) for x, y in ((40, 62), (74, 50), (22, 78))]; return c
def cover_opera():
    c = ramp(W, H, [(74, 86, 132), (134, 112, 140), (206, 136, 118), (240, 172, 108), (252, 210, 138)], .95); disc(c, 306, 108, 19, (255, 236, 176)); clouds(c, 40, 92, [(214, 140, 118), (244, 178, 120)], 3, .46, 7); d = ImageDraw.Draw(c); G = ramp(W, 80, [(196, 146, 92), (172, 122, 76), (146, 100, 62), (120, 82, 54)]); c.paste(G, (0, 120)); r = random.Random(3)
    d.polygon([(0, 121), (60, 116), (130, 119), (220, 115), (300, 119), (400, 114), (400, 124), (0, 124)], fill=(168, 118, 88)); [d.line((x, y, x + r.randrange(3, 16), y), r.choice([(208, 160, 104), (150, 104, 66)])) for x, y in ((r.randrange(-8, W), r.randrange(124, H)) for _ in range(260))]
    def palm(x, y, h): [d.line((x + int(math.sin(k / h * 1.2) * 2), y - k, x + 1 + int(math.sin(k / h * 1.2) * 2), y - k), (92, 62, 44)) for k in range(h)]; [trail(c, [(x + 2, y - h), (x + 2 + a * h * .3, y - h - 2 + abs(a) * 1), (x + 2 + a * h * .52, y - h + abs(a) * h * .22)], (72, 84, 52), .8) for a in (-1, -.55, .55, 1, .1)]
    [palm(*p) for p in ((172, 128, 16), (186, 131, 20), (380, 130, 22), (366, 127, 15))]
    s = sprite('_reactor', -58, 10, 190, tint=(255, 226, 196), k=1); y = 176 - s.height; smoke(c, 292, y + 10, 62, 10, 40, 48, [(74, 60, 60), (104, 84, 76), (140, 112, 94)], 6, 90); put(c, s, 186, y); boom(c, 284, y + 20, 13, 6, 18)
    g = sprite('_samsite', -40, 10, 58, tint=(240, 206, 170), k=1); put(c, g, 96, 188 - g.height); [trail(c, [(110 + i * 3, 156 - i * 9), (112 + i * 3, 150 - i * 9)], (255, 232, 140), .5) for i in range(1, 12)]
    put(c, sprite('f-16c', -52, -26, 128, rot=-14), 8, 10); put(c, sprite('f-16c', -56, -20, 62, rot=-10, tint=(226, 206, 214), k=1), 146, 10); put(c, sprite('f-16c', -58, -16, 32, rot=-8, tint=(216, 186, 196), k=1), 222, 12)
    b = sprite('_bomb', -70, -8, 22, rot=-42); put(c, b, 206, 52); put(c, b, 222, 66); return c
def cover_mantis():
    c = ramp(W, H, [(120, 160, 184), (160, 186, 194), (204, 208, 194), (232, 218, 184)], .9); clouds(c, 14, 70, [(186, 204, 206), (214, 222, 214)], 8, .5, 5); disc(c, 58, 40, 9, (255, 248, 216)); sea(c, 104, [(120, 160, 158), (78, 132, 142), (48, 104, 124), (32, 80, 104)], (178, 206, 198), 6, (58, (240, 236, 204)))
    p = sprite('_platform', -56, 8, 104, tint=(244, 232, 220), k=1); smoke(c, 344, 62, 62, 12, 60, -72, [(38, 34, 36), (58, 52, 52), (84, 76, 74)], 2, 170); put(c, p, 288, 118 - p.height, 117); flames(c, 342, 66, 26, 26, 5); wake(c, 296, 384, 116, h=1)
    s = sprite('spruance', -54, 7, 232, tint=(250, 246, 240), k=1); put(c, s, 20, 172 - s.height, 168); wake(c, 14, 252, 157, h=4, drop=13); b = sprite('_boghammar', -64, 8, 36); put(c, b, 300, 156 - b.height, 153); wake(c, 292, 338, 152); b = sprite('_boghammar', -110, 8, 26); put(c, b, 262, 134 - b.height, 132); wake(c, 260, 290, 131, h=2)
    put(c, sprite('ah-1w', -48, -10, 92, rot=-6), 146, 14); put(c, sprite('a-6e', -56, -18, 56, rot=8), 40, 48 - 34); trail(c, [(238, 50), (300, 74)], (236, 234, 224), .8, 1.6); boom(c, 304, 76, 6, 3, 10); return c
def cover_easting():
    c = ramp(W, H, [(150, 132, 108), (182, 156, 118), (208, 178, 130), (224, 196, 146)], .9); clouds(c, 0, 90, [(170, 146, 112), (196, 168, 124), (216, 188, 140)], 5, .72, 7); r = random.Random(9); d = ImageDraw.Draw(c); d.polygon([(0, 104), (70, 98), (160, 103), (260, 96), (340, 101), (400, 97), (400, 112), (0, 112)], fill=(190, 156, 106)); c.paste(ramp(W, 94, [(206, 170, 112), (192, 152, 96), (170, 130, 80), (146, 108, 66)]), (0, 106)); [d.line((x, y, x + r.randrange(4, 22), y), r.choice([(222, 188, 130), (166, 126, 78)])) for x, y in ((r.randrange(-8, W), r.randrange(108, H)) for _ in range(330))]
    for x, w, y, q in ((300, 58, 116, 1), (356, 40, 109, 2), (246, 34, 108, 3)): t = sprite('t-72', -118, 6, w, flip=False, tint=(150, 122, 92), k=1); smoke(c, x + w * .5, y - t.height * .6, 66 + q * 6, 7, 34, -44, [(40, 34, 32), (62, 52, 46), (92, 78, 66)], q, 90); put(c, t, x, y - t.height); flames(c, x + w * .5, y - t.height * .55, w * .34, w * .4, q)
    b = sprite('m2-bradley', -46, 9, 82, tint=(255, 240, 214), k=1); put(c, b, 6, 142 - b.height); m = sprite('m1a2-sepv3', -48, 10, 190, tint=(255, 240, 214), k=1); put(c, m, 60, 190 - m.height); my = 190 - m.height
    [d.line((x, y, x + r.randrange(6, 26), y), (222, 190, 136)) for x, y in ((r.randrange(30, 230), r.randrange(182, 192)) for _ in range(70))]; n = np.asarray(m)[..., 3] > 0; ys, xs = np.nonzero(n); i = xs.argmax(); gx, gy = 60 + int(xs[i]), my + int(ys[i]); boom(c, gx + 9, gy + 1, 11, 4, 16); trail(c, [(gx + 20, gy + 1), (306, 104)], (255, 240, 176), .5); boom(c, 330, 101, 13, 8, 16); return c
def cover_sidra():
    c = ramp(W, H, [(44, 108, 168), (84, 146, 190), (138, 184, 206), (190, 212, 212)], .9); clouds(c, 70, 128, [(196, 214, 216), (226, 234, 228)], 11, .5, 6); clouds(c, 6, 40, [(120, 168, 200), (160, 194, 212)], 5, .4, 8); sea(c, 138, [(86, 150, 174), (52, 116, 152), (30, 84, 126)], (170, 208, 214), 8)
    n = sprite('nimitz-class', -62, 7, 84, tint=(214, 226, 236), k=1); put(c, n, 226, 151 - n.height, 149); wake(c, 222, 312, 148, h=1)
    smoke(c, 322, 60, 54, 7, 26, 52, [(44, 40, 42), (66, 60, 60), (92, 84, 80)], 8, 70); s = sprite('_su-22', -118, 14, 104, rot=-10); put(c, s, 282, 34); flames(c, 298, 66, 14, 16, 4); boom(c, 296, 62, 11, 5, 16)
    trail(c, [(172, 112), (214, 98), (254, 80), (284, 66)], (240, 240, 232), .8, 2.4); put(c, sprite('_su-22', -112, 10, 44, tint=(222, 214, 208), k=1, rot=-4), 338, 104)
    put(c, sprite('f-14', -56, -24, 176, rot=6), 4, 74); put(c, sprite('f-14', -62, -16, 62, rot=4, tint=(206, 220, 236), k=1), 96, 24); return c
COVERS = {'gulf-of-sidra-1981': cover_sidra, 'sheffield-1982': cover_sheffield, 'belgrano-1982': cover_belgrano, 'latakia-1973': cover_latakia, 'opera-1981': cover_opera, 'praying-mantis-1988': cover_mantis, '73-easting-1991': cover_easting}

# ---------- hit close-ups ----------
HITS = {'gulf-of-sidra-1981': ('_su-22', 150, 54, 0), 'sheffield-1982': ('type42', 215, 23, 0), 'belgrano-1982': ('ara-general-belgrano', 218, 16, 1), 'latakia-1973': ('_komar', 178, 36, 0), 'praying-mantis-1988': ('alvand-class', 212, 20, 0), 'opera-1981': ('_reactor', 172, 39, 0), '73-easting-1991': ('t-72', 176, 34, 0)}
def hit(name):
    """Side view placed on the close-up grid. Prints where the marks end up, in page coordinates, to position labels."""
    import kit
    model, w, x0, mirror = HITS[name]; im, mk = render(model, -90, {'_reactor': 6, '_su-22': 89.9}.get(model, 0), full=True); a, b = mk['stern'][0], mk['bow'][0]; k = w / ((b[0] - a[0]) * im.width); s = kit.pixel(im, round(im.width * k), colours=40); q = (s.width - 2) / im.width; X = x0 - a[0] * im.width * q - 1; Y = {'t-72': 84, '_reactor': 84, '_su-22': 62}.get(model, 82) - a[1] * im.height * q - 1; c = Image.new('RGBA', (250, 130)); put(c, s, round(X), round(Y))
    if mirror: c = c.transpose(Image.FLIP_LEFT_RIGHT)
    f = lambda p: (round((250 - (X + p[0] * im.width * q) if mirror else X + p[0] * im.width * q) * 4), round((Y + p[1] * im.height * q) * 4)); print(name, {n: [f(p) for p in v] for n, v in mk.items()}, 'top', round(Y * 4)); return c

def cutaway(f):
    """Side view of one Burke flight with the underwater hull, on a 333×100 grid (page units ÷ 3). Prints the hotspot positions."""
    import kit
    im, mk = render(f'_burke-{f}', -90, 0, full=True); a, b = mk['stern'][0], mk['bow'][0]; s = kit.pixel(im, round(im.width * 306 / ((b[0] - a[0]) * im.width)), colours=48); q = (s.width - 2) / im.width; X = 14 - a[0] * im.width * q - 1; Y = 72 - a[1] * im.height * q - 1; c = Image.new('RGBA', (333, 100)); put(c, s, round(X), round(Y))
    print(f, {n: [(round((X + p[0] * im.width * q) * 3), round((Y + p[1] * im.height * q) * 3)) for p in v] for n, v in mk.items()}); return c
def explosion(n=12, g=75):
    """Horizontal strip of n square frames; the page picks the frame from the time since the hit."""
    o = Image.new('RGBA', (g * n, g))
    for i in range(n):
        t = i / (n - 1); c = Image.new('RGBA', (g, g)); r = random.Random(i + 4)
        if t > .2: smoke(c, g / 2 - 2, g * .62, 8 + 24 * t, 14 + 12 * t, 16 + 18 * t, 4 * t, [(48, 42, 40), (76, 66, 60), (112, 98, 88)], 3, int(20 + 24 * t))
        if t < .78: boom(c, g / 2, g / 2, 7 + 25 * math.sin(min(1, t * 1.7) * 1.57) * (1 - max(0, t - .5) * 1.9), 7, 22)
        d = ImageDraw.Draw(c)
        for k in range(18): a = k * 2.4; q = (8 + (k % 5) * 3) + 32 * t ** .6 * (.6 + (k * 7 % 10) / 14); x, y = g / 2 + math.cos(a) * q, g / 2 + math.sin(a) * q + 16 * t * t; t < .85 and d.rectangle((x, y, x + (k % 3 == 0), y + (k % 3 == 0)), fill=((255, 226, 130), (240, 130, 44), (60, 50, 46))[k % 3])
        if t > .72: a = np.array(c); m = np.tile(B4, (g // 4 + 1, g // 4 + 1))[:g, :g] < (t - .72) / .3; a[m] = 0; c = Image.fromarray(a)
        o.alpha_composite(c, (g * i, 0))
    return o
if __name__ == '__main__':
    A = sys.argv[1:]; only = A[A.index('--only') + 1].split(',') if '--only' in A else None; what = [a for a in A if a in ('cover', 'hit', 'fx', 'cut')] or ['cover', 'hit', 'fx', 'cut']; base = os.environ.get('ART_OUT', ART)
    for k in COVERS:
        if only and k not in only: continue
        if 'cover' in what: out(COVERS[k]().convert('RGB'), f'{base}/battles/{k}/cover.png')
        if 'hit' in what: out(hit(k), f'{base}/battles/{k}/hit.png', colours=64)
    if 'fx' in what and not only: out(explosion(), f'{base}/effects/explosion.png', colours=48)
    if 'cut' in what and not only:
        for f in ('I', 'II', 'IIA', 'III'): out(cutaway(f), f'{base}/cutaway/burke-{f}.png', colours=64)
