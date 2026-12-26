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
        import kit, ships, gear, land_air, modern, strike, strategic, subs, munitions, world, armor, fleet
        kit.THREADS = int(os.environ.get('ART_THREADS', 0)); M = {k: v for f in (land_air, ships, gear, modern, strike, strategic, subs, munitions, world, armor, fleet) for k, v in f.MODELS.items()}; m = M[name]; ships.FULL = full; os.makedirs(CACHE, exist_ok=True)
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
    k = sprite('komar-class', -112, 5, 64, tint=(120, 122, 150), k=1); smoke(c, 322, 100, 78, 9, 40, -46, [(26, 24, 34), (44, 38, 46), (74, 56, 56)], 4, 120); put(c, k, 288, 112 - k.height + 2, 112); boom(c, 322, 98, 19, 5)
    s = sprite('saar3-class', -58, 8, 210, tint=(152, 164, 200), k=1); put(c, s, 14, 176 - s.height, 173); wake(c, 10, 222, 159, (190, 206, 224), h=4, drop=12); f = sprite('osa-class', -66, 5, 58, tint=(120, 130, 165), k=1, flip=True); put(c, f, 214, 119 - f.height, 118); wake(c, 212, 276, 117, (150, 166, 190), h=1)
    boom(c, 48, 132, 10, 3, 14); trail(c, [(50, 130), (112, 74), (170, 62), (238, 70)], (150, 150, 168), 1.4, 2.2); g = sprite('gabriel', -80, -6, 26, rot=-9); put(c, g, 236, 64); boom(c, 236, 69, 3, 1, 6)
    trail(c, [(276, 112), (252, 60), (196, 34), (130, 30)], (120, 112, 128), 1.2, 1.8); put(c, sprite('p-15-termit', -100, -4, 24, flip=True, rot=-2, tint=(190, 190, 214), k=1), 110, 25); [(disc(c, x, y, 2, (255, 246, 210)), trail(c, [(x + 1, y + 14), (x, y + 2)], (180, 170, 170), .6)) for x, y in ((40, 62), (74, 50), (22, 78))]; return c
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
def stars(c, n, y1, seed=7): r = random.Random(seed); d = ImageDraw.Draw(c); [d.point((r.randrange(W), r.randrange(y1)), r.choice([(230, 232, 220), (150, 160, 180), (110, 122, 150)])) for _ in range(n)]
def lights(c, x0, x1, y0, y1, n, seed=7): r = random.Random(seed); d = ImageDraw.Draw(c); [d.point((r.randrange(x0, x1), r.randrange(y0, y1)), r.choice([(255, 214, 120), (255, 240, 190), (236, 150, 70)])) for _ in range(n)]
SOOT, NIGHT = [(44, 40, 42), (66, 60, 60), (92, 84, 80)], [(26, 24, 34), (44, 38, 46), (74, 56, 56)]
def cover_glamorgan():
    c = ramp(W, H, [(12, 18, 36), (22, 32, 56), (38, 50, 76), (70, 74, 92)], 1.1); stars(c, 110, 78, 4); disc(c, 338, 30, 10, (232, 230, 212)); clouds(c, 40, 92, [(34, 44, 68), (52, 60, 84)], 12, .5, 6); d = ImageDraw.Draw(c)
    sea(c, 104, [(34, 46, 72), (22, 34, 58), (14, 24, 46), (8, 16, 34)], (76, 94, 122), 5, (300, (232, 146, 60)))
    s = sprite('hms-glamorgan', -62, 5, 214, tint=(140, 152, 184), k=1, flip=True); y = 132 - s.height; smoke(c, 330, y + 34, 70, 11, 48, 44, NIGHT, 8, 140); put(c, s, 172, y, 130); flames(c, 330, y + 40, 26, 24, 4); boom(c, 332, y + 38, 13, 5, 18); wake(c, 176, 390, 127, (180, 196, 216), h=3)
    trail(c, [(100, 138), (180, 142), (240, 134), (282, 122)], (156, 150, 164), .9, 1.8); put(c, sprite('exocet', -100, 4, 28, tint=(200, 200, 220), k=1, rot=14), 278, 110)
    d.polygon([(0, 142), (40, 134), (96, 138), (150, 152), (196, 176), (214, 200), (0, 200)], fill=(24, 30, 36)); r = random.Random(3); [d.line((a, b, a + r.randrange(2, 8), b), (38, 46, 48)) for a, b in ((r.randrange(0, 160), r.randrange(146, 199)) for _ in range(90))]
    t = sprite('_itb', -40, 9, 104, tint=(150, 152, 168), k=1); put(c, t, 6, 180 - t.height); boom(c, 104, 180 - t.height + 6, 9, 3, 14); trail(c, [(96, 182 - t.height), (60, 150 - t.height + 14), (20, 158 - t.height)], (120, 112, 120), 1.6, 1.4); return c
def cover_stark():
    c = ramp(W, H, [(14, 20, 40), (30, 36, 60), (58, 56, 78), (104, 80, 84), (150, 108, 84)], 1.15); stars(c, 60, 60, 9); disc(c, 64, 112, 13, (222, 150, 96)); clouds(c, 60, 108, [(74, 64, 82), (112, 86, 90)], 6, .5, 7)
    sea(c, 114, [(74, 72, 90), (44, 52, 78), (26, 36, 62), (14, 24, 46)], (120, 112, 122), 5, (64, (226, 150, 92)))
    s = sprite('perry', -58, 6, 236, tint=(158, 160, 184), k=1, flip=True); y = 160 - s.height; smoke(c, 226, y + 40, 84, 13, 60, 66, NIGHT, 8, 170); put(c, s, 150, y, 157); flames(c, 226, y + 50, 30, 26, 4); boom(c, 222, y + 54, 15, 5, 18); wake(c, 152, 384, 153, (186, 194, 214), h=3)
    m = sprite('exocet-am39', -100, 2, 34, tint=(214, 206, 220), k=1); trail(c, [(4, 146), (60, 141), (108, 138)], (180, 160, 160), 1, 2.4); put(c, m, 106, 132); boom(c, 106, 138, 3, 2, 8)
    put(c, sprite('mirage-f1', -56, -20, 132, rot=6, tint=(196, 180, 186), k=1), 6, 16); return c
def cover_eilat():
    c = ramp(W, H, [(62, 70, 116), (118, 98, 130), (190, 124, 116), (236, 164, 106), (250, 204, 134)], .95); disc(c, 84, 100, 17, (255, 232, 170)); clouds(c, 36, 92, [(196, 130, 118), (232, 168, 120)], 3, .44, 7); d = ImageDraw.Draw(c)
    d.polygon([(0, 108), (30, 105), (90, 107), (170, 105), (210, 108), (210, 114), (0, 114)], fill=(96, 72, 84)); r = random.Random(5); [d.rectangle((a, 107 - h, a + w, 108), fill=(96, 72, 84)) for a, w, h in ((r.randrange(0, 190), r.randrange(3, 9), r.randrange(2, 9)) for _ in range(30))]; [d.line((a, 107 - h, a, 107), (96, 72, 84)) for a, h in ((40, 24), (118, 18), (152, 27))]
    sea(c, 112, [(166, 124, 122), (112, 98, 118), (68, 76, 106), (38, 52, 84)], (232, 182, 142), 6, (84, (255, 214, 140)))
    s = sprite('ins-eilat', -60, 5, 226, tint=(236, 214, 206), k=1); y = 160 - s.height; smoke(c, 272, y + 30, 92, 14, 62, 60, SOOT, 8, 190); put(c, s, 164, y, 157); flames(c, 272, y + 38, 28, 28, 4); boom(c, 268, y + 34, 15, 5, 18); wake(c, 160, 386, 148, h=3, drop=7)
    k = sprite('komar-class', -64, 6, 46, tint=(150, 126, 136), k=1); put(c, k, 62, 120 - k.height, 119); boom(c, 72, 106, 6, 2, 10); trail(c, [(72, 104), (96, 74), (130, 58), (196, 60)], (214, 190, 178), 1.4, 2.4); put(c, sprite('p-15-termit', -86, -6, 48, rot=-8, tint=(240, 226, 214), k=1), 190, 50); boom(c, 190, 60, 4, 2, 8); return c
def cover_karachi():
    c = ramp(W, H, [(12, 14, 32), (24, 24, 48), (52, 36, 56), (112, 56, 52), (172, 84, 50)], 1.2); stars(c, 90, 70, 5); d = ImageDraw.Draw(c); X = [(0, 104), (60, 99), (140, 102), (220, 98), (300, 101), (400, 97), (400, 112), (0, 112)]; d.polygon(X, fill=(26, 22, 32)); lights(c, 8, 392, 101, 108, 80)
    o = sprite('_oilfarm', -52, 9, 116, tint=(170, 120, 112), k=1); smoke(c, 334, 72, 72, 16, 84, -66, NIGHT, 2, 200); put(c, o, 276, 112 - o.height, 110); flames(c, 326, 84, 44, 44, 5); flames(c, 356, 90, 24, 26, 7)
    sea(c, 110, [(92, 58, 62), (48, 42, 62), (26, 28, 52), (12, 16, 36)], (150, 92, 78), 6, (330, (250, 154, 66)))
    b = sprite('pns-khaibar', -70, 4, 92, tint=(124, 110, 132), k=1); smoke(c, 224, 104, 50, 8, 34, -34, NIGHT, 4, 80); put(c, b, 180, 126 - b.height, 124); flames(c, 224, 116, 18, 18, 3); wake(c, 178, 272, 122, (150, 120, 128), h=1)
    s = sprite('osa-class', -52, 8, 170, tint=(150, 148, 178), k=1); put(c, s, 8, 190 - s.height, 186); wake(c, 6, 176, 174, (190, 196, 214), h=4, drop=10); boom(c, 62, 134, 11, 3, 16); trail(c, [(66, 130), (96, 78), (136, 56), (196, 58)], (156, 136, 146), 1.6, 2.6); put(c, sprite('p-15-termit', -84, -6, 56, rot=-6, tint=(214, 200, 208), k=1), 190, 46); boom(c, 190, 58, 5, 2, 9); return c
def cover_khukri():
    c = ramp(W, H, [(16, 24, 44), (30, 40, 64), (56, 62, 84), (96, 88, 98)], 1.05); stars(c, 60, 44, 4); disc(c, 334, 26, 9, (232, 226, 204)); clouds(c, 24, 74, [(44, 52, 76), (66, 70, 92)], 9, .5, 6); sea(c, 82, [(48, 60, 86), (30, 42, 68)], (92, 108, 132), 3)
    g = sprite('blackwood-class', -90, 3, 196, tint=(176, 186, 206), k=1, full=True); k = sprite('blackwood-class', -72, 3, 56, tint=(120, 130, 156), k=1); put(c, k, 28, 86 - k.height, 85); wake(c, 26, 86, 85, (150, 164, 186), h=1); wl = 98; c.paste(ramp(W, H - wl, [(36, 70, 96), (24, 54, 82), (16, 40, 66), (10, 28, 50), (6, 18, 36)]), (0, wl)); d = ImageDraw.Draw(c)
    for x in range(W): y = wl + round(1.4 * math.sin(x * .16) + .8 * math.sin(x * .37 + 1)); d.line((x, 95, x, y), (36, 50, 76)); d.point((x, y), (150, 172, 188)); d.point((x, y + 1), (74, 106, 128))
    hw = json.load(open(f'{CACHE}/blackwood-class_-90_3_0_1.json')); y = round(wl - (hw['stern'][0][1] + hw['bow'][0][1]) / 2 * g.height); put(c, g, 186, y); wake(c, 188, 380, 97, (190, 204, 216), h=2); boom(c, 284, 112, 17, 5, 22); r = random.Random(2); [d.line((284 + a, 96 - h, 284 + a, 98), (206, 220, 226)) for a, h in ((r.randrange(-15, 16), r.randrange(10, 48)) for _ in range(56))]
    put(c, sprite('daphne-class', -50, 7, 142, tint=(140, 178, 200), k=1), 6, 140); t = sprite('_torpedo', -74, 2, 34, rot=13); put(c, t, 182, 138); trail(c, [(140, 164), (184, 148)], (130, 170, 188), .7, 1.4, 3); return c
def cover_coventry():
    c = ramp(W, H, [(92, 132, 164), (136, 166, 184), (182, 196, 196), (214, 212, 196)], .9); clouds(c, 8, 80, [(150, 172, 186), (190, 202, 202), (222, 222, 212)], 8, .6, 5); sea(c, 100, [(98, 136, 146), (62, 106, 124), (38, 78, 102), (24, 56, 82)], (176, 202, 204), 6)
    b = sprite('type22', -64, 5, 92, tint=(206, 218, 226), k=1); put(c, b, 294, 112 - b.height, 110); wake(c, 292, 388, 109, h=1)
    s = sprite('type42', -62, 5, 214, tint=(244, 240, 232), k=1, flip=True); y = 146 - s.height; smoke(c, 256, y + 44, 72, 12, 56, 50, SOOT, 8, 150); put(c, s, 166, y, 144); flames(c, 254, y + 54, 24, 20, 4); boom(c, 248, y + 60, 12, 5, 16); wake(c, 168, 378, 141, h=3); d = ImageDraw.Draw(c); r = random.Random(2); [d.line((212 + a, 146 - h, 212 + a, 148), (232, 240, 240)) for a, h in ((r.randrange(-7, 8), r.randrange(6, 40)) for _ in range(34))]
    q = sprite('_bomb', -84, -4, 20, rot=-10); put(c, q, 156, 124); put(c, q, 134, 118); put(c, sprite('a-4', -54, -16, 128, rot=2), 6, 72); put(c, sprite('a-4', -56, -12, 58, tint=(212, 216, 220), k=1), 104, 44); [d.line((x, y, x + r.randrange(5, 16), y), (222, 232, 232)) for x, y in ((r.randrange(0, 130), r.randrange(158, 172)) for _ in range(30))]; return c
def cover_wenzhou():
    c = ramp(W, H, [(30, 82, 148), (62, 122, 182), (116, 166, 204), (180, 206, 214)], .9); d = ImageDraw.Draw(c); c.paste(ramp(W, 62, [(148, 186, 198), (98, 152, 178), (66, 122, 156)]), (0, 138)); d.polygon([(0, 146), (60, 141), (120, 150), (96, 164), (150, 178), (110, 200), (0, 200)], fill=(112, 134, 92)); d.polygon([(0, 152), (44, 150), (84, 166), (60, 188), (0, 194)], fill=(132, 148, 100)); [d.ellipse(e, fill=(118, 138, 96)) for e in ((186, 156, 204, 162), (222, 170, 250, 179), (268, 154, 280, 158), (320, 172, 336, 178))]
    clouds(c, 112, 158, [(196, 214, 220), (228, 236, 234)], 11, .5, 6); clouds(c, 172, 200, [(206, 220, 224), (236, 242, 240)], 5, .52, 7)
    smoke(c, 318, 62, 50, 7, 28, 46, SOOT, 8, 70); s = sprite('mig-17', -118, 14, 104, rot=-8); put(c, s, 278, 38); flames(c, 294, 70, 13, 14, 4); boom(c, 292, 66, 11, 5, 16)
    trail(c, [(160, 108), (204, 98), (244, 82), (272, 70)], (244, 246, 240), .8, 2.4); put(c, sprite('aim-9b', -96, 0, 30, rot=18), 252, 66); put(c, sprite('mig-17', -112, 10, 42, tint=(222, 228, 234), k=1, rot=4), 350, 16); put(c, sprite('mig-17', -114, 10, 30, tint=(212, 222, 232), k=1, rot=2), 312, 10)
    put(c, sprite('f-86f', -56, -20, 172, rot=6), 4, 64); put(c, sprite('f-86f', -62, -14, 64, rot=4, tint=(222, 232, 242), k=1), 100, 18); return c
