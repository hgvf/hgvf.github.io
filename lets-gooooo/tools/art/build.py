"""Render models to pixel art.
  python build.py [--only id,id] [--what hero,side,views,plat,glb] [--samples 16] [--part 1/4]
Needs Python 3.13 with `pip install bpy==5.3.1 pillow numpy`. Files go straight into ../../art/."""
import argparse, glob, json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from PIL import Image, ImageDraw
from land_air import MODELS
for m in ('ships', 'gear'):
    try: MODELS.update(__import__(m).MODELS)
    except ModuleNotFoundError: pass
ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'art')
A = argparse.ArgumentParser(); A.add_argument('--only'); A.add_argument('--what', default='hero,side,views,plat,glb'); A.add_argument('--samples', type=int, default=16); A.add_argument('--part', default='1/1'); A.add_argument('--out', default=ART); A.add_argument('--raw', help='keep the full-size renders here'); a = A.parse_args()
kit.THREADS = 1 if a.part != '1/1' else 0; what = a.what.split(','); i, n = map(int, a.part.split('/')); names = (a.only.split(",") if a.only else sorted(MODELS))[i - 1::n]; tmp = tempfile.mkdtemp()
def platform(im, a, b, top, air):
    """Unit-card picture on a 200-pixel-wide grid: hull from x=10 to 192, waterline at y=50 (or centred)."""
    H, gh = (65, 32.5) if top else (56, 33 if air else 50); L = (b[0] - a[0]) * im.width; k = 182 / L; up = a[1] * im.height * k; dn = (1 - a[1]) * im.height * k; W = im.width * k
    k *= min(1, (gh - 1) / up, (H - 1 - gh) / dn if top or air else 1, 196 / W); s = kit.pixel(im, max(8, round(im.width * k))); q = (s.width - 2) / im.width; out = Image.new('RGBA', (200, H)); x = 101 - (a[0] + b[0]) / 2 * im.width * q - 1; x = round(min(max(x, 1), 199 - s.width)) if s.width < 198 else 1; y = round(gh - a[1] * im.height * q) - 1
    out.alpha_composite(s.crop((max(0, -x), max(0, -y), s.width, s.height)), (max(0, x), max(0, y))); return out