def cover_dongshan():
    c = ramp(W, H, [(8, 12, 28), (14, 20, 42), (24, 32, 58), (46, 50, 72)], 1.1); stars(c, 130, 86, 8); d = ImageDraw.Draw(c); d.polygon([(0, 104), (50, 95), (90, 100), (150, 92), (210, 99), (270, 96), (400, 103), (400, 108), (0, 108)], fill=(16, 20, 32)); lights(c, 30, 200, 100, 105, 14)
    sea(c, 106, [(26, 36, 62), (18, 26, 50), (10, 18, 38), (6, 12, 28)], (64, 80, 108), 5, (262, (240, 150, 62)))
    a = sprite('auk-class', -118, 6, 190, tint=(140, 148, 176), k=1); y = 142 - a.height; smoke(c, 262, y + 34, 74, 11, 52, 58, NIGHT, 8, 140); put(c, a, 168, y, 139); flames(c, 262, y + 42, 26, 24, 4); boom(c, 226, 128, 14, 5, 18); r = random.Random(2); [d.line((226 + q, 134 - h, 226 + q, 137), (190, 206, 220)) for q, h in ((r.randrange(-11, 12), r.randrange(8, 44)) for _ in range(44))]; wake(c, 172, 356, 136, (160, 176, 200), h=2)
    p = sprite('pc-461-class', -112, 5, 66, tint=(104, 112, 142), k=1); put(c, p, 326, 116 - p.height, 115); flames(c, 356, 106, 12, 12, 6)
    s = sprite('p-4-class', -50, 9, 132, tint=(150, 160, 190), k=1); put(c, s, 6, 188 - s.height, 185); wake(c, 0, 142, 171, (196, 210, 226), h=5, drop=11); k = sprite('p-4-class', -56, 7, 52, tint=(116, 126, 158), k=1); put(c, k, 28, 132 - k.height, 131); wake(c, 24, 82, 128, (150, 166, 190), h=2)
    trail(c, [(132, 176), (180, 158), (222, 142)], (150, 176, 196), .8, .6); trail(c, [(82, 130), (150, 134), (212, 136)], (124, 150, 176), .6, .5); g = sprite('_gunboat55', -56, 6, 48, tint=(116, 126, 156), k=1); put(c, g, 104, 118 - g.height, 117); [d.line((x0 + i * 13, y0 - i * q, x0 + i * 13 + 5, y0 - i * q - q * .4), (255, 226, 130)) for x0, y0, q in ((148, 112, .4), (150, 110, 1.3)) for i in range(3)]; return c
def cover_bolo():
    c = ramp(W, H, [(48, 96, 150), (92, 138, 180), (150, 180, 200), (206, 216, 216)], .9); clouds(c, 16, 60, [(166, 192, 208), (206, 218, 222)], 5, .42, 8); d = ImageDraw.Draw(c); r = random.Random(12)
    for y0, col, hi in ((128, (176, 192, 202), (206, 216, 220)), (146, (204, 214, 218), (232, 236, 234)), (168, (226, 232, 232), (250, 250, 244))):
        for i in range(34): x = r.randrange(-20, W); q = r.randrange(12, 26); d.ellipse((x, y0 - q * .4, x + q * 2.4, y0 + q), fill=col); d.ellipse((x + 3, y0 - q * .4, x + q * 1.6, y0 + q * .3), fill=hi)
        d.rectangle((0, y0 + 9, W, H), fill=col)
    smoke(c, 326, 60, 54, 7, 30, 44, SOOT, 8, 76); s = sprite('mig-21', -118, 12, 112, rot=-10); put(c, s, 274, 34); boom(c, 300, 62, 12, 5, 18); flames(c, 304, 70, 14, 14, 4); m = sprite('mig-21', -112, 8, 66, rot=16, tint=(222, 230, 236), k=1); put(c, m, 304, 110); d.ellipse((330, 146, 392, 172), fill=(236, 240, 238)); d.ellipse((296, 150, 350, 176), fill=(226, 232, 232))
    trail(c, [(178, 98), (216, 88), (250, 76), (282, 66)], (244, 246, 240), .8, 2.4); put(c, sprite('aim-9b', -96, 0, 28, rot=16), 254, 64); put(c, sprite('f-4c', -56, -20, 186, rot=5), 4, 54); put(c, sprite('f-4c', -62, -14, 70, rot=3, tint=(214, 222, 230), k=1), 92, 8); return c
def cover_f117():
    c = ramp(W, H, [(8, 10, 24), (14, 18, 38), (26, 30, 54), (48, 46, 68)], 1.1); stars(c, 150, 120, 3); clouds(c, 60, 120, [(24, 28, 50), (36, 38, 62)], 7, .5, 6); d = ImageDraw.Draw(c); d.polygon([(0, 146), (70, 138), (150, 143), (240, 136), (320, 142), (400, 137), (400, 152), (0, 152)], fill=(14, 16, 26)); c.paste(ramp(W, 54, [(26, 30, 34), (20, 24, 28), (14, 17, 22)]), (0, 147)); lights(c, 220, 390, 142, 146, 40, 5); r = random.Random(4); [d.line((x, y, x + r.randrange(3, 14), y), (36, 42, 42)) for x, y in ((r.randrange(-5, W), r.randrange(150, H)) for _ in range(150))]
    put(c, sprite('f-117', -58, -22, 176, rot=4, tint=(176, 186, 214), k=1), 206, 18); boom(c, 226, 100, 15, 5, 22); [trail(c, [(226, 100), (226 + a, 100 + b)], (255, 220, 130), .5) for a, b in ((-26, -14), (-30, 6), (18, 22), (-8, 28), (26, -18), (2, -30))]
    trail(c, [(84, 152), (128, 140), (176, 122), (212, 106)], (146, 138, 146), 1.6, 3); s = sprite('s-125', -46, 12, 106, tint=(170, 170, 178), k=1); put(c, s, 6, 194 - s.height); boom(c, 86, 150, 13, 3, 18); p = sprite('p-18', -50, 9, 74, tint=(120, 124, 140), k=1); put(c, p, 196, 190 - p.height); return c
def split_sea(c, wl, cols, top=(84, 108, 120), foam=(196, 212, 212), under=(110, 146, 158)):
    """Cut-away water: everything below row wl is under the surface."""
    c.paste(ramp(W, H - wl, cols), (0, wl)); d = ImageDraw.Draw(c)
    for x in range(W): y = wl + round(1.4 * math.sin(x * .16) + .8 * math.sin(x * .37 + 1)); d.line((x, wl - 4, x, y), top); d.point((x, y), foam); d.point((x, y + 1), under)
def afloat(c, name, w, x, wl, tint, flip=False):
    """Side view with its underwater hull, waterline on row wl."""
    s = sprite(name, -90, 3, w, tint=tint, k=1, full=True, flip=flip); h = json.load(open(f'{CACHE}/{name}_-90_3_0_1.json')); put(c, s, x, round(wl - (h['stern'][0][1] + h['bow'][0][1]) / 2 * s.height)); return s
def ground(c, y0, cols, seed=3, n=260, light=(208, 160, 104), dark=(150, 104, 66)):
    c.paste(ramp(W, H - y0, cols), (0, y0)); r = random.Random(seed); d = ImageDraw.Draw(c); [d.line((x, y, x + r.randrange(3, 16), y), r.choice([light, dark])) for x, y in ((r.randrange(-8, W), r.randrange(y0 + 2, H)) for _ in range(n))]
def column(c, x, y, w, h, col=(226, 236, 238), seed=2):
    d = ImageDraw.Draw(c); r = random.Random(seed); [d.line((x + a, y - k * (1 - (abs(a) / w) ** 1.6 * .8), x + a, y), col if r.random() < .7 else tuple(v - 34 for v in col)) for a, k in ((r.randrange(-w, w + 1), h * r.uniform(.35, 1)) for _ in range(w * 7))]
def cover_santafe():
    c = ramp(W, H, [(70, 92, 128), (120, 138, 160), (178, 178, 178), (226, 204, 172)], .9); clouds(c, 0, 56, [(104, 122, 148), (150, 160, 172)], 6, .6, 6); d = ImageDraw.Draw(c); r = random.Random(8)
    P = [(0, 74), (26, 52), (48, 66), (78, 34), (104, 58), (128, 44), (160, 72), (196, 50), (226, 68), (258, 40), (286, 60), (318, 30), (346, 54), (372, 42), (400, 62), (400, 112), (0, 112)]; d.polygon(P, fill=(86, 100, 124))
    for (x0, y0), (x1, y1) in zip(P, P[1:-2]):
        if y1 > y0: d.polygon([(x0, y0), (x1, y1), (x0 + (x1 - x0) * .5, y0 + 26), (x0 - 4, y0 + 20)], fill=(212, 220, 226))
        else: d.polygon([(x1, y1), (x0 + (x1 - x0) * .55, y1 + 14), (x1 - 2, y1 + 22)], fill=(170, 184, 200))
    sea(c, 104, [(104, 128, 142), (66, 98, 118), (42, 72, 96), (28, 52, 76)], (168, 190, 196), 4, (300, (232, 208, 176)))
    s = sprite('balao-class', -62, 6, 214, tint=(206, 214, 226), k=1, flip=True); put(c, s, 120, 158 - s.height, 153); wake(c, 122, 338, 150, h=3); column(c, 236, 140, 11, 58); column(c, 262, 146, 8, 34, seed=5); smoke(c, 250, 130, 34, 6, 26, 24, [(150, 156, 160), (186, 192, 194), (214, 218, 218)], 4, 24)
    b = sprite('mk11-depth-charge', -70, -8, 15, rot=-60); put(c, b, 205, 66); put(c, sprite('wessex', -52, -8, 138, rot=4, tint=(226, 226, 232), k=1), 96, 6); put(c, sprite('wasp', -60, -10, 44, tint=(196, 206, 220), k=1), 330, 22); put(c, sprite('lynx', -58, -10, 40, tint=(190, 200, 214), k=1), 22, 40); return c
def cover_ivanovets():
    c = ramp(W, H, [(6, 10, 22), (12, 20, 38), (24, 34, 56), (40, 50, 72)], 1.1); stars(c, 120, 80, 6); clouds(c, 40, 92, [(22, 32, 52), (34, 44, 66)], 4, .5, 7); lights(c, 10, 150, 94, 98, 26, 3)
    sea(c, 98, [(30, 44, 68), (20, 32, 54), (12, 22, 40), (8, 14, 28)], (72, 90, 116), 5, (250, (244, 156, 70)))
    s = sprite('tarantul-class', -64, 6, 214, tint=(140, 148, 176), k=1, flip=True); y = 146 - s.height; smoke(c, 316, y + 44, 84, 13, 62, 44, NIGHT, 7, 160); put(c, s, 148, y, 143); flames(c, 316, y + 56, 30, 26, 5); boom(c, 322, y + 60, 19, 5, 20); boom(c, 246, y + 66, 12, 3, 16); wake(c, 150, 366, 139, (150, 170, 190), h=2)
    for x, y0, x1, y1 in ((168, 116, 60, 152), (176, 120, 96, 170)): trail(c, [(x, y0), (x1, y1)], (255, 214, 120), .45)
    m = sprite('magura-v5', -40, 16, 112, tint=(200, 210, 226), k=1); put(c, m, 34, 190 - m.height); wake(c, 0, 72, 184, (196, 214, 226), h=5); wake(c, 30, 140, 188, (150, 176, 194), h=3); q = sprite('magura-v5', -40, 10, 30, tint=(150, 160, 180), k=1); put(c, q, 176, 158); wake(c, 156, 200, 166, (150, 176, 194), h=2); return c