def waves(im, y=50):
    d = ImageDraw.Draw(im)
    for x in range(im.width):
        c = (x * 7 // 3) % 16; d.line((x, y + (c < 5), x, y + 3), (92, 132, 152)); (c < 5) and d.point((x, y + 1), (214, 230, 232)); (x * 5 // 4) % 11 < 4 and d.point((x, y + 3), (70, 106, 128))
    im.paste((0, 0, 0, 0), (0, y + 4, im.width, im.height)); return im
VIEWS = {'side': (-90, 0), 'front': (0, 0), 'rear': (180, 0), 'top': (-90, 90), 'bottom': (-90, -90)}
UNDER = {'tomahawk', 'moskit', 'hf3', 'harpoon', 'nsm'}  # missiles whose underside differs from the side view
def views(m):
    """Side, nose, tail, top and (where there is something to see) underside, written to views/<id>-<view>.png. Ships are drawn with the whole hull."""
    import ships
    name = m['ids'][0]; kind = m['fn'].__module__; ships.FULL = kind == 'ships'; kit.start(m['size']); m['fn'](); kind == 'ships' and m['size'] and name not in SUBS and ships.underside(name, m['size']); kit.realise(); ships.FULL = False
    for v, (az, el) in VIEWS.items():
        if v == 'bottom' and not (kind == 'ships' or m['side'] == 'top' or name in UNDER or name in ROTOR): continue
        im, pr = kit.shoot(az, el, samples=a.samples, path=f'{tmp}/v.png', sunaz=az - 25); im = kit.pixel(im, im.width // 5); im = doors(im, pr, DOORS[name]) if v == 'bottom' and name in DOORS else im
        for k in m['ids']: put(im, 'views', f'{k}-{v}', 4)
SUBS = {'churchill', 'soryu-class', 'hai-kun-class', 'type-212a'}
# Landing-gear doors drawn on the belly, in metres from the middle of the aircraft: nose (x0, x1, half width), main (x0, x1, y0, y1). Approximate.
DOORS = {'f-16c': ((1.2, 2.7, .28), (-1.7, .1, .2, .8)), 'f-15': ((3.0, 4.9, .3), (-2.9, -.9, .6, 1.4)), 'f-14': ((4.0, 6.1, .35), (-3.2, -.9, 1.2, 2.0)), 'f-ck-1': ((2.4, 3.9, .25), (-2.3, -.8, .55, 1.1)), 'a-6e': ((3.4, 5.0, .4), (-1.4, .4, .75, 1.4)), 'dagger': ((1.7, 3.4, .26), (-2.6, -1.0, .5, 1.3)), 'super-etendard': ((2.4, 4.0, .28), (-1.6, -.1, .4, 1.1)), 'sea-harrier': ((2.4, 3.9, .3), (-1.9, -.4, 0, .42)), 'kc-130h': ((9.4, 11.4, .6), (-3.2, 1.4, 1.5, 2.1)), 'sp-2h-neptune': ((6.4, 8.2, .5), (-2.6, .8, 3.3, 4.3)), 'learjet-35': ((3.9, 5.3, .25), (-1.0, .1, .35, 1.5))}
def doors(im, pr, d):
    im = im.copy(); (a, b, w), (e, f, g, h) = d; q = lambda x, y: (round(pr((x, y, 0))[0] * (im.width - 2) + .5), round(pr((x, y, 0))[1] * (im.height - 2) + .5)); px = im.load(); L = ImageDraw.Draw(M := Image.new('1', im.size))
    for x0, x1, y0, y1 in ((a, b, -w, 0), (a, b, 0, w), (e, f, g, h), (e, f, -h, -g)): (x, y), (u, v) = q(x0, y0), q(x1, y1); L.rectangle((min(x, u), min(y, v), max(x, u), max(y, v)), outline=1)
    for y in range(im.height):
        for x in range(im.width):
            if M.getpixel((x, y)) and px[x, y][3]: px[x, y] = (*(int(c * .62) for c in px[x, y][:3]), 255)
    return im
ROTOR = {'ah-64', 'ah-1w', 'uh-60m', 'mh60r', 'lynx'}
def put(im, sub, name, k): kit.save(im, f'{a.out}/{sub}/{name}.png', k)
for name in names:
    m = MODELS[name]
    if {'hero', 'side', 'plat'} & set(what):
        kit.start(m['size']); m['fn'](); kit.realise()
        if 'hero' in what:
            im, _ = kit.shoot(m['az'], m['el'], roll=m['roll'], samples=a.samples, path=f'{tmp}/a.png'); im = kit.pixel(im, im.width // 5)
            for k in m['ids']: k[0] == '_' or put(im, 'weapons', k, 6)  # a leading _ marks battle-only objects
        if {'side', 'plat'} & set(what):
            im, pr = kit.shoot(*((-90, 90) if m['side'] == 'top' else (-90, 0)), h=130, ss=8, samples=a.samples, path=f'{tmp}/b.png')
            for k in m['ids']: k[0] == '_' or 'side' not in what or put(kit.pixel(im, im.width // 8), 'shapes', k, 4)
            a0, b0 = pr((-m['size'] / 2, 0, 0)), pr((m['size'] / 2, 0, 0)); top = m['side'] == 'top'; p = platform(im, a0, b0, top, m['roll']) if m['plat'] and 'plat' in what else None
            for k in m['plat'] if p else (): put(waves(p) if hasattr(m['fn'], '__module__') and m['fn'].__module__ == 'ships' or k == 'platform' else p, 'platforms', k, 4)
            if a.raw:
                os.makedirs(a.raw, exist_ok=True); im.save(f'{a.raw}/{name}.png'); json.dump({k: [[round(float(c), 4) for c in pr(p)] for p in v] for k, v in kit.MARK.items()}, open(f'{a.raw}/{name}.json', 'w'))
    if 'views' in what and name[0] != '_': views(m)
    if 'glb' in what and m['plat']:
        kit.start(m['size'], .5); m['fn'](); kit.realise(plain=True); os.makedirs(f'{a.out}/models', exist_ok=True)
        for k in m['plat']: kit.glb(f'{a.out}/models/{k}.glb')
    print('ok', name, flush=True)