def cover_moskva():
    c = ramp(W, H, [(28, 36, 62), (58, 62, 88), (110, 96, 108), (176, 128, 112), (222, 168, 122)], 1.05); clouds(c, 10, 88, [(62, 62, 86), (108, 90, 104), (156, 118, 112)], 9, .58, 6); sea(c, 106, [(112, 98, 112), (68, 72, 96), (40, 50, 76), (22, 30, 54)], (160, 134, 134), 6, (150, (240, 180, 128)))
    s = sprite('slava-class', -62, 5, 270, tint=(176, 176, 196), k=1); y = 150 - s.height; smoke(c, 246, y + 44, 92, 15, 74, 74, NIGHT, 5, 200); put(c, s, 122, y, 147); flames(c, 248, y + 58, 34, 28, 4); boom(c, 240, y + 62, 14, 7, 18); wake(c, 126, 388, 143, (206, 206, 210), h=3)
    for x, y0, w in ((112, 146, 40), (60, 158, 46)): m = sprite('r-360-neptune', -100, 3, w, tint=(226, 214, 216), k=1); put(c, m, x, y0); trail(c, [(-8, y0 + 12), (x - 40, y0 + 9), (x, y0 + m.height // 2)], (206, 184, 176), 1, 2.4, x); boom(c, x - 1, y0 + m.height // 2, 3, 2, 8)
    return c
def cover_dhahran():
    c = ramp(W, H, [(8, 10, 26), (16, 20, 42), (34, 34, 60), (66, 52, 70), (110, 76, 70)], 1.1); stars(c, 150, 100, 5); clouds(c, 70, 116, [(40, 38, 62), (64, 52, 72)], 6, .45, 8); d = ImageDraw.Draw(c); r = random.Random(6)
    for a in range(0, 400, 14): h = r.randrange(5, 20); d.rectangle((a, 128 - h, a + r.randrange(9, 16), 130), fill=(24, 24, 42)); [d.point((a + r.randrange(2, 10), 128 - r.randrange(2, max(3, h))), (250, 208, 128)) for _ in range(3)]
    ground(c, 128, [(74, 60, 62), (56, 46, 52), (38, 32, 42), (24, 22, 32)], 4, 160, (96, 78, 70), (44, 38, 46)); trail(c, [(140, -6), (196, 30), (264, 66)], (255, 196, 120), 1.2, 2.2); m = sprite('al-husayn', -90, 0, 54, rot=-38, tint=(236, 200, 176), k=1); put(c, m, 258, 58); boom(c, 300, 108, 5, 3, 10)
    v = sprite('_barracks', -60, 12, 128, tint=(150, 130, 140), k=1); smoke(c, 322, 126, 70, 12, 52, 30, NIGHT, 5, 110); put(c, v, 262, 160 - v.height); boom(c, 322, 128, 17, 6, 20); flames(c, 322, 142, 34, 22, 3)
    p = sprite('patriot', -52, 9, 196, tint=(150, 150, 172), k=1); put(c, p, 8, 192 - p.height); return c
def cover_abqaiq():
    c = ramp(W, H, [(18, 24, 48), (44, 44, 76), (104, 72, 92), (188, 108, 88), (240, 158, 92)], 1.1); stars(c, 60, 50, 8); clouds(c, 40, 100, [(82, 60, 86), (140, 84, 88)], 6, .42, 8); ground(c, 116, [(146, 98, 76), (112, 74, 64), (78, 54, 54), (50, 38, 46)], 5, 240, (176, 120, 86), (88, 60, 58))
    f = sprite('_oilfarm', -66, 12, 270, tint=(232, 190, 170), k=1); y = 168 - f.height; [smoke(c, x, y + yy, h, 13, 60, dr, SOOT, q, 130) for x, yy, h, dr, q in ((196, 26, 96, 70, 4), (290, 22, 88, 60, 7))]; put(c, f, 116, y); [(flames(c, x, y + yy, w, h, q), boom(c, x, y + yy, R, q, 16)) for x, yy, w, h, R, q in ((196, 30, 30, 32, 11, 3), (290, 26, 26, 26, 8, 6))]
    put(c, sprite('shahed-131', -58, -24, 96, rot=-6, tint=(214, 200, 206), k=1), 8, 14); put(c, sprite('shahed-131', -60, -18, 40, rot=-6, tint=(190, 170, 186), k=1), 112, 22); put(c, sprite('shahed-131', -60, -14, 24, rot=-6, tint=(176, 150, 170), k=1), 160, 40); put(c, sprite('quds-1', -96, 4, 62, rot=-5, tint=(230, 206, 200), k=1), 28, 92)
    g = sprite('oerlikon-gdf', -48, 10, 88, tint=(210, 170, 158), k=1); put(c, g, 14, 194 - g.height); return c
def cover_cheonan():
    c = ramp(W, H, [(8, 14, 30), (18, 28, 50), (34, 46, 72), (58, 66, 88)], 1.1); stars(c, 90, 56, 7); disc(c, 60, 28, 8, (228, 226, 208)); clouds(c, 28, 78, [(30, 40, 64), (48, 58, 80)], 5, .5, 6); wl = 92; sea(c, 82, [(38, 52, 76), (28, 42, 64)], (82, 98, 122), 3)
    split_sea(c, wl, [(34, 66, 92), (24, 52, 78), (16, 38, 62), (10, 26, 46), (6, 16, 32)], (36, 50, 76), (150, 172, 188), (74, 106, 128)); column(c, 268, wl, 15, 66, (206, 220, 228)); afloat(c, 'pohang-class', 196, 172, wl, (180, 190, 208)); wake(c, 174, 366, wl - 1, (190, 204, 216), h=2)
    boom(c, 270, 116, 13, 5, 20); [disc(c, 270 + a, 116 + b, q, (120, 160, 182)) for a, b, q in ((-22, -4, 3), (22, 2, 2), (-14, 16, 2), (16, -12, 3), (4, 20, 2), (-6, -18, 2))]
    t = sprite('_torpedo', -74, 2, 40, rot=16, tint=(190, 206, 216), k=1); put(c, t, 196, 128); trail(c, [(148, 160), (199, 141)], (130, 170, 188), .7, 1.4, 3); put(c, sprite('yono-class', -50, 7, 120, tint=(140, 178, 200), k=1), 16, 144); return c
def cover_debecka():
    c = ramp(W, H, [(112, 148, 178), (156, 180, 192), (198, 206, 196), (222, 214, 184)], .9); clouds(c, 6, 70, [(170, 188, 196), (206, 212, 206)], 7, .5, 6); d = ImageDraw.Draw(c); d.polygon([(0, 98), (60, 84), (130, 92), (200, 80), (280, 90), (340, 82), (400, 92), (400, 120), (0, 120)], fill=(150, 152, 120))
    ground(c, 104, [(158, 158, 104), (142, 140, 92), (122, 116, 76), (100, 92, 62)], 6, 330, (178, 176, 120), (112, 110, 72)); d.polygon([(392, 108), (400, 108), (400, 112), (196, 200), (120, 200)], fill=(104, 102, 98)); [d.line((388 - i * 26, 112 + i * 9, 380 - i * 26, 115 + i * 9), (206, 200, 176)) for i in range(9)]
    for n, x, w, y, q in (('mt-lb', 326, 50, 126, 2), ('t-55', 246, 74, 134, 1)): s = sprite(n, -120, 7, w, tint=(176, 172, 150), k=1); smoke(c, x + w * .5, y - s.height * .6, 74, 8, 40, 34, SOOT, q, 100); put(c, s, x, y - s.height); flames(c, x + w * .5, y - s.height * .5, w * .32, w * .36, q)
    boom(c, 284, 112, 12, 4, 18); trail(c, [(126, 138), (150, 70), (212, 34), (266, 58), (284, 104)], (238, 238, 226), .8, 2);
    g = sprite('_gmv', -48, 10, 138, tint=(250, 240, 216), k=1); put(c, g, 6, 194 - g.height); return c
def cover_valley():
    c = ramp(W, H, [(8, 12, 28), (18, 24, 46), (36, 38, 62), (72, 56, 66)], 1.1); stars(c, 130, 70, 11); disc(c, 330, 26, 9, (236, 230, 204)); d = ImageDraw.Draw(c); d.polygon([(0, 92), (50, 78), (110, 88), (170, 74), (220, 60), (270, 80), (330, 72), (400, 86), (400, 116), (0, 116)], fill=(30, 32, 50)); ground(c, 104, [(66, 58, 58), (52, 46, 50), (38, 34, 42), (24, 22, 32)], 8, 260, (88, 76, 66), (34, 32, 42))
    for x, w, y, q in ((318, 58, 124, 1), (268, 42, 115, 2), (222, 34, 111, 3), (352, 36, 112, 4)): s = sprite('t-62', -122, 7, w, tint=(120, 108, 110), k=1); q != 2 and smoke(c, x + w * .5, y - s.height * .6, 62, 7, 34, -26, NIGHT, q, 80); put(c, s, x, y - s.height); q != 2 and flames(c, x + w * .5, y - s.height * .5, w * .34, w * .42, q)
    for a, b, e, f in ((206, 132, 344, 104), (210, 128, 286, 100)): trail(c, [(a, b), (e, f)], (255, 226, 150), .5)
    d.polygon([(0, 178), (120, 168), (230, 172), (290, 186), (320, 200), (0, 200)], fill=(48, 42, 44)); m = sprite('centurion', -46, 10, 196, tint=(176, 164, 160), k=1); my = 190 - m.height; put(c, m, 14, my); n = np.asarray(m)[..., 3] > 0; ys, xs = np.nonzero(n); i = xs.argmax(); gx, gy = 14 + int(xs[i]), my + int(ys[i]); boom(c, gx + 9, gy, 12, 4, 16); trail(c, [(gx + 20, gy - 1), (340, 106)], (255, 240, 176), .5); boom(c, 346, 106, 11, 8, 16); d = ImageDraw.Draw(c)
    s = sprite('centurion', -48, 9, 70, tint=(120, 112, 118), k=1); put(c, s, 120, 126 - s.height); boom(c, 194, 112, 4, 3, 8); return c
def cover_hanit():
    c = ramp(W, H, [(10, 14, 32), (20, 28, 54), (40, 46, 74), (76, 66, 86), (112, 84, 84)], 1.1); stars(c, 110, 80, 4); clouds(c, 40, 92, [(32, 38, 62), (56, 54, 76)], 7, .48, 7); d = ImageDraw.Draw(c); d.polygon([(0, 96), (40, 84), (92, 90), (140, 78), (190, 88), (236, 84), (270, 97), (270, 104), (0, 104)], fill=(18, 22, 40)); lights(c, 4, 200, 92, 100, 60, 6)
    sea(c, 101, [(46, 54, 80), (30, 40, 66), (18, 26, 50), (10, 14, 32)], (92, 104, 132), 4, (226, (248, 160, 76)))
    s = sprite('saar5-class', -60, 7, 236, tint=(166, 176, 204), k=1); y = 168 - s.height; put(c, s, 148, y, 164); smoke(c, 214, y + 44, 92, 12, 60, -48, NIGHT, 6, 160); flames(c, 214, y + 58, 26, 24, 4); boom(c, 208, y + 56, 16, 5, 20); wake(c, 146, 386, 156, (170, 186, 206), h=3, drop=6)
    m = sprite('c-802', -98, 3, 58, tint=(226, 220, 226), k=1); put(c, m, 104, 120); trail(c, [(-8, 138), (56, 133), (105, 127)], (206, 190, 186), 1, 2.6, 5); boom(c, 103, 127, 3, 2, 8)
    f = sprite('_freighter', -64, 6, 60, tint=(120, 122, 146), k=1); put(c, f, 18, 118 - f.height, 116); wake(c, 16, 80, 115, (130, 144, 168), h=1); return c
def cover_bekaa():
    c = ramp(W, H, [(60, 116, 168), (106, 154, 190), (164, 192, 204), (222, 214, 190)], .9); clouds(c, 14, 60, [(170, 196, 210), (214, 222, 220)], 5, .4, 8); d = ImageDraw.Draw(c)
    d.polygon([(0, 118), (50, 96), (104, 106), (168, 84), (230, 102), (292, 82), (350, 98), (400, 88), (400, 134), (0, 134)], fill=(156, 142, 128)); d.polygon([(0, 126), (80, 112), (170, 118), (260, 108), (340, 116), (400, 110), (400, 136), (0, 136)], fill=(140, 134, 98)); ground(c, 132, [(170, 156, 104), (148, 132, 84), (120, 104, 66), (94, 80, 52)], 5, 260, (196, 180, 124), (118, 100, 64))
    k = sprite('2k12-kub', -50, 11, 104, tint=(236, 218, 190), k=1); smoke(c, 344, 148, 96, 11, 54, -34, SOOT, 4, 150); put(c, k, 286, 190 - k.height); boom(c, 338, 150, 17, 6, 22); flames(c, 336, 162, 34, 24, 3); q = sprite('2k12-kub', -56, 9, 44, tint=(210, 190, 164), k=1); put(c, q, 214, 150 - q.height); smoke(c, 236, 134, 52, 5, 26, -20, SOOT, 8, 60)
    m = sprite('agm-78', -96, 4, 54, rot=-32); put(c, m, 250, 78); trail(c, [(168, 44), (212, 66), (254, 92)], (240, 240, 232), 1, 2.8, 4); put(c, sprite('f-4c', -56, -22, 172, rot=-4, tint=(255, 246, 230), k=1), 4, 14); put(c, sprite('tadiran-mastiff', -48, -18, 62, rot=2), 318, 16); put(c, sprite('f-15', -60, -14, 48, tint=(214, 222, 232), k=1, rot=4), 196, 8); return c
def cover_u2():
    c = ramp(W, H, [(8, 14, 44), (20, 40, 88), (52, 92, 146), (124, 164, 196), (204, 218, 220)], 1.0); stars(c, 90, 60, 9); d = ImageDraw.Draw(c); r = random.Random(5); c.paste(ramp(W, 62, [(176, 196, 204), (140, 160, 156), (118, 138, 118)]), (0, 138))
    for i in range(70): x, y = r.randrange(-20, W), r.randrange(146, H); d.polygon([(x, y), (x + r.randrange(14, 46), y - 3), (x + r.randrange(20, 50), y + r.randrange(3, 9)), (x - 6, y + 6)], fill=r.choice([(108, 128, 96), (134, 146, 108), (96, 116, 92), (150, 156, 122)]))
    trail(c, [(0, 176), (80, 168), (150, 180), (240, 164), (320, 174), (400, 160)], (92, 132, 154), 1.1); clouds(c, 128, 172, [(206, 218, 220), (232, 238, 236)], 11, .44, 6)
    trail(c, [(322, 196), (318, 160), (300, 120), (268, 92)], (238, 238, 230), 1.4, 3.4, 5); boom(c, 252, 84, 18, 5, 24); [trail(c, [(252, 84), (252 + a, 84 + b)], (255, 220, 130), .5) for a, b in ((-34, -12), (-20, 20), (24, -20), (4, -30), (30, 8))]
    put(c, sprite('u-2', -50, -20, 236, rot=5, tint=(200, 210, 230), k=1), 34, 14); trail(c, [(368, 150), (352, 128), (340, 112)], (228, 230, 226), .8, 2, 3); put(c, sprite('mig-19', -58, -16, 58, rot=16, tint=(226, 230, 236), k=1), 322, 88); return c
def cover_asad():
    c = ramp(W, H, [(6, 8, 22), (14, 18, 40), (34, 30, 56), (74, 48, 62), (126, 74, 58)], 1.15); stars(c, 170, 110, 2); ground(c, 132, [(86, 62, 54), (64, 48, 46), (42, 32, 36), (24, 20, 28)], 4, 180, (118, 84, 66), (50, 38, 40)); d = ImageDraw.Draw(c)
    for x0, y0, x1, y1, w, a in ((8, -10, 74, 72, 62, -50), (120, -14, 164, 52, 46, -54)): trail(c, [(x0 - 20, y0 - 26), (x0 + 6, y0 + 10), (x1 - 18, y1 - 22)], (255, 190, 110), 1.1, 2.4, w); put(c, sprite('qiam-1' if w > 50 else 'fateh-313', -92, 0, w, rot=a, tint=(240, 208, 184), k=1), x1 - 34, y1 - 40)
    h = sprite('_hangar', -62, 11, 232, tint=(176, 142, 136), k=1); y = 188 - h.height; smoke(c, 300, y + 26, 92, 14, 70, 40, NIGHT, 6, 170); put(c, h, 156, y); boom(c, 300, y + 28, 24, 6, 28); flames(c, 296, y + 44, 44, 34, 3); boom(c, 372, 140, 11, 3, 14); smoke(c, 372, 134, 50, 6, 28, 16, NIGHT, 9, 60)
    b = sprite('_inf', -52, 12, 88, tint=(150, 128, 128), k=1); put(c, b, 22, 192 - b.height); return c
def cover_khafji():
    c = ramp(W, H, [(26, 30, 56), (66, 56, 82), (138, 90, 88), (214, 142, 98), (246, 196, 126)], 1.0); disc(c, 150, 88, 13, (255, 232, 164)); clouds(c, 50, 104, [(150, 96, 92), (206, 136, 104)], 5, .46, 8); d = ImageDraw.Draw(c); r = random.Random(3)
    for a in range(0, 400, 17): h = r.randrange(8, 30); d.rectangle((a, 126 - h, a + r.randrange(11, 18), 128), fill=(86, 62, 72)); [d.rectangle((a + 3 + q * 4, 126 - h + 4 + p * 6, a + 4 + q * 4, 126 - h + 6 + p * 6), fill=(52, 40, 56)) for q in range(2) for p in range(h // 7)]
    d.rectangle((330, 78, 334, 126), fill=(96, 70, 78)); d.ellipse((318, 66, 346, 84), fill=(112, 82, 86)); ground(c, 126, [(184, 132, 92), (154, 106, 76), (120, 82, 62), (88, 60, 50)], 6, 260, (214, 160, 110), (118, 80, 60))
    smoke(c, 236, 122, 60, 8, 40, 30, SOOT, 5, 90); t = sprite('t-55', -118, 8, 76, tint=(186, 146, 116), k=1); put(c, t, 200, 150 - t.height); flames(c, 236, 134, 26, 22, 4); boom(c, 236, 128, 11, 5, 16)
    v = sprite('v-150', -46, 9, 70, tint=(250, 214, 178), k=1); put(c, v, 4, 162 - v.height); a = sprite('amx-30', -48, 9, 168, tint=(250, 216, 180), k=1); put(c, a, 66, 194 - a.height); ac = sprite('ac-130', -58, -10, 176, rot=2, tint=(216, 204, 214), k=1); put(c, ac, 214, 4); smoke(c, 276, 46, 30, 6, 22, -46, SOOT, 3, 50); boom(c, 282, 52, 9, 4, 16); trail(c, [(372, 126), (350, 92), (316, 66), (288, 54)], (244, 226, 196), .8, 2.4, 4); return c
def cover_spider():
    c = ramp(W, H, [(92, 142, 176), (138, 176, 194), (186, 204, 202), (226, 220, 196)], .9); clouds(c, 10, 60, [(176, 198, 208), (214, 222, 220)], 8, .46, 7); d = ImageDraw.Draw(c); r = random.Random(7)
    for x in range(-4, 404, 5): h = r.randrange(9, 22); d.polygon([(x, 116), (x + 4, 116 - h), (x + 8, 116)], fill=r.choice([(64, 92, 78), (54, 80, 70), (76, 102, 84)]))
    ground(c, 114, [(150, 156, 124), (150, 150, 142), (132, 132, 128), (104, 104, 104)], 5, 160, (170, 170, 162), (112, 112, 108)); smoke(c, 300, 116, 104, 13, 80, 46, SOOT, 4, 210)
    q = sprite('tu-22m', -62, 9, 76, tint=(214, 214, 214), k=1); put(c, q, 90, 132 - q.height); smoke(c, 128, 114, 60, 7, 36, 20, SOOT, 9, 80); flames(c, 128, 122, 22, 18, 7); s = sprite('tu-95', -56, 11, 232, tint=(236, 230, 224), k=1); y = 184 - s.height; put(c, s, 160, y); flames(c, 290, y + 58, 48, 38, 3); boom(c, 292, y + 52, 18, 6, 24)
    put(c, sprite('osa-fpv', -46, 16, 118), 6, 78); put(c, sprite('osa-fpv', -50, 10, 46, tint=(226, 230, 230), k=1), 142, 40); put(c, sprite('osa-fpv', -54, 8, 26, tint=(206, 214, 218), k=1), 214, 34); put(c, sprite('osa-fpv', -54, 8, 18, tint=(196, 206, 212), k=1), 86, 30); return c
def afloat_at(s, y0, y1):
    """Cut a sprite off along a sloping waterline: row y0 at the left end, y1 at the right end."""
    a = np.array(s); yy, xx = np.mgrid[:s.height, :s.width]; a[yy > y0 + (y1 - y0) * xx / max(1, s.width - 1)] = 0; return Image.fromarray(a)
def cover_paracel():
    c = ramp(W, H, [(74, 128, 170), (124, 168, 192), (178, 202, 200), (226, 218, 188)], .95); clouds(c, 8, 74, [(150, 184, 200), (200, 214, 212), (232, 230, 216)], 8, .52, 5); sea(c, 98, [(96, 160, 168), (58, 128, 150), (34, 96, 130), (22, 70, 106)], (196, 226, 220), 3); d = ImageDraw.Draw(c); r = random.Random(4)
    d.polygon([(8, 100), (30, 95), (92, 94), (124, 100)], fill=(228, 212, 164)); [disc(c, x, 92 - r.randrange(3), r.randrange(2, 5), r.choice([(70, 104, 66), (58, 90, 60), (88, 120, 74)])) for x in range(30, 98, 4)]; d.rectangle((0, 100, 150, 103), fill=(126, 196, 186))
    b = sprite('barnegat-class', -112, 5, 78, tint=(210, 220, 226), k=1); put(c, b, 312, 116 - b.height, 113); wake(c, 310, 392, 111, h=2)
    s = sprite('admirable-class', -62, 7, 176, tint=(236, 232, 226), k=1); y = 158 - s.height; smoke(c, 86, y + 40, 100, 13, 74, 58, SOOT, 6, 200); put(c, s, 6, y, 154); flames(c, 80, y + 50, 40, 32, 3); boom(c, 92, y + 48, 20, 5, 24); boom(c, 138, y + 46, 9, 3, 12); wake(c, 6, 178, 146, h=3, drop=5)
    p = sprite('type-010', -122, 9, 208, tint=(250, 246, 236), k=1); y = 197 - p.height; put(c, p, 188, y, 194); wake(c, 188, 396, 184, h=5, drop=-2)
    boom(c, 214, y + 48, 7, 4, 12); [trail(c, [(206, y + 48 + a), (152, 122 + a)], (255, 226, 130), .5) for a in (0, 4)]; [column(c, x, yy, w, h) for x, yy, w, h in ((186, 132, 5, 20), (206, 126, 4, 14))]; return c
def cover_yeonpyeong():
    c = ramp(W, H, [(120, 152, 172), (158, 180, 186), (196, 204, 194), (222, 216, 190)], .9); clouds(c, 6, 88, [(166, 184, 190), (204, 210, 204), (224, 222, 208)], 12, .56, 6); d = ImageDraw.Draw(c); d.polygon([(210, 100), (250, 90), (300, 94), (346, 84), (400, 92), (400, 104), (210, 104)], fill=(126, 148, 148)); sea(c, 100, [(126, 152, 150), (88, 122, 130), (56, 94, 110), (38, 70, 90)], (206, 220, 210), 8)
    k = sprite('so-1-class', -124, 6, 134, tint=(190, 200, 192), k=1); y = 138 - k.height; smoke(c, 330, y + 30, 60, 7, 40, 34, SOOT, 9, 80); put(c, k, 256, y, 135); wake(c, 256, 390, 130, h=2); boom(c, 268, y + 38, 8, 3, 14); flames(c, 334, y + 38, 18, 16, 4)
    q = sprite('pohang-class', -60, 4, 62, tint=(176, 192, 198), k=1); put(c, q, 160, 113 - q.height, 111); wake(c, 160, 222, 110, h=1)
    s = sprite('chamsuri-class', -56, 9, 244, tint=(246, 244, 238), k=1); y = 192 - s.height; put(c, s, 4, y, 188); smoke(c, 128, y + 50, 104, 13, 70, -46, SOOT, 4, 190); flames(c, 126, y + 62, 40, 32, 5); boom(c, 138, y + 58, 19, 6, 24); wake(c, 4, 250, 172, h=5, drop=8)
    trail(c, [(262, 118), (160, y + 54)], (255, 226, 140), .55); [trail(c, [(230, y + 78 + a), (292, 116 + a)], (255, 236, 160), .45) for a in (0, 5)]; column(c, 262, 162, 6, 26); column(c, 290, 154, 4, 16); return c
def cover_rimon():
    c = ramp(W, H, [(40, 92, 156), (84, 138, 186), (150, 184, 200), (214, 206, 180)], 1.0); clouds(c, 96, 140, [(196, 206, 204), (224, 220, 204)], 5, .4, 8); d = ImageDraw.Draw(c); d.polygon([(0, 158), (60, 146), (130, 154), (200, 140), (270, 150), (340, 138), (400, 148), (400, 200), (0, 200)], fill=(196, 160, 112)); ground(c, 156, [(204, 172, 122), (184, 148, 102), (158, 124, 84)], 6, 160, (226, 196, 142), (150, 114, 76)); d = ImageDraw.Draw(c); d.polygon([(246, 200), (290, 168), (330, 160), (400, 164), (400, 200)], fill=(56, 116, 146)); [d.line((x, y, x + 12, y), (120, 166, 180)) for x, y in ((300, 178), (340, 172), (322, 188), (366, 184), (280, 194))]
    m = sprite('mig-21', -118, 14, 104, rot=-10, tint=(236, 236, 232), k=1); put(c, m, 278, 22); smoke(c, 356, 44, 26, 6, 30, 42, SOOT, 3, 60); boom(c, 350, 50, 16, 4, 22); q = sprite('mig-21', -60, -12, 58, rot=18, tint=(216, 220, 222), k=1); put(c, q, 214, 96); trail(c, [(216, 124), (150, 150), (60, 156)], (240, 240, 234), .8, 1.8, 6)
    a = sprite('shafrir-2', -96, 4, 40, rot=14); put(c, a, 236, 62); trail(c, [(150, 98), (194, 86), (238, 73)], (246, 244, 236), 1, 2.4, 4); put(c, sprite('mirage-iii', -52, 26, 216, rot=8, tint=(255, 252, 246), k=1), 2, 52); put(c, sprite('f-4c', -58, -14, 82, rot=6, tint=(214, 206, 190), k=1), 76, 6); return c
def cover_indopak():
    c = ramp(W, H, [(8, 12, 30), (16, 24, 50), (32, 42, 74), (62, 62, 90), (98, 82, 94)], 1.1); stars(c, 160, 100, 6); disc(c, 60, 30, 8, (232, 230, 212)); clouds(c, 60, 116, [(34, 42, 72), (54, 58, 88), (78, 74, 98)], 7, .5, 6); d = ImageDraw.Draw(c); d.polygon([(0, 160), (40, 138), (92, 150), (150, 128), (212, 146), (276, 122), (330, 142), (400, 126), (400, 200), (0, 200)], fill=(36, 38, 58)); d.polygon([(0, 180), (90, 162), (200, 172), (300, 158), (400, 168), (400, 200), (0, 200)], fill=(24, 26, 42)); lights(c, 0, 400, 172, 198, 110, 5)
    f = sprite('rafale', -118, 14, 122, rot=-12, tint=(176, 184, 208), k=1); put(c, f, 262, 26); smoke(c, 338, 58, 30, 6, 34, 50, NIGHT, 5, 80); boom(c, 330, 62, 19, 6, 24); [trail(c, [(330, 62), (330 + a, 62 + b)], (255, 214, 130), .5) for a, b in ((-26, 22), (14, 30), (34, 10), (-10, 34))]
    m = sprite('pl-15', -98, 3, 46, rot=17, tint=(226, 220, 226), k=1); put(c, m, 222, 80); trail(c, [(118, 138), (170, 120), (224, 95)], (206, 196, 204), 1, 2.6, 4); boom(c, 222, 96, 3, 2, 8); trail(c, [(172, 150), (250, 132), (330, 120), (396, 118)], (130, 128, 152), .7, 1.4, 8)
    put(c, sprite('j-10', -50, 22, 214, rot=7, tint=(168, 180, 210), k=1), 2, 82); return c
def cover_carney():
    c = ramp(W, H, [(12, 18, 42), (28, 38, 72), (70, 66, 100), (150, 100, 104), (226, 152, 106)], 1.1); stars(c, 80, 56, 5); clouds(c, 40, 96, [(56, 56, 88), (110, 82, 100), (176, 118, 104)], 9, .48, 7); sea(c, 104, [(128, 98, 108), (74, 72, 100), (40, 48, 80), (20, 28, 56)], (190, 150, 140), 5, (330, (250, 180, 120)))
    b = sprite('_bulker', -118, 4, 108, tint=(150, 120, 132), k=1); y = 118 - b.height; smoke(c, 346, y + 18, 58, 6, 40, 30, NIGHT, 7, 80); put(c, b, 286, y, 115); flames(c, 344, y + 20, 14, 12, 3); wake(c, 286, 394, 113, (190, 160, 160), h=1)
    s = sprite('burke', -60, 7, 282, tint=(166, 170, 198), k=1); y = 186 - s.height; put(c, s, 2, y, 181); wake(c, 2, 286, 172, (206, 190, 196), h=4, drop=7); x0 = 208; smoke(c, x0, y + 58, 34, 9, 34, -16, [(150, 130, 136), (186, 160, 156), (220, 190, 172)], 3, 90); boom(c, x0, y + 50, 7, 3, 12); trail(c, [(x0, y + 48), (x0 + 6, 96), (x0 + 22, 62)], (238, 214, 196), 1.4, 2.6, 6); m = sprite('sm2', -96, 3, 34, rot=66, tint=(240, 226, 220), k=1); put(c, m, x0 + 14, 0)
    for x, yy, w, q in ((318, 26, 46, -4), (262, 48, 30, -3), (366, 58, 24, -4)): put(c, sprite('shahed-131', -122, -16, w, rot=-q, tint=(150, 140, 160), k=1), x, yy)
    boom(c, 292, 20, 11, 5, 18); return c
def cover_iran24():
    c = ramp(W, H, [(4, 6, 20), (10, 16, 40), (24, 28, 62), (58, 44, 76), (112, 70, 76)], 1.15); stars(c, 190, 120, 3); d = ImageDraw.Draw(c); r = random.Random(8)
    for x0, y0, x1, y1, k in ((30, -10, 96, 66, 1.2), (110, -10, 150, 50, 1), (330, -10, 300, 58, 1), (396, 6, 350, 66, .9)): trail(c, [(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2), (x1, y1)], (255, 176, 104), k, 2.0, x0 + 9)
    for x, y, q in ((96, 68, 11), (300, 60, 13), (150, 52, 7), (352, 68, 8)): boom(c, x, y, q, x, 18)
    for a, b, e, f in ((60, 150, 94, 74), (196, 152, 296, 66), (176, 150, 152, 58), (330, 148, 350, 76)): trail(c, [(a, b), ((a + e) / 2 + 6, (b + f) / 2), (e, f)], (214, 214, 226), .7, 1.6, a)
    for a in range(0, 400, 12): h = r.randrange(8, 34) if 120 < a < 330 else r.randrange(5, 16); d = ImageDraw.Draw(c); d.rectangle((a, 152 - h, a + r.randrange(8, 14), 154), fill=(22, 24, 44)); [d.point((a + r.randrange(1, 9), 152 - r.randrange(2, max(3, h))), (250, 212, 136)) for _ in range(4)]
    ground(c, 152, [(66, 54, 60), (50, 42, 50), (34, 30, 42), (20, 20, 32)], 4, 170, (92, 76, 70), (40, 36, 46)); q = sprite('emad', -92, 0, 66, rot=-46, tint=(250, 214, 190), k=1); put(c, q, 214, -6); trail(c, [(176, -26), (206, -14), (222, 0)], (255, 200, 130), 1.4, 2.6)
    a = sprite('arrow-3', -48, 10, 104, tint=(168, 158, 176), k=1); put(c, a, 8, 194 - a.height); f = sprite('eurofighter-typhoon', -54, -10, 96, rot=4, tint=(150, 158, 190), k=1); put(c, f, 286, 96); i = sprite('iron-dome', -126, 10, 74, tint=(158, 148, 166), k=1); put(c, i, 312, 195 - i.height); return c
def cover_b59():
    c = ramp(W, H, [(6, 10, 26), (12, 20, 42), (24, 34, 62), (44, 52, 80)], 1.1); stars(c, 150, 88, 9); clouds(c, 40, 92, [(20, 30, 54), (36, 46, 72)], 6, .46, 7); sea(c, 96, [(34, 48, 74), (22, 36, 62), (14, 24, 48), (8, 14, 32)], (92, 112, 142), 7, (262, (240, 236, 200)))
    [(boom(c, x, y, q, x, 10), disc(c, x, y, 2, (255, 252, 232)), trail(c, [(x + 3, y - 22), (x, y - 4)], (190, 192, 200), .6, 1.4, x)) for x, y, q in ((262, 46, 6), (300, 34, 5), (226, 30, 4))]; put(c, sprite('s-2-tracker', -56, -14, 108, rot=3, tint=(150, 160, 184), k=1), 290, 2); e = sprite('essex-class', -64, 3, 84, tint=(80, 90, 116), k=1); put(c, e, 8, 104 - e.height, 102); lights(c, 14, 88, 88, 98, 10, 4)
    f = sprite('fletcher-class', -118, 5, 196, tint=(142, 156, 184), k=1); y = 142 - f.height; ov = Image.new('RGBA', (W, H)); q = ImageDraw.Draw(ov); q.polygon([(248, y + 34), (120, 134), (150, 168)], fill=(244, 240, 206, 78)); c.alpha_composite(ov); put(c, f, 198, y, 138); wake(c, 198, 394, 132, (150, 170, 194), h=3); disc(c, 249, y + 34, 3, (255, 252, 226))
    s = sprite('foxtrot-class', -58, 8, 248, tint=(206, 212, 222), k=1); y = 200 - s.height; put(c, afloat_at(s, 158 - y, 181 - y), 6, y); wake(c, 8, 256, 157, (190, 206, 220), h=4, drop=23); column(c, 292, 176, 7, 24, (190, 206, 222)); column(c, 318, 166, 5, 16, (170, 188, 208)); return c
def cover_dena():
    c = ramp(W, H, [(58, 116, 160), (110, 158, 184), (170, 194, 192), (228, 206, 164)], .95); clouds(c, 8, 60, [(140, 176, 192), (192, 206, 200), (230, 218, 190)], 5, .5, 6); wl = 88; sea(c, 78, [(88, 140, 158), (64, 118, 144)], (196, 222, 216), 5); t = sprite('_tarangini', -70, 4, 40, tint=(214, 214, 206), k=1); put(c, t, 340, 82 - t.height)
    split_sea(c, wl, [(48, 118, 146), (30, 92, 126), (18, 66, 102), (12, 44, 78), (8, 26, 54)], (62, 112, 138), (190, 216, 212), (92, 150, 168)); column(c, 156, wl, 17, 74, (226, 236, 234)); afloat(c, 'moudge-class', 206, 128, wl, (214, 222, 222)); wake(c, 128, 336, wl - 1, (222, 234, 232), h=2)
    boom(c, 158, 112, 14, 5, 20); [disc(c, 158 + a, 112 + b, q, (140, 192, 204)) for a, b, q in ((-24, -4, 3), (22, 4, 2), (-14, 18, 2), (18, -12, 3), (4, 22, 2), (-6, -20, 2))]
    m = sprite('mk48', -106, 2, 40, rot=-16, tint=(176, 206, 200), k=1); put(c, m, 206, 124); trail(c, [(262, 150), (242, 143)], (132, 180, 194), .7, 1.4, 3); put(c, sprite('los-angeles-class', -122, 7, 178, tint=(134, 172, 190), k=1), 214, 146); return c
def cover_sanluis():
    c = ramp(W, H, [(18, 26, 40), (36, 48, 64), (66, 78, 92), (100, 108, 114)], 1.05); clouds(c, 4, 66, [(30, 40, 56), (52, 64, 80), (78, 90, 102)], 14, .66, 6); wl = 84; sea(c, 74, [(50, 66, 80), (38, 54, 70)], (106, 122, 134), 6)
    split_sea(c, wl, [(38, 76, 94), (26, 58, 78), (16, 42, 62), (10, 28, 46), (6, 18, 32)], (48, 64, 80), (170, 188, 196), (80, 116, 132)); afloat(c, 'type21', 176, 214, wl, (190, 200, 210)); wake(c, 206, 392, wl - 1, (206, 216, 222), h=2); s = sprite('sh-3', -118, 6, 74, tint=(150, 162, 178), k=1); put(c, s, 34, 8); trail(c, [(76, 30), (76, 84), (75, 104)], (190, 200, 204), .5); disc(c, 75, 107, 3, (206, 160, 70))
    trail(c, [(216, 86), (196, 98), (172, 106)], (120, 130, 134), .5); d = ImageDraw.Draw(c); d.ellipse((160, 103, 176, 110), fill=(214, 172, 62)); d.ellipse((162, 104, 172, 107), fill=(246, 214, 118)); [d.arc((168 - q, 106 - q, 168 + q, 106 + q), 110, 250, fill=(126, 190, 204)) for q in (14, 20, 26)]
    m = sprite('sst-4', -76, 2, 40, rot=22, tint=(196, 206, 196), k=1); put(c, m, 116, 114); trail(c, [(72, 150), (96, 139), (118, 128)], (134, 174, 190), .7, 1.4, 3); s = sprite('type-209', -56, 7, 190, tint=(150, 186, 204), k=1); put(c, s, 6, 197 - s.height); [disc(c, x, y, q, (126, 168, 186)) for x, y, q in ((258, 128, 3), (270, 150, 2), (246, 160, 2), (300, 140, 4), (318, 166, 2), (286, 172, 3), (340, 126, 2))]; return c
def cover_morvarid():
    c = ramp(W, H, [(74, 132, 172), (128, 170, 192), (186, 202, 198), (228, 214, 176)], .9); clouds(c, 8, 62, [(166, 194, 206), (208, 218, 214)], 11, .46, 7); sea(c, 96, [(104, 150, 158), (66, 118, 136), (42, 88, 112), (28, 62, 88)], (170, 202, 200), 5)
    q = sprite('_platform', -58, 7, 78, tint=(206, 204, 200), k=1); smoke(c, 316, 60, 60, 8, 48, 46, SOOT, 6, 90); put(c, q, 280, 112 - q.height, 108); flames(c, 314, 66, 20, 20, 4)
    s = sprite('osa-class', -120, 6, 84, tint=(190, 194, 196), k=1); y = 142 - s.height; smoke(c, 352, y + 18, 70, 10, 44, 24, SOOT, 9, 110); put(c, s, 306, y, 139); flames(c, 350, y + 26, 34, 26, 5); boom(c, 342, y + 24, 12, 6, 18); wake(c, 304, 392, 136, (220, 230, 226), h=2)
    put(c, sprite('f-4c', -58, -18, 118, rot=5), 236, 4); m = sprite('harpoon', -96, 3, 52, rot=6, tint=(246, 242, 232), k=1); put(c, m, 222, 98); trail(c, [(62, 146), (112, 108), (222, 104)], (238, 238, 230), 1, 2.4, 5); boom(c, 222, 104, 3, 2, 8)
    k = sprite('kaman-class', -56, 8, 240, tint=(236, 234, 228), k=1); y = 194 - k.height; put(c, k, 6, y, 190); wake(c, 4, 250, 177, (226, 236, 234), h=4, drop=12); return c
def cover_canyon():
    c = ramp(W, H, [(6, 8, 24), (14, 20, 44), (30, 34, 62), (70, 52, 72), (120, 76, 70)], 1.15); stars(c, 160, 96, 6); d = ImageDraw.Draw(c); r = random.Random(9)
    for a in range(0, 400, 13): h = r.randrange(5, 22); d.rectangle((a, 126 - h, a + r.randrange(9, 16), 128), fill=(22, 22, 40)); [d.point((a + r.randrange(2, 10), 126 - r.randrange(2, max(3, h))), (250, 208, 128)) for _ in range(4)]
    for x, a in ((46, .12), (96, -.18), (150, .1), (214, -.1), (268, .2), (330, -.14), (376, .06)): trail(c, [(x, 126), (x + 118 * a, 40), (x + 170 * a, 2)], (255, 206, 120), .5); [disc(c, x + 170 * a * q, 126 - 124 * q, 1, (255, 240, 190)) for q in (.3, .5, .72, .9)]
    ground(c, 126, [(80, 62, 58), (60, 46, 50), (40, 32, 40), (22, 20, 30)], 4, 180, (110, 82, 68), (46, 38, 44)); v = sprite('_barracks', -58, 12, 164, tint=(166, 138, 136), k=1); smoke(c, 316, 140, 100, 14, 76, -36, NIGHT, 5, 180); put(c, v, 228, 188 - v.height); boom(c, 316, 146, 22, 6, 26); flames(c, 312, 162, 48, 32, 3); boom(c, 262, 152, 11, 3, 14)
    put(c, sprite('f-111', -54, -16, 236, rot=6, tint=(170, 164, 176), k=1), 6, 26); put(c, sprite('f-111', -60, -12, 70, rot=4, tint=(110, 112, 140), k=1), 246, 14)
    for x, y, q in ((126, 104, -32), (178, 134, -40)): m = sprite('gbu-10', -92, 0, 34, rot=q, tint=(210, 190, 176), k=1); put(c, m, x, y)
    return c
def cover_swift():
    c = ramp(W, H, [(44, 92, 150), (90, 138, 180), (150, 182, 200), (210, 216, 210)], .9); clouds(c, 10, 60, [(150, 184, 204), (200, 216, 222)], 15, .44, 8); d = ImageDraw.Draw(c)
    for base, col, hi, P in ((168, (112, 132, 152), (226, 234, 238), [(0, 118), (44, 92), (84, 114), (126, 84), (170, 110), (214, 88), (262, 116), (306, 90), (352, 112), (400, 94)]), (200, (70, 92, 96), (196, 210, 214), [(0, 150), (40, 132), (90, 156), (140, 130), (196, 158), (250, 134), (300, 160), (350, 138), (400, 152)])):
        d.polygon(P + [(400, base), (0, base)], fill=col); [d.polygon([(x, y), (x - 15, y + 15), (x - 5, y + 11), (x + 1, y + 17), (x + 7, y + 10), (x + 16, y + 15)], fill=hi) for i, (x, y) in enumerate(P) if 0 < i < len(P) - 1 and y < min(P[i - 1][1], P[i + 1][1])]
    d.rectangle((0, 168, W, H), fill=(70, 92, 96)); ground(c, 172, [(84, 106, 92), (66, 88, 76), (50, 70, 62)], 3, 120, (104, 126, 104), (48, 66, 58))
    smoke(c, 306, 72, 72, 8, 36, 52, SOOT, 7, 100); put(c, sprite('mig-21', -122, 14, 128, rot=-14), 262, 46); boom(c, 304, 76, 14, 5, 20); flames(c, 308, 86, 16, 16, 4); trail(c, [(176, 106), (212, 102), (252, 92)], (246, 248, 242), .8, 2.4); m = sprite('aim-120', -96, 0, 34, rot=12); put(c, m, 250, 80)
    d.pieslice((342, 122, 366, 142), 180, 360, fill=(232, 120, 52)); [d.line((x, 132, 354, 150), fill=(206, 206, 196)) for x in (343, 351, 358, 365)]; d.rectangle((353, 150, 355, 154), fill=(40, 44, 46)); put(c, sprite('f-16c', -56, -18, 196, rot=6), 4, 62); put(c, sprite('jf-17', -62, -14, 66, rot=4, tint=(206, 218, 230), k=1), 108, 12); return c
def cover_midnight():
    c = ramp(W, H, [(4, 6, 18), (10, 14, 34), (20, 24, 50), (42, 36, 62), (74, 50, 62)], 1.1); stars(c, 200, 84, 8); f = sprite('_fordow', -90, 0, 400, tint=(170, 158, 172), k=1); put(c, f, 0, 214 - f.height); q = f.width / 190; x = 200 + 6 * q; top = 214 - f.height + 3; hall = 214 - 12 * q; trail(c, [(x, -4), (x, 14)], (206, 196, 196), .7, 1.6, 4); m = sprite('gbu-57', -90, 0, 15, rot=-90, tint=(220, 206, 200), k=1); put(c, m, round(x - m.width / 2), top + 34); boom(c, x, hall, 15, 6, 22); boom(c, x - 44, hall + 3, 8, 3, 14); boom(c, x + 48, hall + 3, 8, 5, 14)
    m = sprite('gbu-57', -90, 0, 15, rot=-90, tint=(210, 200, 204), k=1); put(c, m, round(x - m.width / 2), 14); put(c, sprite('b-2', -44, -26, 176, rot=4, tint=(140, 146, 172), k=1), 6, 2); put(c, sprite('b-2', -50, -20, 72, rot=2, tint=(108, 114, 142), k=1), 318, 4); return c
def cover_kyiv():
    c = ramp(W, H, [(6, 8, 24), (14, 18, 42), (30, 30, 58), (62, 46, 68), (104, 66, 70)], 1.1); stars(c, 170, 96, 3); d = ImageDraw.Draw(c); r = random.Random(14)
    for a, w, h in ((8, 20, 34), (34, 16, 52), (54, 24, 26), (232, 18, 40), (254, 26, 58), (284, 16, 34), (304, 22, 66), (330, 28, 44), (362, 18, 56), (382, 20, 30)): d.rectangle((a, 146 - h, a + w, 148), fill=(20, 22, 42)); [d.rectangle((a + 3 + i * 4, 146 - h + 4 + j * 5, a + 4 + i * 4, 146 - h + 5 + j * 5), fill=(250, 208, 128) if r.random() < .3 else (34, 38, 62)) for i in range((w - 3) // 4) for j in range((h - 4) // 5)]
    d.rectangle((205, 78, 209, 148), fill=(26, 28, 48)); d.polygon([(200, 148), (207, 60), (214, 148)], fill=(26, 28, 48)); d.line((207, 60, 207, 42), fill=(70, 72, 96)); disc(c, 207, 42, 1, (255, 90, 70)); ground(c, 146, [(58, 50, 60), (46, 42, 52), (32, 30, 42), (20, 20, 32)], 5, 150, (80, 70, 74), (36, 34, 46))
    for pts in ([(148, 104), (196, 60), (262, 34)], [(150, 108), (210, 82), (296, 82)], [(146, 100), (166, 46), (168, 14)]): trail(c, pts, (232, 224, 214), .8, 2.2, pts[2][0])
    trail(c, [(420, -44), (370, -16), (330, 5)], (255, 178, 108), 1.6, 3.4, 5); m = sprite('kinzhal', -90, 0, 74, rot=-28, tint=(255, 226, 200), k=1, flip=True); put(c, m, 268, -6); boom(c, 264, 34, 14, 4, 22); boom(c, 300, 82, 12, 7, 20); boom(c, 168, 14, 8, 9, 16); m = sprite('_pac3', -92, 0, 40, rot=24, tint=(226, 220, 214), k=1); put(c, m, 214, 40)
    p = sprite('patriot', -52, 9, 190, tint=(160, 158, 180), k=1); put(c, p, 4, 194 - p.height); return c
def cover_sevastopol():
    c = ramp(W, H, [(8, 10, 26), (18, 22, 46), (40, 36, 62), (86, 56, 66), (146, 84, 62)], 1.15); stars(c, 140, 90, 9); d = ImageDraw.Draw(c); d.polygon([(0, 104), (70, 90), (150, 98), (240, 84), (320, 94), (400, 86), (400, 124), (0, 124)], fill=(24, 24, 42)); lights(c, 4, 396, 98, 110, 70, 5); sea(c, 112, [(96, 62, 66), (62, 46, 62), (36, 34, 54), (20, 22, 40)], (150, 96, 78), 5)
    v = sprite('_dock-kilo', -62, 16, 336, tint=(170, 150, 152), k=1); y = 198 - v.height; s = sprite('ropucha-class', -112, 6, 150, tint=(150, 140, 156), k=1); smoke(c, 322, 78, 88, 14, 80, 40, NIGHT, 8, 190); put(c, s, 246, 124 - s.height, 122); flames(c, 318, 102, 56, 40, 6); boom(c, 306, 94, 15, 5, 22); wake(c, 246, 392, 121, (150, 130, 132), h=1)
    smoke(c, 214, 142, 110, 13, 72, -34, NIGHT, 5, 200); put(c, v, 30, y); boom(c, 214, 148, 22, 6, 26); flames(c, 212, 160, 40, 34, 3); m = sprite('storm-shadow', -98, 2, 92, rot=-16, tint=(210, 196, 200), k=1); put(c, m, 62, 34); trail(c, [(-10, 8), (30, 24), (64, 42)], (196, 176, 176), .8, 2.2, 3); put(c, sprite('su-24', -58, -14, 62, rot=2, tint=(110, 114, 142), k=1), 8, 60); return c
def cover_langvei():
    c = ramp(W, H, [(8, 12, 22), (18, 26, 38), (34, 44, 54), (58, 66, 64)], 1.1); clouds(c, 30, 96, [(24, 34, 46), (40, 50, 58)], 5, .55, 6); d = ImageDraw.Draw(c); d.polygon([(0, 100), (50, 70), (100, 86), (160, 58), (220, 84), (290, 62), (350, 82), (400, 66), (400, 124), (0, 124)], fill=(20, 30, 36)); d.polygon([(0, 114), (70, 96), (150, 108), (240, 92), (330, 106), (400, 94), (400, 128), (0, 128)], fill=(28, 40, 40))
    for x, y, q in ((112, 24, 5), (224, 16, 6), (318, 32, 5)): ov = Image.new('RGBA', (W, H)); o = ImageDraw.Draw(ov); [o.ellipse((x - k, y - k, x + k, y + k), fill=(255, 240, 190, a)) for k, a in ((44, 18), (30, 28), (18, 44))]; c.alpha_composite(ov); disc(c, x, y, q - 2, (255, 252, 226)); trail(c, [(x - 5, y - 22), (x - 1, y - 4)], (170, 178, 176), .6, 1.2, x)
    ground(c, 118, [(86, 84, 62), (68, 66, 52), (48, 48, 42), (30, 32, 32)], 7, 280, (116, 112, 82), (50, 50, 42)); b = sprite('_bunker', -56, 13, 138, tint=(196, 188, 168), k=1); y = 158 - b.height; put(c, b, 256, y); smoke(c, 356, y + 26, 60, 7, 40, 20, NIGHT, 5, 80); flames(c, 356, y + 34, 20, 20, 3)
    ov = Image.new('RGBA', (W, H)); o = ImageDraw.Draw(ov); o.polygon([(141, 146), (262, 108), (300, 158)], fill=(255, 246, 200, 44)); c.alpha_composite(ov); m = sprite('pt-76', -54, 9, 66, tint=(140, 144, 132), k=1); put(c, m, 214, 134 - m.height); smoke(c, 238, 116, 54, 6, 34, -20, NIGHT, 7, 70); flames(c, 238, 126, 26, 24, 4)
    m = sprite('pt-76', -46, 10, 190, tint=(206, 204, 184), k=1); y = 190 - m.height; put(c, m, 2, y); boom(c, 201, y + 30, 10, 4, 14); disc(c, 141, y + 41, 3, (255, 252, 226)); trail(c, [(212, y + 29), (330, 134)], (255, 236, 170), .5); boom(c, 332, 134, 9, 5, 14); g_ = sprite('_m40-crew', -52, 12, 96, tint=(206, 200, 180), k=1, flip=True); put(c, g_, 298, 196 - g_.height); return c
def cover_khasham():
    c = ramp(W, H, [(6, 8, 20), (14, 18, 38), (32, 32, 54), (66, 50, 58), (108, 72, 58)], 1.15); stars(c, 180, 104, 10); d = ImageDraw.Draw(c); ground(c, 116, [(104, 82, 64), (82, 64, 54), (56, 46, 44), (32, 28, 34)], 6, 300, (134, 108, 80), (62, 50, 46))
    p = sprite('_gasplant', -62, 9, 150, tint=(150, 142, 150), k=1); put(c, p, 250, 130 - p.height); put(c, sprite('ac-130', -60, -20, 196, rot=4, tint=(130, 132, 156), k=1), 8, 0)
    for x, y, q in ((60, 128, 1), (112, 122, 2), (164, 126, 3)): trail(c, [(98 + q * 5, 62), (x, y)], (255, 226, 150), .5); smoke(c, x, y, 30 + q * 3, 7, 28, 10 * q - 16, NIGHT, q, 60)
    for x, w, y in ((36, 56, 134), (138, 50, 130)): s = sprite('t-72', -50, 8, w, tint=(140, 126, 118), k=1); put(c, s, x, y - s.height); flames(c, x + w * .45, y - s.height * .5, w * .5, w * .5, x); boom(c, x + w * .5, y - s.height * .6, 9, x, 16)
    boom(c, 112, 122, 12, 4, 18); m = sprite('m-atv', -52, 10, 142, tint=(196, 182, 170), k=1, flip=True); put(c, m, 252, 194 - m.height); [trail(c, [(296, 127 + i), (196, 126 + i * 3)], (255, 236, 170), .5) for i in (0, 3)]; boom(c, 300, 128, 5, 3, 10); return c
def cover_jan13():
    c = ramp(W, H, [(40, 88, 148), (84, 134, 178), (146, 178, 198), (212, 214, 202)], .9); clouds(c, 14, 66, [(150, 184, 204), (202, 216, 220)], 21, .42, 8); d = ImageDraw.Draw(c); r = random.Random(3); sea(c, 134, [(98, 142, 162), (66, 112, 140), (44, 86, 118)], (160, 194, 204), 4); d.polygon([(214, 150), (250, 139), (300, 136), (350, 141), (392, 152), (330, 160), (262, 159)], fill=(122, 134, 96)); d.polygon([(250, 141), (300, 138), (346, 143), (300, 147)], fill=(96, 114, 80)); [d.line((x, y, x + 12, y), fill=(222, 214, 180)) for x, y in ((226, 152), (262, 159), (318, 160), (366, 154))]
    for y0, col, hi in ((176, (222, 230, 232), (248, 250, 246)),):
        for i in range(30): x = r.randrange(-20, W); q = r.randrange(10, 22); d.ellipse((x, y0 - q * .4, x + q * 2.4, y0 + q), fill=col); d.ellipse((x + 3, y0 - q * .4, x + q * 1.6, y0 + q * .3), fill=hi)
        d.rectangle((0, y0 + 9, W, H), fill=col)
    smoke(c, 308, 60, 62, 7, 34, 50, SOOT, 6, 96); put(c, sprite('mig-19', -118, 12, 124, rot=-12), 262, 34); boom(c, 304, 62, 12, 5, 18); flames(c, 308, 72, 14, 14, 4); put(c, sprite('mig-19', -114, 8, 60, rot=6, tint=(214, 224, 232), k=1), 214, 104); trail(c, [(184, 98), (226, 88), (282, 68)], (246, 246, 240), .8, 2.4); put(c, sprite('aim-9b', -96, 0, 28, rot=16), 254, 64)
    put(c, sprite('f-104', -58, -18, 200, rot=6), 2, 52); put(c, sprite('f-104', -62, -14, 74, rot=4, tint=(212, 222, 230), k=1), 100, 10); return c
# ---------- Tonkin Gulf to Amami ----------
DAY, HAZE = [(74, 122, 164), (120, 162, 188), (174, 198, 200), (224, 218, 194)], [(104, 140, 164), (150, 176, 184), (196, 206, 194), (226, 216, 184)]
SEAD, DUSK = [(98, 150, 164), (62, 120, 146), (38, 90, 124), (24, 64, 100)], [(26, 34, 66), (72, 62, 98), (150, 92, 102), (226, 142, 96), (246, 196, 126)]
NSKY, NSEA = [(8, 12, 28), (16, 24, 46), (30, 42, 68), (54, 62, 86)], [(34, 48, 74), (22, 36, 60), (14, 24, 46), (8, 14, 32)]
def tracers(c, x0, y0, x1, y1, n=7, col=(255, 226, 130), arc=0, w=.5):
    for i in range(n): a, b = (i + .15) / n, (i + .55) / n; f = lambda q: (x0 + (x1 - x0) * q, y0 + (y1 - y0) * q - arc * 4 * q * (1 - q)); trail(c, [f(a), f(b)], col, w)
def ridge(c, pts, col, base): ImageDraw.Draw(c).polygon([*pts, (W, base), (0, base)], fill=col)
def glow(c, x, y, R, col=(255, 190, 96)):
    ov = Image.new('RGBA', (W, H)); o = ImageDraw.Draw(ov); [o.ellipse((x - R * k, y - R * k, x + R * k, y + R * k), fill=(*col, a)) for k, a in ((1, 16), (.7, 26), (.42, 44))]; c.alpha_composite(ov)
def beam(c, pts, a=70): ov = Image.new('RGBA', (W, H)); ImageDraw.Draw(ov).polygon(pts, fill=(244, 240, 206, a)); c.alpha_composite(ov)
def fly(c, name, x, y, w, az=-56, el=-18, rot=5, tint=(246, 246, 240), **k): put(c, sprite(name, az, el, w, rot=rot, tint=tint, k=1, **k), x, y)
def cover_maddox():
    c = ramp(W, H, DAY, .95); clouds(c, 8, 72, [(150, 182, 200), (200, 214, 212), (234, 230, 214)], 21, .52, 5); sea(c, 100, SEAD, (200, 226, 222), 4)
    for x, y, w, k in ((292, 108, 40, 1), (346, 113, 52, 2), (232, 105, 30, 3)): b = sprite('p-4-class', -64, 7, w, tint=(206, 216, 220), k=1, flip=True); put(c, b, x, y + 8 - b.height, y + 6); wake(c, x, x + w + 16, y + 4, h=2, seed=k)
    [column(c, *q) for q in ((284, 112, 5, 28), (338, 106, 4, 22), (270, 122, 6, 34))]; boom(c, 366, 108, 6, 4, 12)
    s = sprite('_sumner', -60, 7, 262, tint=(240, 240, 234), k=1); y = 182 - s.height; put(c, s, 4, y, 178); wake(c, 0, 268, 160, h=5, drop=17); boom(c, 232, y + 50, 8, 3, 14); tracers(c, 238, y + 48, 336, 100, 4, arc=5); trail(c, [(330, 168), (398, 150)], (222, 238, 236), .7, 1.5); trail(c, [(316, 186), (398, 172)], (222, 238, 236), .7, 1.5, 5)
    fly(c, 'f-8', 14, 8, 104, rot=4); fly(c, 'f-8', 116, 10, 52, rot=4, tint=(214, 222, 230)); return c
def cover_pueblo():
    c = ramp(W, H, [(118, 132, 148), (152, 164, 174), (186, 192, 190), (212, 210, 200)], .9); clouds(c, 0, 84, [(134, 146, 160), (172, 180, 184), (204, 206, 200)], 9, .62, 6); r = random.Random(3); d = ImageDraw.Draw(c)
    P = [(0, 96), (40, 84), (84, 90), (130, 76), (180, 88), (230, 72), (286, 86), (340, 78), (400, 88)]; ridge(c, P, (146, 158, 170), 104); [d.line((x, y, x + 8, y + 4), (222, 226, 226)) for x, y in P]; sea(c, 100, [(104, 128, 142), (74, 100, 118), (50, 76, 96), (34, 56, 78)], (184, 200, 204), 5)
    b = sprite('so-1-class', -116, 7, 118, tint=(206, 214, 220), k=1); put(c, b, 274, 124 - b.height, 121); wake(c, 270, 396, 118, h=2); boom(c, 356, 98, 5, 3, 10); [(lambda q: (put(c, q, x, y - q.height, y - 2), wake(c, x, x + 46, y - 3, h=2, seed=x)))(sprite('p-4-class', -118, 8, 40, tint=(200, 210, 216), k=1)) for x, y in ((222, 116), (346, 146))]
    s = sprite('pueblo', -56, 9, 232, tint=(244, 244, 240), k=1); y = 186 - s.height; smoke(c, 112, y + 30, 40, 8, 26, -30, SOOT, 6, 50); put(c, s, 12, y, 182); wake(c, 6, 246, 166, h=4, drop=14); boom(c, 141, y + 69, 7, 4, 12); tracers(c, 352, 100, 148, y + 66, 7)
    fly(c, 'mig-21', 16, 8, 86, rot=6, tint=(226, 232, 236)); fly(c, 'mig-21', 104, 22, 44, rot=6, tint=(206, 214, 222)); [d.point((r.randrange(W), r.randrange(H)), (236, 238, 238)) for _ in range(120)]; return c
def cover_liberty():
    c = ramp(W, H, [(46, 104, 160), (96, 148, 186), (158, 190, 202), (222, 218, 192)], .95); clouds(c, 40, 84, [(176, 202, 208), (220, 224, 212)], 14, .42, 7); sea(c, 98, [(70, 146, 170), (36, 112, 148), (20, 84, 126), (14, 60, 100)], (190, 226, 226), 6)
    s = sprite('liberty', -60, 7, 268, tint=(244, 244, 238), k=1); y = 176 - s.height; smoke(c, 236, y + 36, 78, 14, 70, 56, SOOT, 7, 170); put(c, s, 66, y, 172); flames(c, 232, y + 44, 40, 30, 4); boom(c, 206, y + 48, 12, 3, 18); wake(c, 60, 340, 156, h=5, drop=15); column(c, 252, 170, 13, 66); smoke(c, 160, y + 36, 40, 6, 28, 26, SOOT, 9, 50)
    for x, yy, w in ((4, 178, 62), (14, 132, 34)): b = sprite('_p6', -58, 9, w, tint=(226, 228, 220), k=1); put(c, b, x, yy - b.height, yy - 2); wake(c, x - 2, x + w + 2, yy - 5, h=3, seed=x + 2)
    trail(c, [(72, 180), (246, 172)], (224, 240, 238), .7, 1.4); fly(c, 'mirage-iii', 8, 6, 116, rot=-10); fly(c, 'super-mystere', 132, 4, 58, rot=-8, tint=(214, 224, 234)); tracers(c, 122, 60, 196, y + 44, 5); return c
def cover_chongwu():
    c = ramp(W, H, NSKY, 1.1); stars(c, 120, 80, 6); disc(c, 44, 26, 8, (232, 230, 210)); clouds(c, 40, 92, [(26, 36, 60), (44, 54, 80)], 5, .5, 6); sea(c, 100, NSEA, (88, 106, 136), 4, (282, (240, 150, 70)))
    for x, y in ((210, 30), (330, 22)): glow(c, x, y, 34, (255, 240, 190)); disc(c, x, y, 3, (255, 252, 226)); trail(c, [(x + 4, y - 20), (x + 1, y - 4)], (170, 178, 186), .6, 1.2, x)
    b = sprite('admirable-class', -60, 7, 176, tint=(150, 160, 188), k=1, flip=True); y = 134 - b.height; glow(c, 300, y + 34, 60); smoke(c, 306, y + 34, 74, 12, 56, 44, NIGHT, 8, 140); put(c, b, 212, y, 130); flames(c, 304, y + 40, 40, 32, 4); boom(c, 352, y + 40, 15, 5, 22); column(c, 374, 128, 9, 46, (206, 214, 224)); wake(c, 214, 390, 126, (180, 196, 216), h=2)
    for x, yy, w in ((2, 194, 196), (112, 142, 70)): g = sprite('type-062', -52, 9, w, tint=(150, 164, 190), k=1); put(c, g, x, yy - g.height, yy - 4); wake(c, x, x + w + 4, yy - 4 - w // 14, (190, 206, 222), h=4, drop=w // 16, seed=x + 3)
    [tracers(c, x0, y0, x1, y1, 7, arc=4) for x0, y0, x1, y1 in ((146, 160, 276, 112), (152, 164, 296, 116), (170, 126, 262, 108))]; boom(c, 144, 160, 6, 2, 10); p = sprite('_p6', -56, 9, 92, tint=(140, 152, 180), k=1); put(c, p, 214, 192 - p.height, 188); wake(c, 212, 310, 183, (180, 196, 216), h=4, drop=4); return c
def cover_donghoi():
    c = ramp(W, H, HAZE, .95); clouds(c, 6, 80, [(166, 186, 190), (208, 212, 200), (230, 222, 196)], 17, .56, 6); ridge(c, [(0, 98), (50, 90), (110, 95), (170, 84), (230, 94), (300, 88), (400, 96)], (134, 152, 150), 104); sea(c, 101, [(116, 158, 158), (78, 126, 138), (48, 96, 118), (30, 68, 96)], (208, 222, 212), 7)
    g = sprite('galveston-class', -64, 6, 122, tint=(206, 214, 218), k=1); put(c, g, 6, 122 - g.height, 119); wake(c, 4, 132, 116, h=2); boom(c, 118, 100, 5, 3, 10)
    s = sprite('gearing-class', -120, 7, 262, tint=(240, 240, 232), k=1); y = 186 - s.height; smoke(c, 178, y + 62, 96, 14, 70, 30, SOOT, 6, 190); put(c, s, 134, y, 181); flames(c, 176, y + 66, 46, 36, 4); boom(c, 172, y + 60, 17, 5, 24); wake(c, 130, 398, 176, h=4, drop=-14); [column(c, *q) for q in ((116, 176, 9, 48), (92, 162, 6, 28))]
    fly(c, 'mig-17', 10, 10, 132, az=-58, el=-20, rot=-12); fly(c, 'mig-17', 170, 6, 54, rot=-6, tint=(212, 220, 226)); m = sprite('_bomb', -70, -8, 20, rot=-30); put(c, m, 122, 82); return c
def cover_abkhazia():
    c = ramp(W, H, DUSK, .95); disc(c, 92, 92, 13, (255, 234, 176)); clouds(c, 30, 82, [(190, 116, 108), (236, 164, 116)], 6, .46, 7); ridge(c, [(0, 98), (40, 82), (92, 92), (150, 70), (204, 88), (262, 66), (320, 84), (400, 72)], (92, 72, 96), 104); sea(c, 101, [(150, 112, 116), (92, 84, 108), (52, 60, 92), (30, 38, 70)], (238, 180, 130), 5, (92, (255, 212, 140)))
    b = sprite('kaman-class', -120, 6, 74, tint=(150, 130, 144), k=1); y = 118 - b.height; glow(c, 340, y + 16, 40); smoke(c, 338, y + 18, 66, 9, 50, 40, SOOT, 8, 130); put(c, b, 302, y, 116); flames(c, 336, y + 20, 30, 24, 4); boom(c, 336, y + 16, 12, 5, 18)
    s = sprite('nanuchka-class', -56, 8, 232, tint=(222, 200, 200), k=1); y = 186 - s.height; put(c, s, 8, y, 182); wake(c, 4, 246, 164, (246, 214, 180), h=5, drop=16); smoke(c, 96, y + 56, 40, 12, 48, -46, [(166, 140, 136), (206, 176, 158), (238, 212, 184)], 5, 90); m = sprite('p-120', -58, 4, 48, rot=12, tint=(250, 226, 206), k=1); put(c, m, 176, y + 14); boom(c, 178, y + 42, 7, 3, 12); trail(c, [(180, y + 44), (120, y + 58)], (246, 220, 190), 1.6, 1.4)
    trail(c, [(212, y + 8), (262, 62), (322, 104)], (244, 206, 170), .8, 1.6); return c
def cover_ghazi():
    c = ramp(W, H, NSKY, 1.1); stars(c, 120, 58, 8); disc(c, 58, 24, 9, (232, 230, 210)); clouds(c, 30, 74, [(24, 34, 58), (42, 52, 78)], 5, .48, 6); d = ImageDraw.Draw(c); ridge(c, [(0, 80), (60, 74), (130, 78), (200, 70), (400, 80)], (18, 24, 40), 86); lights(c, 60, 260, 76, 83, 40, 5); wl = 92; sea(c, 82, NSEA[:2], (86, 104, 132), 3)
    split_sea(c, wl, [(34, 66, 92), (24, 52, 78), (16, 38, 62), (10, 26, 46), (6, 16, 32)], (36, 50, 76), (150, 172, 188), (74, 106, 128)); s = afloat(c, 'r-class-destroyer', 184, 206, wl, (170, 182, 204)); wake(c, 206, 398, wl - 1, (190, 204, 216), h=2); column(c, 178, wl, 13, 52, (206, 220, 228))
    t = sprite('tench-class', -58, 7, 214, tint=(146, 184, 206), k=1, rot=-9); put(c, t, 8, 112); boom(c, 188, 164, 17, 5, 26); [disc(c, 188 + a, 160 + b, q, (120, 160, 182)) for a, b, q in ((-24, -10, 3), (20, -14, 3), (-10, -28, 2), (10, -36, 3), (-2, -48, 2), (28, 6, 2), (-16, -20, 2))]
    [(d.rectangle((x - 3, y - 2, x + 3, y + 2), fill=(96, 110, 116)), [disc(c, x + a, y - 8 - b, 1, (120, 160, 182)) for a, b in ((0, 0), (2, 6), (-1, 12))]) for x, y in ((232, 128), (252, 146))]; return c
def cover_prairie():
    c = ramp(W, H, NSKY, 1.05); stars(c, 130, 86, 3); clouds(c, 44, 94, [(26, 36, 62), (46, 58, 84)], 6, .46, 7); sea(c, 100, NSEA, (90, 108, 138), 6, (308, (244, 160, 76)))
    b = sprite('kaman-class', -62, 7, 168, tint=(150, 158, 180), k=1, flip=True); y = 150 - b.height; glow(c, 306, y + 30, 70); smoke(c, 306, y + 30, 92, 12, 64, 40, NIGHT, 8, 170); put(c, b, 226, y, 146); flames(c, 304, y + 38, 50, 38, 4); boom(c, 300, y + 30, 18, 5, 26); wake(c, 224, 396, 142, (186, 200, 218), h=3)
    s = sprite('tico', -58, 7, 176, tint=(130, 142, 172), k=1); put(c, s, 4, 198 - s.height, 194); wake(c, 2, 184, 184, (180, 196, 216), h=4, drop=10); h = sprite('harpoon', -84, 2, 34, rot=-4, tint=(220, 226, 232), k=1); put(c, h, 206, 116); trail(c, [(126, 88), (170, 112), (205, 118)], (206, 204, 206), .9, 1.8)
    fly(c, 'a-6e', 12, 14, 148, rot=4, tint=(150, 162, 190)); fly(c, 'a-6e', 168, 10, 58, rot=4, tint=(116, 128, 156)); return c
def cover_cenepa():
    c = ramp(W, H, [(76, 128, 166), (128, 168, 186), (186, 204, 196), (224, 218, 186)], .9); clouds(c, 20, 96, [(186, 204, 204), (222, 226, 214), (244, 240, 224)], 13, .56, 5); r = random.Random(4); d = ImageDraw.Draw(c)
    for y0, a, col, hi in ((118, 26, (104, 142, 134), (120, 156, 142)), (142, 24, (72, 114, 88), (92, 134, 98)), (170, 20, (44, 84, 56), (64, 106, 66))):
        P = [(x, y0 - a * (.5 + .5 * math.sin(x * .021 + y0) + .3 * math.sin(x * .053 + y0 * 2)) * .8) for x in range(0, W + 8, 8)]; ridge(c, P, col, H); [disc(c, x + r.randrange(8), y + 3 + r.randrange(16), r.randrange(2, 5), hi) for x, y in P for _ in range(3)]
    s = sprite('_su-22', -118, 14, 142, tint=(226, 226, 212), k=1, rot=-8); smoke(c, 316, 86, 56, 9, 40, -60, SOOT, 8, 100); put(c, s, 252, 62); boom(c, 268, 102, 13, 5, 20); d.ellipse((370, 38, 386, 48), fill=(238, 238, 230)); d.line((371, 45, 378, 58), (120, 120, 116)); d.line((385, 45, 379, 58), (120, 120, 116)); d.rectangle((377, 58, 380, 62), fill=(54, 58, 50))
    trail(c, [(172, 88), (206, 98), (238, 102), (260, 103)], (246, 246, 238), .9, 2.4); fly(c, 'mirage-f1', 6, 34, 172, rot=4); fly(c, 'mirage-f1', 120, 8, 62, rot=4, tint=(208, 218, 222)); return c
def cover_su24():
    c = ramp(W, H, [(70, 116, 164), (122, 158, 190), (178, 196, 208), (222, 220, 210)], .9); clouds(c, 10, 70, [(170, 190, 204), (212, 220, 222)], 9, .46, 7); d = ImageDraw.Draw(c); r = random.Random(6)
    for y0, k, col, sn in ((104, 30, (118, 136, 154), (232, 236, 238)), (140, 34, (92, 106, 104), (214, 218, 214)), (176, 22, (72, 84, 66), None)):
        P = [(-10, y0)] + [(x, y0 - k * (.3 + .9 * r.random()) * (1 if i % 2 else .35)) for i, x in enumerate(range(16, W, 26))] + [(W + 10, y0 - 6)]; d.polygon([*P, (W + 10, H), (-10, H)], fill=col); sn and [d.polygon([(x, y), (x - 9, y + 9), (x - 3, y + 8), (x + 2, y + 12), (x + 9, y + 8)], fill=sn) for i, (x, y) in enumerate(P[1:-1]) if i % 2]
    [(disc(c, x, y, 3, (52, 74, 48)), disc(c, x, y - 3, 2, (66, 92, 58))) for x, y in ((r.randrange(W), r.randrange(172, 200)) for _ in range(110))]
    s = sprite('su-24', -120, 12, 188, tint=(240, 240, 234), k=1, rot=-14); smoke(c, 236, 74, 60, 14, 60, -120, SOOT, 8, 190); put(c, s, 204, 42); boom(c, 236, 84, 18, 5, 26); fly(c, 'f-16c', 8, 14, 110, rot=2); trail(c, [(112, 58), (160, 66), (206, 78)], (244, 246, 242), .8, 2)
    for x, y in ((352, 30), (318, 18)): d.pieslice((x - 9, y - 8, x + 9, y + 10), 180, 360, fill=(240, 238, 226)); [d.line((x + a, y + 1, x, y + 13), (120, 122, 118)) for a in (-8, 0, 8)]; d.rectangle((x - 1, y + 13, x + 1, y + 17), fill=(54, 58, 50))
    return c
def cover_h3():
    c = ramp(W, H, [(84, 126, 160), (146, 170, 178), (206, 196, 160), (236, 206, 150)], .95); clouds(c, 30, 84, [(214, 198, 160), (238, 216, 168)], 4, .44, 8); ground(c, 104, [(204, 172, 118), (186, 150, 98), (162, 126, 80), (134, 102, 66)], 5, 300, (226, 194, 138), (150, 116, 74))
    s = sprite('_airbase', -58, 13, 216, tint=(250, 232, 200), k=1); y = 152 - s.height; put(c, s, 182, y); [(smoke(c, x, yy, h, 9, 44, 34, SOOT, k, 110), flames(c, x, yy + 4, 26, 24, k), boom(c, x, yy, q, k, 20)) for x, yy, h, q, k in ((232, y + 46, 70, 15, 4), (304, y + 44, 84, 18, 6), (362, y + 72, 46, 11, 9))]
    p = sprite('f-4c', -54, 12, 196, tint=(250, 236, 206), k=1, rot=-3); q = Image.new('RGBA', (W, H)); ImageDraw.Draw(q).ellipse((40, 184, 190, 194), fill=(90, 68, 46, 120)); c.alpha_composite(q); put(c, p, 6, 98); smoke(c, 30, 192, 20, 12, 40, -30, [(196, 166, 116), (218, 188, 136)], 5, 50)
    fly(c, 'f-4c', 96, 48, 78, az=-58, el=8, rot=-2, tint=(232, 222, 200)); fly(c, 'f-4c', 24, 34, 46, az=-60, el=6, rot=-2, tint=(214, 210, 200)); fly(c, 'f-14', 164, 8, 58, tint=(214, 216, 212)); return c
def cover_blackbuck():
    c = ramp(W, H, [(12, 16, 34), (24, 30, 56), (48, 52, 80), (92, 82, 98)], 1.05); stars(c, 160, 100, 5); clouds(c, 34, 96, [(32, 40, 66), (58, 62, 88)], 7, .5, 7); ridge(c, [(0, 122), (60, 112), (130, 118), (200, 106), (270, 116), (340, 108), (400, 118)], (26, 30, 44), 130); sea(c, 124, [(34, 44, 68), (24, 34, 56)], (76, 90, 118), 4)
    s = sprite('_runway', -52, 20, 262, tint=(158, 160, 172), k=1); y = 204 - s.height; put(c, s, 140, y); [(glow(c, a, b, 26), smoke(c, a, b, 26, 6, 24, 14, NIGHT, k, 40), boom(c, a, b, q, k, 18)) for a, b, q, k in ((206, y + 46, 9, 3), (238, y + 56, 11, 4), (272, y + 66, 14, 5), (308, y + 76, 16, 6))]
    v = sprite('vulcan', -50, -24, 224, tint=(255, 255, 255), k=1, rot=3); put(c, v, 6, 4); [put(c, sprite('_bomb', -70, -8, 12, rot=-46, tint=(236, 240, 246), k=1), x, yy) for x, yy in ((130, 88), (150, 106), (171, 123), (192, 138))]
    fly(c, 'victor', 296, 18, 84, rot=2, tint=(130, 138, 160)); [tracers(c, 352, y + 40, x, yy, 7, (255, 200, 110)) for x, yy in ((286, 60), (262, 40), (310, 44))]; return c
def cover_silkworm():
    c = ramp(W, H, [(44, 52, 84), (100, 88, 108), (172, 124, 112), (226, 176, 130)], .95); clouds(c, 14, 86, [(96, 84, 100), (150, 114, 112), (204, 152, 122)], 10, .54, 6); ridge(c, [(0, 97), (80, 94), (180, 96), (400, 93)], (96, 82, 90), 101); [(flames(c, x, 97, 5, 8, x), smoke(c, x, 92, 40, 4, 30, 34, SOOT, x, 40)) for x in (30, 74, 118)]; sea(c, 100, [(150, 122, 116), (98, 96, 108), (60, 72, 94), (36, 48, 74)], (232, 184, 142), 4)
    g = sprite('type42', -64, 6, 96, tint=(170, 160, 168), k=1); put(c, g, 4, 122 - g.height, 119); trail(c, [(56, 96), (88, 52), (168, 30), (246, 36)], (240, 224, 204), .8, 2)
    s = sprite('iowa-class', -58, 7, 300, tint=(226, 214, 210), k=1); y = 194 - s.height; put(c, s, 96, y, 189); wake(c, 90, 400, 168, (244, 220, 196), h=5, drop=19); [(boom(c, x, yy, q, k, 18), smoke(c, x + 4, yy, 30, 8, 30, 36, [(150, 120, 110), (196, 158, 136), (232, 200, 166)], k, 40)) for x, yy, q, k in ((344, y + 66, 13, 3), (358, y + 72, 10, 4))]
    m = sprite('hy-2', -100, 0, 44, flip=True, tint=(230, 214, 206), k=1); put(c, m, 268, 28); boom(c, 268, 38, 14, 5, 22); trail(c, [(398, 32), (350, 34), (312, 38)], (206, 180, 170), .9, 1.6); fly(c, 'rq-2', 196, 62, 40, az=-50, el=-14, rot=3, tint=(196, 186, 190)); return c
def cover_shayrat():
    c = ramp(W, H, NSKY, 1.1); stars(c, 150, 92, 9); clouds(c, 44, 92, [(24, 34, 58), (42, 54, 78)], 4, .46, 7); sea(c, 100, NSEA, (88, 106, 136), 5, (118, (252, 206, 130)))
    s = sprite('burke', -56, 8, 262, tint=(140, 152, 180), k=1); y = 190 - s.height; glow(c, 176, y + 24, 78, (255, 214, 140)); smoke(c, 176, y + 56, 86, 16, 60, -34, [(150, 128, 112), (200, 176, 148), (240, 220, 188)], 5, 150); put(c, s, 2, y, 186); wake(c, 0, 268, 168, (190, 206, 222), h=5, drop=15); boom(c, 176, y + 52, 13, 4, 20); flames(c, 176, y + 50, 12, 46, 3); t = sprite('tomahawk', -60, 0, 48, rot=72, tint=(236, 230, 214), k=1); put(c, t, 164, max(2, y - 46))
    for pts, x, yy, w in (([(178, 30), (220, 18), (276, 24)], 276, 18, 30), ([(200, 60), (246, 44), (300, 48)], 300, 42, 34)): trail(c, pts, (232, 214, 184), .8, 1.6); m = sprite('tomahawk', -84, 4, w, rot=-4, tint=(196, 200, 206), k=1); put(c, m, x, yy)
    h = sprite('_hangar', -56, 13, 128, tint=(156, 146, 140), k=1); ground(c.crop((0, 0, W, H)), 100, NSEA); d = ImageDraw.Draw(c); d.polygon([(262, 200), (286, 148), (330, 128), (400, 122), (400, 200)], fill=(48, 44, 46)); y = 190 - h.height; put(c, h, 270, y); glow(c, 324, y + 26, 52); smoke(c, 330, y + 24, 78, 12, 54, 30, NIGHT, 7, 140); flames(c, 326, y + 34, 44, 34, 5); boom(c, 320, y + 26, 17, 5, 24); return c
def cover_rq4():
    c = ramp(W, H, [(10, 18, 44), (22, 40, 80), (52, 76, 118), (128, 116, 130), (220, 158, 120)], .95); stars(c, 130, 90, 4); sea(c, 152, [(110, 104, 122), (66, 74, 104), (38, 50, 82)], (222, 170, 134), 4); d = ImageDraw.Draw(c); d.polygon([(214, 152), (250, 146), (300, 148), (350, 142), (400, 146), (400, 158), (240, 156)], fill=(70, 62, 80)); lights(c, 262, 398, 148, 155, 46, 6)
    trail(c, [(330, 148), (318, 118), (284, 88), (238, 74)], (246, 226, 206), 1, 3); s = sprite('rq-4', -42, -22, 296, tint=(214, 214, 222), k=1, rot=2); smoke(c, 196, 92, 54, 10, 44, -70, NIGHT, 7, 110); put(c, s, 20, 26); boom(c, 222, 76, 19, 5, 28); m = sprite('sm1', -96, 0, 24, rot=150, tint=(240, 232, 220), k=1); put(c, m, 236, 70)
    k = sprite('third-khordad', -128, 10, 82, tint=(150, 134, 132), k=1); put(c, k, 312, 192 - k.height + 6); d.line((300, 196, 400, 196), (58, 48, 58)); return c
def cover_springhigh():
    c = ramp(W, H, HAZE, .95); clouds(c, 6, 76, [(170, 190, 192), (212, 216, 202), (234, 228, 202)], 3, .56, 6); ridge(c, [(0, 100), (44, 74), (92, 92), (146, 62), (206, 88), (264, 58), (330, 84), (400, 66)], (110, 138, 134), 112); ridge(c, [(0, 108), (70, 92), (150, 104), (240, 90), (330, 102), (400, 92)], (78, 112, 88), 118); ground(c, 112, [(116, 146, 92), (96, 128, 76), (74, 106, 62), (56, 86, 52)], 6, 220, (150, 172, 112), (62, 92, 54)); d = ImageDraw.Draw(c)
    [d.polygon([(x, y), (x + w, y - 2), (x + w + 8, y + h), (x - 8, y + h + 1)], fill=(150, 176, 176), outline=(84, 112, 62)) for x, y, w, h in ((214, 128, 46, 6), (270, 126, 52, 7), (240, 140, 64, 9), (320, 138, 60, 9))]; g = sprite('_samsite', -44, 12, 92, tint=(226, 230, 206), k=1); put(c, g, 306, 146 - g.height)
    [(boom(c, x, y, q, x, 12), smoke(c, x, y, 16, 5, 14, 6, SOOT, x, 16)) for x, y, q in ((256, 40, 5), (292, 64, 6), (318, 30, 4), (228, 78, 5))]; s = sprite('s-60', -130, 12, 104, tint=(232, 232, 210), k=1); put(c, s, 286, 200 - s.height); boom(c, 292, 200 - s.height + 6, 6, 3, 12); tracers(c, 288, 200 - s.height, 190, 74, 7)
    p = sprite('f-105', -52, 8, 208, tint=(246, 244, 226), k=1, rot=-2); smoke(c, 34, 118, 40, 10, 44, -40, SOOT, 6, 70); put(c, p, 14, 62); boom(c, 44, 112, 11, 5, 18); fly(c, 'f-105', 130, 28, 78, az=-56, el=6, rot=-2, tint=(224, 228, 214)); fly(c, 'f-105', 60, 14, 48, az=-58, el=4, rot=-2, tint=(206, 214, 208)); return c
def cover_longewala():
    c = ramp(W, H, [(74, 118, 158), (146, 160, 164), (222, 188, 140), (246, 208, 144)], .95); disc(c, 330, 88, 15, (255, 240, 190)); clouds(c, 36, 84, [(224, 186, 136), (246, 214, 158)], 5, .42, 8); r = random.Random(3); ground(c, 100, [(222, 184, 122), (206, 164, 102), (182, 140, 84), (152, 112, 66)], 4, 260, (240, 206, 146), (170, 128, 76)); d = ImageDraw.Draw(c); [d.polygon([(a, y), (a + w * .4, y - h), (a + w, y)], fill=col) for a, y, w, h, col in ((-30, 118, 190, 16, (212, 170, 108)), (150, 112, 170, 12, (216, 176, 114)), (260, 122, 200, 16, (204, 160, 98)))]
    for x, w, y, q in ((300, 74, 138, 1), (236, 50, 120, 2), (354, 44, 118, 3)): t = sprite('type-59', -116, 9, w, flip=True, tint=(236, 212, 172), k=1); smoke(c, x + w * .5, y - t.height * .5, 50 + q * 5, 8, 36, 24, SOOT, q + 3, 80) if q != 3 else None; put(c, t, x, y - t.height); flames(c, x + w * .5, y - t.height * .4, w * .5, w * .4, q) if q != 3 else None
    j = sprite('_m40-crew', -50, 12, 118, tint=(250, 232, 196), k=1); put(c, j, 8, 198 - j.height); d.polygon([(0, 200), (0, 188), (30, 182), (86, 186), (140, 192), (160, 200)], fill=(176, 134, 80)); boom(c, 126, 200 - j.height + 22, 7, 3, 12); trail(c, [(130, 200 - j.height + 20), (306, 126)], (250, 240, 214), .5, .8)
    fly(c, 'hunter', 40, 10, 172, az=-54, el=-14, rot=-14); fly(c, 'hunter', 218, 6, 62, rot=-8, tint=(214, 214, 206)); tracers(c, 204, 82, 288, 112, 6); return c
def cover_lomba():
    c = ramp(W, H, [(86, 134, 170), (142, 174, 184), (200, 206, 184), (232, 214, 168)], .95); clouds(c, 10, 70, [(176, 196, 196), (216, 218, 200)], 11, .5, 6); r = random.Random(8); d = ImageDraw.Draw(c)
    for x in range(-6, W, 7): h = r.randrange(6, 20); d.ellipse((x, 100 - h, x + r.randrange(10, 22), 104), fill=r.choice([(104, 122, 82), (88, 108, 72), (120, 134, 90)]))
    ground(c, 100, [(188, 166, 110), (168, 146, 92), (146, 122, 76), (118, 96, 60)], 6, 320, (212, 192, 130), (120, 104, 62)); [(d.line((x, y, x, y - h), (86, 66, 46)), [disc(c, x + a * h // 3, y - h + abs(a), h // 4, q) for a, q in ((-1, (82, 104, 62)), (1, (74, 96, 58)), (0, (98, 120, 72)))]) for x, y, h in ((214, 112, 22), (396, 118, 30), (166, 108, 18))]
    for x, w, y, q in ((290, 96, 146, 1), (226, 54, 122, 2)): t = sprite('t-55', -58, 9, w, flip=True, tint=(226, 222, 190), k=1); smoke(c, x + w * .5, y - t.height * .5, 80 - q * 10, 10, 48, 36, SOOT, q + 4, 130); put(c, t, x, y - t.height); flames(c, x + w * .5, y - t.height * .4, w * .5, w * .42, q + 2); boom(c, x + w * .4, y - t.height * .5, w * .13, q + 2, 18)
    s = sprite('ratel', -56, 9, 62, tint=(232, 224, 200), k=1); put(c, s, 4, 112 - s.height); s = sprite('ratel', -50, 10, 192, tint=(250, 240, 214), k=1); y = 198 - s.height; put(c, s, 8, y); boom(c, 198, y + 42, 7, 3, 12); tracers(c, 202, y + 42, 300, 124, 5); [d.line((x, 199, x + r.randrange(-3, 4), 199 - r.randrange(4, 14)), r.choice([(206, 188, 122), (150, 138, 84)])) for x in range(0, W, 2)]; return c
def cover_yeonpyeong10():
    c = ramp(W, H, [(110, 138, 158), (152, 172, 178), (194, 196, 184), (222, 210, 184)], .9); clouds(c, 6, 82, [(150, 168, 176), (192, 198, 190), (220, 214, 196)], 6, .56, 6); sea(c, 96, [(126, 148, 150), (90, 120, 130), (62, 96, 112)], (204, 214, 206), 5); d = ImageDraw.Draw(c); d.polygon([(290, 97), (330, 90), (400, 86), (400, 98)], fill=(136, 148, 150)); d.polygon([(0, 200), (0, 112), (60, 92), (120, 86), (190, 96), (246, 112), (300, 130), (400, 144), (400, 200)], fill=(98, 108, 78)); r = random.Random(5); [disc(c, x, 100 + abs(x - 110) // 6 + r.randrange(4, 22), r.randrange(2, 5), r.choice([(74, 90, 60), (112, 118, 80), (138, 116, 74)])) for x in range(0, 270, 3)]
    v = sprite('_village', -56, 14, 170, tint=(244, 236, 220), k=1); y = 156 - v.height; put(c, v, 22, y); [(smoke(c, x, yy, h, 12, 64, 50, SOOT, k, 170), flames(c, x, yy + 6, 34, 28, k), boom(c, x, yy, 11, k, 18)) for x, yy, h, k in ((74, y + 30, 90, 4), (134, y + 34, 84, 7))]; [trail(c, [(398, 8 + k), (300, 30 + k), (220 - k, 74 + k)], (226, 218, 204), .5, 1.2, k + 2) for k in (0, 12, 26)]
    s = sprite('k9', -50, 11, 212, tint=(246, 244, 228), k=1); y = 199 - s.height; smoke(c, 392, y + 8, 30, 10, 40, 16, [(170, 150, 128), (206, 188, 160), (238, 224, 196)], 5, 60); put(c, s, 178, y); boom(c, 386, y + 14, 12, 3, 20); smoke(c, 200, 192, 22, 14, 40, -30, [(140, 126, 98), (170, 154, 122)], 6, 50); return c
def cover_amami():
    c = ramp(W, H, NSKY, 1.1); stars(c, 60, 50, 6); clouds(c, 16, 92, [(22, 32, 54), (38, 48, 72), (54, 62, 86)], 8, .58, 6); sea(c, 98, NSEA, (92, 110, 140), 6, (270, (246, 180, 90)))
    m = sprite('mihashi-class', -118, 7, 84, tint=(170, 180, 200), k=1); put(c, m, 312, 118 - m.height, 115); wake(c, 308, 398, 112, (190, 204, 220), h=2); beam(c, [(352, 96), (262, 108), (282, 140)], 60)
    a = sprite('amami-class', -58, 8, 214, tint=(180, 190, 208), k=1); y = 172 - a.height; beam(c, [(136, y + 34), (232, 116), (268, 160)], 66); put(c, a, -14, y, 168); wake(c, 0, 206, 152, (196, 210, 224), h=5, drop=14); [boom(c, x, yy, 3, x, 6) for x, yy in ((116, y + 40), (128, y + 46), (108, y + 50))]
    s = sprite('nk-spy-ship', -58, 9, 196, tint=(170, 178, 192), k=1, flip=True); y = 194 - s.height; glow(c, 246, y + 40, 54); smoke(c, 262, y + 44, 54, 9, 44, 40, NIGHT, 7, 90); put(c, s, 198, y, 190); flames(c, 256, y + 50, 32, 26, 4); wake(c, 194, 398, 182, (190, 204, 220), h=5, drop=-6); [tracers(c, x, yy, 128 + k * 6, 172 - a.height + 44, 7, (255, 226, 130)) for k, (x, yy) in enumerate(((318, y + 34), (300, y + 40), (334, y + 30)))]; boom(c, 318, y + 34, 5, 3, 9)
    return c
COVERS = {'maddox-1964': cover_maddox, 'pueblo-1968': cover_pueblo, 'liberty-1967': cover_liberty, 'chongwu-1965': cover_chongwu, 'dong-hoi-1972': cover_donghoi, 'abkhazia-2008': cover_abkhazia, 'ghazi-1971': cover_ghazi, 'prairie-fire-1986': cover_prairie, 'cenepa-1995': cover_cenepa, 'su24-2015': cover_su24, 'h3-1981': cover_h3, 'black-buck-1982': cover_blackbuck, 'silkworm-1991': cover_silkworm, 'shayrat-2017': cover_shayrat, 'rq4-2019': cover_rq4, 'spring-high-1965': cover_springhigh, 'longewala-1971': cover_longewala, 'lomba-1987': cover_lomba, 'yeonpyeong-2010': cover_yeonpyeong10, 'amami-2001': cover_amami, 'san-luis-1982': cover_sanluis, 'morvarid-1980': cover_morvarid, 'el-dorado-canyon-1986': cover_canyon, 'swift-retort-2019': cover_swift, 'midnight-hammer-2025': cover_midnight, 'kyiv-kinzhal-2023': cover_kyiv, 'sevastopol-2023': cover_sevastopol, 'lang-vei-1968': cover_langvei, 'khasham-2018': cover_khasham, 'jan13-1967': cover_jan13, 'paracel-1974': cover_paracel, 'yeonpyeong-2002': cover_yeonpyeong, 'rimon20-1970': cover_rimon, 'india-pakistan-2025': cover_indopak, 'carney-2023': cover_carney, 'iran-israel-2024': cover_iran24, 'b59-1962': cover_b59, 'dena-2026': cover_dena, 'hanit-2006': cover_hanit, 'bekaa-1982': cover_bekaa, 'u2-1960': cover_u2, 'al-asad-2020': cover_asad, 'khafji-1991': cover_khafji, 'spiderweb-2025': cover_spider, 'santa-fe-1982': cover_santafe, 'ivanovets-2024': cover_ivanovets, 'moskva-2022': cover_moskva, 'dhahran-1991': cover_dhahran, 'abqaiq-2019': cover_abqaiq, 'cheonan-2010': cover_cheonan, 'debecka-2003': cover_debecka, 'valley-of-tears-1973': cover_valley, 'glamorgan-1982': cover_glamorgan, 'stark-1987': cover_stark, 'eilat-1967': cover_eilat, 'karachi-1971': cover_karachi, 'khukri-1971': cover_khukri, 'coventry-1982': cover_coventry, 'wenzhou-1958': cover_wenzhou, 'dongshan-1965': cover_dongshan, 'bolo-1967': cover_bolo, 'f117-1999': cover_f117, 'gulf-of-sidra-1981': cover_sidra, 'sheffield-1982': cover_sheffield, 'belgrano-1982': cover_belgrano, 'latakia-1973': cover_latakia, 'opera-1981': cover_opera, 'praying-mantis-1988': cover_mantis, '73-easting-1991': cover_easting}

# ---------- hit close-ups ----------
HITS = {'abkhazia-2008': ('kaman-class', 196, 27, 0), 'amami-2001': ('nk-spy-ship', 196, 27, 0), 'black-buck-1982': ('_runway', 218, 16, 0), 'cenepa-1995': ('_su-22', 150, 54, 0), 'chongwu-1965': ('admirable-class', 200, 25, 0), 'dong-hoi-1972': ('gearing-class', 212, 19, 0), 'ghazi-1971': ('tench-class', 214, 18, 0), 'h3-1981': ('_airbase', 224, 13, 0), 'liberty-1967': ('liberty', 210, 20, 0), 'lomba-1987': ('t-55', 170, 40, 1), 'longewala-1971': ('type-59', 170, 40, 1), 'maddox-1964': ('p-4-class', 176, 37, 0), 'prairie-fire-1986': ('kaman-class', 196, 27, 1), 'pueblo-1968': ('pueblo', 200, 25, 0), 'rq4-2019': ('rq-4', 236, 7, 0), 'shayrat-2017': ('_hangar', 214, 18, 0), 'silkworm-1991': ('hy-2', 170, 40, 0), 'spring-high-1965': ('f-105', 160, 46, 0), 'su24-2015': ('su-24', 126, 62, 0), 'yeonpyeong-2010': ('k9', 180, 34, 0), 'san-luis-1982': ('_type21-decoy', 150, 82, 0), 'morvarid-1980': ('kaman-class', 196, 27, 0), 'el-dorado-canyon-1986': ('_barracks', 196, 27, 1), 'swift-retort-2019': ('mig-21', 150, 52, 0), 'midnight-hammer-2025': ('_fordow', 188, 31, 0), 'kyiv-kinzhal-2023': ('kinzhal', 170, 40, 0), 'sevastopol-2023': ('_dock-kilo', 222, 14, 0), 'lang-vei-1968': ('pt-76', 172, 40, 0), 'khasham-2018': ('t-72', 176, 34, 1), 'jan13-1967': ('mig-19', 136, 56, 0), 'paracel-1974': ('admirable-class', 200, 25, 0), 'yeonpyeong-2002': ('chamsuri-class', 190, 30, 0), 'rimon20-1970': ('mirage-iii', 165, 34, 0), 'india-pakistan-2025': ('rafale', 170, 40, 0), 'carney-2023': ('_bulker', 214, 18, 0), 'iran-israel-2024': ('_airbase', 224, 13, 0), 'b59-1962': ('foxtrot-class', 206, 22, 1), 'dena-2026': ('moudge-class', 212, 19, 0), 'hanit-2006': ('saar5-class', 214, 18, 1), 'bekaa-1982': ('2k12-kub', 150, 50, 0), 'u2-1960': ('u-2', 145, 52, 0), 'al-asad-2020': ('_hangar', 214, 18, 0), 'khafji-1991': ('ac-130', 150, 50, 0), 'spiderweb-2025': ('tu-95', 196, 27, 0), 'santa-fe-1982': ('balao-class', 214, 18, 1), 'ivanovets-2024': ('tarantul-class', 200, 25, 1), 'moskva-2022': ('slava-class', 218, 16, 1), 'dhahran-1991': ('_barracks', 190, 30, 0), 'abqaiq-2019': ('_oilfarm', 214, 18, 0), 'cheonan-2010': ('pohang-class', 206, 22, 1), 'debecka-2003': ('t-55', 170, 40, 0), 'valley-of-tears-1973': ('t-62', 170, 40, 1), 'gulf-of-sidra-1981': ('_su-22', 150, 54, 0), 'sheffield-1982': ('type42', 215, 23, 0), 'belgrano-1982': ('ara-general-belgrano', 218, 16, 1), 'latakia-1973': ('komar-class', 178, 36, 0), 'praying-mantis-1988': ('alvand-class', 212, 20, 0), 'opera-1981': ('_reactor', 172, 39, 0), '73-easting-1991': ('t-72', 176, 34, 0), 'glamorgan-1982': ('hms-glamorgan', 216, 16, 1), 'stark-1987': ('perry', 214, 18, 1), 'eilat-1967': ('ins-eilat', 210, 20, 0), 'karachi-1971': ('pns-khaibar', 210, 20, 0), 'khukri-1971': ('blackwood-class', 206, 22, 0), 'coventry-1982': ('type42', 215, 23, 1), 'wenzhou-1958': ('mig-17', 126, 62, 0), 'dongshan-1965': ('auk-class', 200, 24, 1), 'bolo-1967': ('mig-21', 150, 52, 0), 'f117-1999': ('f-117', 164, 46, 0)}
STANDS = {'_runway', '_dock-kilo', '_fordow', '_airbase', '_reactor', '_oilfarm', '_barracks', '_hangar'}  # buildings, seen a little from above
TOPDOWN = {'f-105', 'su-24', 'hy-2', 'mig-19', 'kinzhal', '_su-22', 'mig-17', 'mig-21', 'f-117'}  # aircraft hits are drawn from above
TILTED = {'rq-4', 'mirage-iii', 'rafale', 'u-2', 'ac-130', 'tu-95'}  # long-winged aircraft, seen from above at an angle
def hit(name):
    """Side view placed on the close-up grid. Prints where the marks end up, in page coordinates, to position labels."""
    import kit
    model, w, x0, mirror = HITS[name]; im, mk = render(model, -90, 89.9 if model in TOPDOWN else 30 if model in TILTED else 6 if model in STANDS else 0, full=True); a, b = mk['stern'][0], mk['bow'][0]; k = w / ((b[0] - a[0]) * im.width); s = kit.pixel(im, round(im.width * k), colours=40); q = (s.width - 2) / im.width; X = x0 - a[0] * im.width * q - 1; Y = (62 if model in TOPDOWN else 68 if model in TILTED else (84 if model in STANDS or model.startswith(('t-', 'pt-')) or model in ('2k12-kub', 'type-59', 'k9') else 82)) - a[1] * im.height * q - 1; c = Image.new('RGBA', (250, 130)); put(c, s, round(X), round(Y))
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
