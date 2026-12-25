"""Warships and submarines. Positions along the hull are fractions: 0 = stern, 1 = bow. Heights are metres above the waterline."""
from kit import *
from land_air import S2, tyre, bodyat, exocet_body
import gear as g
MODELS = {}
def model(ids, size, side='side', az=-50, el=17, roll=0, plat=None):
    def wrap(fn): MODELS[ids.split()[0]] = dict(fn=fn, ids=ids.split(), size=size, side=side, az=az, el=el, roll=roll, plat=(plat or '').split()); return fn
    return wrap
def lerp(tab, u):
    for (a, x), (b, y) in zip(tab, tab[1:]):
        if u <= b: return x + (y - x) * (u - a) / ((b - a) or 1)
    return tab[-1][1]

FULL = False  # True draws the whole underwater hull (hit close-ups, cutaway drawing)
class Ship:
    def __init__(s, L, B, sheer, m='navy', deck='deck', transom=.82, fine=.55, rake=.05, draft=None, keel=1.4, belt='boot', flare=.86):
        """sheer: [(u, deck height)...]; two close u values make a step. draft: draw the whole underwater hull this deep."""
        s.L, s.B, s.sheer, s.m, s.dk = L, B, sheer, m, deck; us = sorted({i / 40 for i in range(41)} | {u for u, _ in sheer}); rk = rake * L
        def half(u, w): t = max(0, (u - (fine if w else fine - .1)) / (1 - (fine if w else fine - .1))); return B / 2 * min(1, transom + (1 - transom) * min(1, u / .25)) * (1 - t ** (2.5 if w else 1.9)) * (1 if w else flare + (1 - flare) * .3)
        s.half = half; q = min(1, L / 110); draft = draft or (FULL and L * .042); X = lambda u: -L / 2 + L * u
        def ring(u, z, w): return [(X(u) - rk * (1 - w) * u ** 8, k * max(.05, half(u, w)), z) for k in S2]
        def strip(m, lo, hi):
            for k in (0, 1): R = [(ring(u, *lo(u))[k], ring(u, *hi(u))[k]) for u in us]; add(m, [p for q in R for p in q], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(R) - 1)])
            a, b = ring(0, *lo(0)), ring(0, *hi(0)); add(m, [a[0], a[1], b[1], b[0]], [(0, 1, 2, 3)])
        z = lambda u: lerp(sheer, u)
        strip(m, lambda u: (.7 * q, .25), lambda u: (z(u), 1)); strip(belt, lambda u: (-.6 * q, 0), lambda u: (.7 * q, .25))
        if draft:
            R = [[(X(u) - rk * u ** 8, k * half(u, 0) * a * min(1, .35 + u * 4), -draft * b * min(1, .3 + u * 3.2)) for k, a, b in ((-1, 1, .05), (-1, .93, .6), (-1, .5, .95), (1, .02, 1), (1, .5, .95), (1, .93, .6), (1, 1, .05))] for u in us]; add('red', [p for q in R for p in q], [(7 * i + j, 7 * i + j + 1, 7 * i + j + 8, 7 * i + j + 7) for i in range(len(R) - 1) for j in range(6)])
            P = [ring(u, -.05 * draft, 0) for u in us]; add('red', [p for q in P for p in q], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(P) - 1)]); add('red', R[0], [tuple(range(7))])
        else: strip('red', lambda u: (-keel, 0), lambda u: (-.6 * q, 0))
        R = [ring(u, z(u), 1) for u in us]; add(deck, [p for q in R for p in q], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(R) - 1)])
    def x(s, u): return (u - .5) * s.L
    def z(s, u): return lerp(s.sheer, u)
    def blk(s, u0, u1, w, h0, h1, m=None, f=0, b=0, i=0, y=0):
        """Deckhouse; w is a fraction of the beam, heights are above the deck at its middle."""
        d = min(s.z(u0), s.z(u1)); blk(s.x(u0), s.x(u1), w * s.B, d + h0 - .3, d + h1, m or s.m, f, b, i, y)
    def win(s, u, w, h, n=0, z=None):
        d = s.z(u) if z is None else z; box(s.x(u) + .1, 0, d + h, .35, w * s.B, max(1.0, MINR * 2.4), 'glass')
    def bridge(s, u0, u1, w, h0, h1, f=1.2, m=None, i=.6):
        """Bridge block with a window band on the front and sides."""
        s.blk(u0, u1, w, h0, h1, m, f=f, i=i); d = min(s.z(u0), s.z(u1)); t = max(1.0, MINR * 2.6); k = .78; z0 = d + h0 + (h1 - h0) * k - t / 2; ff, ii = f * (z0 - d - h0) / (h1 - h0), i * (z0 - d - h0) / (h1 - h0); x1 = s.x(u1) - ff + .15; x0 = x1 - min(5, s.x(u1) - s.x(u0)); wd = w * s.B - 2 * ii + .3; blk(x0, x1, wd, z0, z0 + t, 'glass', f=f * t / (h1 - h0), s=i * t / (h1 - h0))
    def put(s, fn, u, h=0, y=0, yaw=0, z=None, name=None, k=1):
        """Place a piece of equipment from gear.py on the ship."""
        with at(s.x(u), y, (s.z(u) if z is None else z) + h, yaw=yaw, s=k):
            if name: mark(name, 0, 0, 1)
            fn()
    def funnel(s, u0, u1, w, h0, h1, m=None, cap='black', b=1, f=-.6):
        d = s.z((u0 + u1) / 2); a, e = s.x(u0), s.x(u1); blk(a, e, w * s.B, d + h0 - .3, d + h1, m or s.m, f=f if f > 0 else 1.0, b=b * .6, s=.5); blk(a + .6 * b + .4, e - 1.3, w * s.B - 1.6, d + h1, d + h1 + 1.0, cap)
    def pole(s, u, h0, h1, r=.35, m='navyd', yards=(), y=0):
        d = s.z(u); cyl((s.x(u), y, d + h0), (s.x(u), y, d + h1), r, m, r * .6, n=8)
        for h, w in yards: cyl((s.x(u), y - w, d + h), (s.x(u), y + w, d + h), .15, m, n=6)
    def lat(s, u, h0, h1, w0, w1=.6, m='navyd', bays=4):
        d = s.z(u)
        with at(s.x(u), 0, d): lattice(h0, h1, w0, w1, m, bays, .16)
    def tower(s, u0, u1, w, h0, h1, f=1, b=1, i=1, m=None): s.blk(u0, u1, w, h0, h1, m, f=f, b=b, i=i)
    def flight(s, u0, u1, w=.8, h=.06):
        """Helicopter deck markings."""
        c = s.x((u0 + u1) / 2); z = s.z(u0) + h; r = min((s.x(u1) - s.x(u0)) * .38, s.B * .33); box(c, 0, z, s.x(u1) - s.x(u0), s.B * w, .06, 'flight'); n = 20
        for k in range(n):
            with at(c, 0, z + .08, yaw=k * 360 / n): box(r, 0, 0, max(.35, MINR * 1.5), r * .34, .06, 'white')
        box(c, 0, z + .08, r * 2.6, max(.3, MINR * 1.4), .06, 'white')
    def ports(s, u0, u1, h=-2.2, step=4.5):
        """A row of scuttles along both sides of the hull, h metres from the deck edge."""
        n = int((u1 - u0) * s.L / step); r = max(.3, MINR * 1.1)
        for i in range(n + 1):
            u = u0 + (u1 - u0) * i / n; z = s.z(u) + h; w = .25 + .75 * z / max(z, s.z(u)); y = s.half(u, 1) * w + s.half(u, 0) * (1 - w)
            for k in S2: box(s.x(u) - .05 * s.L * (1 - w) * u ** 8, k * y, z, r, .5, r, 'gun')
    def boats(s, u, h, y=.42, l=6, m='orange'):
        for k in S2:
            with at(s.x(u), k * y * s.B, s.z(u) + h): body([(-l / 2, .5, .4), (-l * .3, .95, .7), (l * .25, .95, .7), (l / 2, .1, .3)], m, 12)
    def vls(s, u0, u1, w, h=.5): s.blk(u0, u1, w, 0, h, 'navyd'); a, e = s.x(u0), s.x(u1); n = max(2, round((e - a) / 1.9)); q = max(2, round(w * s.B / 1.9)); [box(a + (i + .5) * (e - a) / n, (j + .5 - q / 2) * w * s.B / q, s.z(u0) + h + .05, (e - a) / n * .74, w * s.B / q * .74, .12, 'navy') for i in range(n) for j in range(q)]

# ---------- Aegis ships and modern frigates ----------
def tripod(s, u, h0, h1, back=7, m='navyd'):
    d = s.z(u); x = s.x(u); t = (x - back, 0, d + h1)
    for p in ((x, 2.4, d + h0), (x, -2.4, d + h0), (x - back * 1.15, 0, d + h0)): cyl(p, t, .4, m, n=8)
    cyl(t, (t[0] - .8, 0, d + h1 + 4), .25, m, n=8)
    for f, w in ((.55, 4.2), (.8, 5), (1.0, 3.2)): z = d + h0 + (h1 - h0) * f; cyl((x - back * f, -w, z), (x - back * f, w, z), .2, m, n=6)
    box(x - back * .5, 0, d + h0 + (h1 - h0) * .5, 2.4, 2.4, .5, m); box(x - back * .5 + .8, 0, d + h0 + (h1 - h0) * .5 + 1.1, .4, 3.4, 1.1, 'gun')
def deckhouse(s, u0, u1, h1, w=.86, spy='spy1d', aft=True, h0=0, z=.63, up=3.4, bw=.62):
    """Forward deckhouse with four angled array faces and the bridge on top."""
    a, e, d = s.x(u0), s.x(u1), s.z(u0) + h0; W = w * s.B; c = W * .26; f = 2.6; i = 1.4
    rings(s.m, [[(a, -W / 2 + c, d - .3), (a + c, -W / 2, d - .3), (e - c, -W / 2, d - .3), (e, -W / 2 + c, d - .3), (e, W / 2 - c, d - .3), (e - c, W / 2, d - .3), (a + c, W / 2, d - .3), (a, W / 2 - c, d - .3)], [(a + i, -W / 2 + c + .6, d + h1), (a + c + .8, -W / 2 + i, d + h1), (e - c - f * .8, -W / 2 + i, d + h1), (e - f, -W / 2 + c + .4, d + h1), (e - f, W / 2 - c - .4, d + h1), (e - c - f * .8, W / 2 - i, d + h1), (a + c + .8, W / 2 - i, d + h1), (a + i, W / 2 - c - .6, d + h1)]])
    for k in S2:
        for x, yaw, on in ((e - c * .5 - f * z * .92, 45, 1), (a + c * .5 + .8 * z, 135, aft)):
            if on:
                with at(x, k * (W / 2 - c * .5 - .9 * z), d + h1 * z, yaw=k * yaw, pitch=9): cyl((-.2, 0, 0), (.32, 0, 0), 1.95, 'navyd' if spy == 'spy1d' else 'gun', n=8); cyl((.3, 0, 0), (.4, 0, 0), 1.65, 'cream' if spy == 'spy1d' else 'navyd', n=8)
    s.bridge(u1 - (u1 - u0) * .62 - .012, u1 - .018, bw, h0 + h1 - .2, h0 + h1 + up, f=1.6)
def aegis(L, B, fwd=10.5, aft=6.2, hangar=True, mast='tripod', gun='mk45', spy='spy1d', harp=True, ciws=(1, 1), draft=None, big=0, funnels=((.35, .405), (.462, .518)), house=(.548, .745), h=9, m='navy', gu=.886, vf=(.775, .84), flat=1, k=1, mastu=None, park=False):
    s = Ship(L, B, [(0, aft), (.72, aft + .3), (1, fwd)], m, draft=draft)
    s.flight(.02, .155 if hangar else .16)
    if hangar: s.blk(.165, .30, .82, 0, 6.2, i=.7, b=.5); s.blk(.168, .172, .28, .3, 4.8, 'gun', y=B * .2); s.blk(.168, .172, .28, .3, 4.8, 'gun', y=-B * .2); s.vls(.262, .302, .46, 6.4)
    else: s.vls(.19, .26, .5)
    s.blk(.295, .47, .74, 0, 4.8, i=.8); s.blk(.455, .55, .56, 0, 4.0, i=.6)
    for a, b in funnels: s.blk(a - .008, b + .008, .5, 0, 8.4, i=.9, f=1, b=1); s.funnel(a, b, .4, 8, 11.6)
    deckhouse(s, *house, h, spy=spy, up=3.4 + big, bw=.62 + big * .02); u = mastu or (house[0] + house[1]) / 2 + .015; H = h + 3 + big
    if mast == 'tripod': tripod(s, u, H, H + 13)
    elif mast == 'lattice': s.lat(u - .03, H - 2, H + 15, 3.2, .7); s.pole(u - .03, H + 14, H + 21, .3); [s.pole(u - .03, H + a, H + a + .1, .2, yards=((H + a, w),)) for a, w in ((6, 5.5), (10, 5), (13.5, 3.6))]
    else: s.tower(u - .055, u + .005, .3, H - 1, H + 11, f=2.2, b=.6, i=1.6); s.pole(u - .03, H + 10, H + 19, .35, yards=((H + 12, 4), (H + 15, 3))); s.blk(u - .02, u + .0, .4, H + 6, H + 7.2, 'gun')
    for uu, hh in ((house[1] - .055, h + 3.6 + big), (.44, 9.0 if not hangar else 9.6), (.325, 6.4)): s.put(g.spg62, uu, hh, yaw=0 if uu > .5 else 180); uu < .5 and s.blk(uu - .009, uu + .009, .16, 4, hh + .1, f=.3, b=.3, i=.3)
    if ciws[0]: s.put(g.phalanx, .757, .2)
    if ciws[1]: s.put(g.phalanx, .28 if hangar else .312, 6.4 if hangar else 4.9, yaw=180)
    if harp: s.put(g.harpoon_quad, .425 if not hangar else .43, 5, yaw=90); s.put(g.harpoon_quad, .415, 5, yaw=-90)
    s.vls(*vf, .52); s.put(getattr(g, gun), gu, .2); s.boats(.53, 2.2, .36, 6, 'gun')
    for n, u, z in (('mk41', sum(vf) / 2, s.z(.8) + .6), ('mk45', gu, s.z(gu) + 1.6), ('spy', house[1] - .02, s.z(.73) + h * .63), ('ciws', .757, s.z(.757) + 2), ('ciws2', .28 if hangar else .312, s.z(.3) + (8.6 if hangar else 7)), ('harp', .425, s.z(.42) + 6.4), ('lm2500', sum(funnels[0]) / 2, -.6), ('lm2500', sum(funnels[1]) / 2, -.6), ('sonar', .95, -7.4), ('towed', .01, -1), ('slq32', .565, s.z(.56) + 8.4), ('heli', .09, s.z(.09) + 3), ('mk32', .54, s.z(.54) + 1.4)): mark(n, s.x(u), 0, z)
    if park:
        from land_air import MODELS as LA
        with at(s.x(.085), 0, s.z(.08) + 2.3): LA['mh60r']['fn']()
    for k_ in S2: s.put(g.mk32_tubes, .54, .2, y=k_ * B * .44, yaw=k_ * 60); s.put(g.slq32_box, .565, 7, y=k_ * B * .36, yaw=k_ * 90)
    return s
@model('burke', 155.3, plat='burke')
def burke(): aegis(155.3, 20.1, harp=False, ciws=(0, 1))
def underwater(L):
    """Bow sonar dome, shafts, screws and rudders."""
    X = lambda u: (u - .5) * L; body([(X(.865), .2, .2, -6.2), (X(.89), 1.7, 1.2, -6.6), (X(.93), 2.5, 1.9, -6.9), (X(.965), 2.4, 1.8, -6.9), (X(.985), 1.3, 1.1, -6.7), (X(.992), .1, .1, -6.6)], 'black', 24)
    for y in (-3.4, 3.4):
        cyl((X(.30), y, -5.2), (X(.075), y, -6.4), .35, 'gun', n=10); cyl((X(.12), y, -3), (X(.12), y, -6), .3, 'gun', n=8); prism([(X(.03), -2), (X(.056), -2), (X(.052), -7.2), (X(.034), -7.2)], y - .3, y + .3, 'red')
        for k in range(5):
            with at(X(.072), y, -6.4, roll=k * 72): box(0, 0, 1.4, .5, .9, 2.2, 'brass')
SCREWS = {'perry': (1, 1), 'kaman-class': (4, 2), 'ara-general-belgrano': (4, 1), 'saar3-class': (4, 2), 'osa-class': (3, 2), 'nimitz-class': (4, 2), 'ford': (4, 2)}  # shafts, rudders; everything else has two of each
DOME = {'burke', 'kongo', 'atago', 'maya', 'sejong', 'tico', 'spruance', 'type26'}
def underside(name, L):
    """Screws, shafts, rudders and bow sonar for the turnable model, scaled to the hull drawn when FULL is set."""
    n, rud = SCREWS.get(name, (2, 2)); L *= .955 if L > 200 else 1; D = L * .042; X = lambda u: (u - .5) * L; r = D * .33
    for i in range(n):
        y = (i - (n - 1) / 2) * D * (.95 if n < 3 else .5); out = .05 if n == 4 and i in (0, 3) else 0; x = X(.062 + out)
        cyl((X(.27 + out), y, -D * .72), (x, y, -D * .86), D * .045, 'gun', n=10); cyl((x + L * .03, y, -D * .4), (x + L * .03, y, -D * .84), D * .04, 'gun', n=8); cyl((x - D * .12, y, -D * .87), (x + D * .12, y, -D * .87), D * .08, 'brass', n=12)
        for k in range(5):
            with at(x, y, -D * .87, roll=k * 72): box(0, 0, r * .55, D * .09, r * .42, r, 'brass')
    for i in range(rud): y = (i - (rud - 1) / 2) * D * .95; prism([(X(.018), -D * .3), (X(.044), -D * .3), (X(.04), -D * 1.0), (X(.022), -D * 1.0)], y - D * .045, y + D * .045, 'red')
    if name in DOME: k = D / 6.5; body([(X(.865), .2, .2, -6.2 * k), (X(.89), 1.7, 1.2, -6.6 * k), (X(.93), 2.5, 1.9, -6.9 * k), (X(.965), 2.4, 1.8, -6.9 * k), (X(.985), 1.3, 1.1, -6.7 * k), (X(.992), .1, .1, -6.6 * k)], 'black', 24)
def flight(f):
    old = f in ('I', 'II'); L = 153.9 if old else 155.3; aegis(L, 20.1, hangar=not old, harp=old, ciws=(old or f == 'IIA', 1), spy='spy6' if f == 'III' else 'spy1d', h=9 if f != 'III' else 9.6, park=not old); underwater(L)
MODELS['_burke-I'] = dict(fn=lambda: flight('I'), ids=['_burke-I'], size=153.9, side='side', az=-50, el=17, roll=0, plat=[]); MODELS['_burke-II'] = {**MODELS['_burke-I'], 'fn': lambda: flight('II'), 'ids': ['_burke-II']}
MODELS['_burke-IIA'] = {**MODELS['_burke-I'], 'fn': lambda: flight('IIA'), 'ids': ['_burke-IIA'], 'size': 155.3}; MODELS['_burke-III'] = {**MODELS['_burke-IIA'], 'fn': lambda: flight('III'), 'ids': ['_burke-III']}
@model('kongo', 161)
def kongo(): aegis(161, 21, hangar=False, mast='lattice', gun='oto127c', big=1.8, h=10)
@model('atago', 165)
def atago(): aegis(165, 21, mast='tower', gun='mk45', big=2, h=10.4)
@model('maya', 170)
def maya(): aegis(170, 21, mast='tower', gun='mk45', big=2.4, h=10.6, funnels=((.355, .41), (.468, .52)))
@model('sejong', 166)
def sejong(): aegis(166, 21.4, mast='tower', gun='mk45', big=1.4, h=9.8, vf=(.765, .85), ciws=(0, 1)); 

def modern(L, B, aft=6, fwd=10, m='navy', gun='mk45', house=(.52, .74), h=6, up=5, tower=None, tz=18, spy=None, funnel=((.36, .41),), hang=(.17, .33), hh=6.4, vls=(.77, .83), gu=.885, dome=None, ciws=None, harp=.46, w=.98, mid=5.2, sheerline=None, mast=8, br=(.6, .74)):
    """Slab-sided stealthy ship with an integrated mast."""
    s = Ship(L, B, sheerline or [(0, aft), (.75, aft + .6), (1, fwd)], m); s.flight(.015, hang[0] - .01); s.blk(*hang, w, 0, hh, i=1.0, b=.4); s.blk(hang[0] - .003, hang[0] + .002, .42, .3, 5, 'gun')
    s.blk(hang[1] - .01, house[0] + .01, w * .8, 0, mid, i=1.0); s.blk(*house, w, 0, h, i=1.2, f=1.6, b=.8); s.bridge(*br, w * .8, h - .2, h + up, f=2.2, i=1.2)
    for a, b in funnel: s.blk(a - .01, b + .012, .5, mid - .5, hh + 2.4, i=1, f=1.2, b=1); s.funnel(a, b, .34, hh + 2, hh + 5.6)
    if tower: s.tower(*tower, .46, h - .3, tz, f=2.2, b=1.6, i=2.2); c = (tower[0] + tower[1]) / 2; s.pole(c, tz - .5, tz + mast, .35, yards=((tz + 2.4, 3.4), (tz + 4.6, 2.4)))
    if spy:
        for k in S2:
            for x, yw in ((tower[1], 45), (tower[0], 135)):
                with at(s.x(x) + (-1.9 if yw < 90 else 1.6), k * B * .165, s.z(x) + spy, yaw=k * yw, pitch=10): cyl((-.2, 0, 0), (.4, 0, 0), 2.0, 'navyd', n=8); cyl((.38, 0, 0), (.48, 0, 0), 1.65, 'cream', n=8)
    if dome: s.put(lambda: (cyl((0, 0, -1.5), (0, 0, .4), 1.1, 'navyd'), sph(0, 0, 1.4, 1.7, 'radome')), dome[0], dome[1])
    if vls: s.vls(*vls, .5)
    if gun: s.put(getattr(g, gun), gu, .2)
    if harp:
        for k in S2: s.put(g.nsm_quad, harp, mid + .1, y=k * 1.5, yaw=k * 90)
    for u, hc, yw in ciws or (): s.put(g.phalanx, u, hc, yaw=yw)
    s.boats((hang[1] + house[0]) / 2, 2.6, .4, 7, 'gun'); return s
@model('alvaro', 146.7)
def alvaro(): modern(146.7, 18.6, tower=(.565, .69), tz=22.5, spy=16.5, funnel=((.45, .505), (.35, .39)), house=(.53, .75), br=(.61, .745), harp=None, mast=9)
@model('hobart', 147.2)
def hobart(): modern(147.2, 18.6, tower=(.565, .69), tz=23, spy=17, funnel=((.45, .505), (.35, .39)), house=(.53, .75), br=(.61, .745), harp=.415, ciws=((.2, 6.5, 180),), mast=11)
@model('nansen', 134)
def nansen(): s = modern(134, 16.8, tower=(.56, .665), tz=21, spy=15.4, funnel=((.42, .47),), house=(.52, .75), br=(.59, .74), gun='mk75', harp=.36, vls=(.78, .815), hh=6)
@model('const', 151)
def const(): modern(151, 19.8, tower=(.62, .70), tz=20.5, spy=14.5, funnel=((.47, .52), (.40, .44)), house=(.55, .755), br=(.65, .755), gun='bofors57', harp=.36, vls=(.78, .84), mast=11)
@model('f127', 178)
def f127(): modern(178, 24, aft=7, fwd=12, tower=(.57, .69), tz=27, spy=20.5, funnel=((.42, .47),), house=(.5, .76), br=(.62, .755), h=8, up=6, harp=.36, vls=(.775, .85), gun='oto127lw', hh=7.6)
@model('type26', 149.9)
def type26(): s = modern(149.9, 20.8, m='rn', aft=6.5, fwd=11, tower=(.6, .665), tz=23, funnel=((.46, .51),), house=(.5, .755), br=(.62, .75), h=6.6, up=5, harp=None, vls=(.775, .845), hang=(.18, .38), hh=8, mast=9, mid=6.5); s.put(g.artisan, .632, 23.4); s.put(g.phalanx, .4, 8.4, y=6, yaw=90); s.put(g.phalanx, .4, 8.4, y=-6, yaw=-90)
@model('kdx2', 150)
def kdx2(): s = modern(150, 17.4, tower=(.615, .665), tz=21, funnel=((.42, .48),), house=(.53, .75), br=(.62, .745), h=6, up=5, harp=.5, vls=(.775, .83), gun='mk45', hh=6.2, mast=9); s.put(g.goalkeeper, .22, 6.4, yaw=180); s.put(g.sps49, .4, 11.5); s.put(g.stir, .7, 11.4); s.put(g.stir, .335, 6.6, yaw=180); s.put(g.ram21, .755, 6.2)
@model('absalon', 137)
def absalon(): s = modern(137, 19.5, aft=7.5, fwd=11.5, tower=(.6, .665), tz=21, funnel=((.46, .5),), house=(.45, .75), br=(.62, .745), h=7.4, up=5, harp=None, vls=None, gun='mk45', hang=(.2, .47), hh=8.4, mid=7.6, gu=.86, mast=8); s.put(g.dome3d, .632, 21.3); s.put(g.nsm_quad, .5, 7.8, y=2, yaw=90); s.put(g.nsm_quad, .52, 7.8, y=-2, yaw=-90); s.put(g.millennium, .79, .3); s.put(g.millennium, .24, 8.6, yaw=180)

# ---------- cold war US ----------
@model('tico', 173)
def tico():
    s = Ship(172.8, 16.8, [(0, 5.6), (.12, 5.6), (.13, 8), (.72, 8.4), (.85, 10.4), (1, 12.6)]); s.put(g.mk45, .07, .2, yaw=180); s.vls(.15, .2, .55); s.flight(.215, .335); s.blk(.34, .45, .8, 0, 5.4, i=.4); s.blk(.36, .43, .74, 5, 10.4, i=.8); s.blk(.45, .56, .66, 0, 5.2, i=.4); s.blk(.545, .735, .92, 0, 5.4, i=.4); s.blk(.565, .725, .86, 5, 12, i=.8, f=.8)
    s.bridge(.63, .732, .84, 11.8, 15.6, f=1.2); 
    for u, h, fw in ((.727, 9, 1), (.358, 7.8, 0)):
        with at(s.x(u) + (.7 if fw else -.1), 0, s.z(u) + h, yaw=0 if fw else 180, pitch=6): cyl((-.2, 0, 0), (.45, 0, 0), 2.1, 'navyd', n=8); cyl((.43, 0, 0), (.53, 0, 0), 1.75, 'cream', n=8)
    for u, h in ((.64, 8.6), (.40, 7.6)):
        for k in S2:
            with at(s.x(u), k * s.B * (.4 if u > .5 else .335), s.z(u) + h, yaw=k * 90, pitch=6): cyl((-.2, 0, 0), (.45, 0, 0), 2.1, 'navyd', n=8); cyl((.43, 0, 0), (.53, 0, 0), 1.75, 'cream', n=8)
    s.funnel(.462, .515, .5, 4, 14.5); s.funnel(.555, .6, .5, 11, 17.4); s.lat(.538, 5, 27, 3, .7, bays=6); s.lat(.44, 5, 30, 3, .7, bays=6); s.put(g.sps49, .44, 30.4); s.pole(.538, 27, 34, .3, yards=((28, 5), (24, 5)))
    s.put(g.spg62, .69, 15.8); s.put(g.spg62, .655, 15.8); s.put(g.spg62, .425, 10.6, yaw=180); s.put(g.spg62, .37, 10.6, yaw=180); s.vls(.765, .82, .55); s.put(g.mk45, .865, .2); s.put(g.phalanx, .5, 5.6, y=6, yaw=90); s.put(g.phalanx, .5, 5.6, y=-6, yaw=-90); s.put(g.harpoon_quad, .015, .3, yaw=150)
@model('spruance', 171.6, plat='spruance')
def spruance():
    s = Ship(171.6, 16.8, [(0, 5.4), (.115, 5.4), (.125, 7.6), (.74, 8.2), (.86, 10), (1, 12.4)]); s.ports(.2, .86); s.put(g.mk45, .068, .2, yaw=180); s.put(g.mk29, .155, .3, yaw=180); s.flight(.215, .33); s.blk(.335, .44, .8, 0, 6, i=.4); s.blk(.44, .56, .62, 0, 5, i=.4); s.blk(.55, .735, .86, 0, 5.2, i=.4); s.blk(.58, .72, .74, 5, 8.4, i=.5); s.bridge(.65, .728, .8, 8, 12, f=.8)
    s.funnel(.40, .46, .52, 4.6, 14); s.funnel(.565, .615, .52, 8, 17); s.lat(.525, 5, 27, 3.2, .8, bays=6); s.lat(.635, 11, 27, 2.6, .7, bays=4); s.pole(.525, 27, 33, .3, yards=((28, 4.5),)); s.pole(.635, 27, 33, .3, yards=((25, 4), (29, 3)))
    with at(s.x(.525) + 2, 0, s.z(.5) + 22): g.sps40()
    s.put(g.spg60, .66, 12.4); s.vls(.775, .835, .55); s.put(g.mk45, .875, .2); s.put(g.harpoon_quad, .49, 5.2, yaw=90); s.put(g.harpoon_quad, .505, 5.2, yaw=-90); s.put(g.phalanx, .6, 8.6, y=-4.6, yaw=-90); s.put(g.phalanx, .43, 6.2, y=5, yaw=90); s.boats(.47, 2.4, .42, 7, 'gun')
@model('perry', 138.1, plat='perry')
def perry():
    s = Ship(138.1, 13.7, [(0, 6.2), (.72, 6.4), (.86, 8.2), (1, 10.6)]); s.flight(.02, .16); s.blk(.17, .34, .9, 0, 5.8, i=.2); [s.blk(.167, .172, .32, .3, 5, 'gun', y=k * 3) for k in S2]; s.blk(.34, .74, .84, 0, 5.2, i=.3); s.bridge(.64, .735, .84, 5, 8.6, f=.5); s.funnel(.325, .385, .42, 5, 9.6); s.put(g.phalanx, .24, 6, yaw=180); s.put(g.mk75, .47, 5.4); s.lat(.6, 5, 21, 2.6, .8, bays=5); s.lat(.415, 5, 13.5, 2.4, 1.4, bays=3); s.put(g.sps49, .68, 9.4); s.put(g.stir, .53, 7.4); s.blk(.52, .54, .3, 5, 7.4)
    s.pole(.6, 21, 27, .3, yards=((17, 4), (21.5, 3))); s.put(lambda: (cyl((0, 0, -1.2), (0, 0, 0), .8, 'navyd'), sph(0, 0, 1.1, 1.4, 'radome')), .665, 9.4); s.put(g.mk13, .835, .4); s.boats(.4, 2.6, .46, 6, 'gun')

# ---------- Royal Navy ----------
RN = dict(m='rn', deck='rndeck')
def dome909(k=1): cyl((0, 0, -.2), (0, 0, 1.0), 1.4, 'navyd'); sph(0, 0, 2.5, 2.0, 'cream', half=False)
@model('type42 hms-sheffield hms-coventry hms-glasgow', 125, plat='type42')
def type42():
    s = Ship(125, 14.3, [(0, 5.4), (.62, 5.8), (.82, 7.4), (1, 9.6)], **RN); s.ports(.2, .86); s.flight(.015, .115); mark('lynx', s.x(.055), 0, 7)
    s.blk(.12, .245, .84, 0, 6, i=.3); s.blk(.117, .122, .5, .3, 5, 'gun'); s.put(dome909, .185, 6.2, name='t909'); s.blk(.245, .66, .72, 0, 3.4, i=.3); s.blk(.30, .40, .5, 3, 6.6, i=.4); s.blk(.56, .745, .82, 0, 6.4, i=.4, f=.8); s.bridge(.62, .735, .76, 6, 10, f=1.2)
    s.funnel(.445, .525, .46, 3, 12.6); s.lat(.37, 6, 19, 1.8, .7, bays=4); s.put(g.t992, .37, 19.2, name='t992'); s.pole(.37, 19, 22, .2); s.blk(.565, .60, .34, 6, 14, i=.6, f=.5, b=.5); s.pole(.582, 14, 24.5, .45, yards=((16, 4.6), (18.4, 3.6))); s.put(g.t965, .582, 20.2, name='t965'); mark('uaa1', s.x(.582), 0, s.z(.58) + 16.5); s.put(dome909, .69, 10.2, name='t909')
    s.blk(.77, .82, .5, 0, 1.6); s.put(g.seadart_launcher, .81, .8, name='seadart'); s.put(g.mk8, .895, .2, name='mk8'); s.boats(.30, 2.4, .42, 6.5, 'navyd'); mark('corvus', s.x(.64), -6, s.z(.64) + 7); [s.put(g.oerlikon, .34, 3.4, y=k * 5.6, yaw=k * 90) for k in S2]; [s.put(g.mk32_tubes, .52, 3.4, y=k * 5.4, yaw=k * 60) for k in S2]
@model('type22 hms-brilliant hms-broadsword', 131.2, plat='type22')
def type22():
    s = Ship(131.2, 14.8, [(0, 5.8), (.6, 6), (.8, 7.4), (1, 9.8)], **RN); s.ports(.2, .86); s.flight(.015, .13); s.blk(.135, .28, .86, 0, 6.2, i=.3); s.blk(.132, .137, .55, .3, 5.2, 'gun'); s.put(g.seawolf6, .235, 6.4, yaw=180, name='seawolf'); s.put(g.t910, .185, 6.4, yaw=180); s.blk(.28, .60, .72, 0, 4, i=.3); s.funnel(.40, .485, .5, 3.6, 13); s.blk(.545, .755, .84, 0, 6.2, i=.4, f=.8); s.bridge(.63, .745, .76, 6, 9.8, f=1.1)
    s.blk(.58, .62, .36, 6, 15, i=.7, f=.7, b=.7); s.pole(.60, 15, 25, .5, yards=((17, 4.6), (20, 3.6))); s.put(g.t967, .60, 25.2); s.pole(.345, 4, 20, .5, yards=((15, 3.6),)); s.put(g.t910, .69, 10); s.put(g.seawolf6, .79, .5, name='seawolf'); s.blk(.775, .81, .45, 0, 1.2); [s.put(g.exocet_box, .88, .6, y=k * 2.2 + (.6 if k > 0 else -.6), yaw=k * 28, name='exocet') for k in S2]; s.boats(.32, 3, .43, 6.5, 'navyd'); [s.put(g.oerlikon, .52, 4.2, y=k * 5.8, yaw=k * 90) for k in S2]
@model('type21 hms-arrow', 117, plat='type21')
def type21():
    s = Ship(117, 12.7, [(0, 5), (.6, 5.4), (.8, 7), (1, 9.4)], **RN); s.ports(.2, .86); s.flight(.015, .13); s.blk(.135, .27, .84, 0, 5.8, i=.2); s.blk(.132, .137, .55, .3, 5, 'gun'); s.put(g.seacat, .225, 6, yaw=180, name='seacat'); s.blk(.27, .6, .7, 0, 3.4, i=.3); s.funnel(.42, .51, .5, 3, 11.4, b=2.5); s.blk(.53, .73, .84, 0, 5.4, i=.4, f=.8); s.bridge(.61, .72, .76, 5.2, 8.8, f=1.4); s.pole(.575, 5, 23, .55, yards=((13, 4.4), (17, 3.4))); s.put(g.t992, .575, 23.2); s.pole(.36, 3, 16, .45, yards=((12, 3.2),)); s.put(g.t910, .655, 9); s.put(g.t910, .31, 4, yaw=180)
    [s.put(g.exocet_box, .785, .6, y=k * 2.6, yaw=k * 26, name='exocet') for k in S2]; s.put(g.mk8, .885, .2, name='mk8'); s.boats(.345, 2.4, .43, 6, 'orange'); mark('lynx', s.x(.06), 0, 6)
@model('hms-yarmouth', 113, plat='rothesay')
def rothesay():
    s = Ship(112.8, 12.5, [(0, 4.4), (.12, 4.4), (.13, 5.4), (.72, 5.6), (.73, 7.8), (.85, 8.4), (1, 10)], **RN); s.ports(.2, .86); s.put(g.limbo, .16, .2, name='limbo'); s.flight(.19, .27, .7); s.blk(.275, .37, .72, 0, 5.4, i=.2); s.blk(.37, .66, .66, 0, 3.4, i=.3); s.put(g.seacat, .325, 5.6, yaw=180, name='seacat'); s.funnel(.43, .5, .5, 3, 11); s.blk(.545, .70, .76, 0, 5.6, i=.4); s.bridge(.6, .69, .7, 5.4, 9, f=1.2); s.lat(.56, 5, 18, 2, .7, bays=4); s.put(g.t993, .56, 18.4); s.pole(.56, 18, 23, .25, yards=((15, 3.6),)); s.pole(.39, 3, 17, .4, yards=((13, 2.8),)); s.put(g.t910, .64, 9.2); s.put(g.mk6, .81, .2, name='mk6'); s.boats(.46, 2.6, .43, 7, 'navyd')
def county(exocet):
    s = Ship(158, 16.5, [(0, 5.4), (.16, 5.4), (.17, 7.4), (.7, 7.8), (.85, 9.4), (1, 11.6)], **RN); s.ports(.2, .86); s.put(g.seaslug, .065, .2, yaw=180, name='seaslug'); s.blk(.17, .30, .78, 0, 3.6, i=.3); s.flight(.175, .26, .7, 3.7); s.blk(.27, .33, .74, 3.4, 8.4, i=.3); s.put(g.t901, .245, 3.8, yaw=180); [s.put(g.seacat, .355, 3.8, y=k * 5.6, yaw=k * 90, name='seacat') for k in S2]
    s.blk(.30, .72, .7, 0, 3.8, i=.3); s.funnel(.385, .45, .46, 3.4, 13.4); s.funnel(.545, .6, .46, 3.4, 14.4); s.blk(.6, .735, .8, 0, 7, i=.4); s.bridge(.645, .728, .76, 6.6, 11, f=1); s.lat(.49, 3.5, 23, 2.6, .8, bays=6); s.put(g.t965, .49, 23.4); s.pole(.625, 7, 25, .6, yards=((17, 4.4), (21, 3.4))); s.put(g.t992, .625, 25.2); s.put(g.t910, .675, 11.2)
    if exocet: [s.put(g.exocet_box, .795, .6, y=k * 3, yaw=k * 24, name='exocet') for k in S2]
    else: s.blk(.765, .82, .56, 0, 2.6, i=.3); s.put(g.mk6, .793, 2.6)
    s.put(g.mk6, .88, .2, name='mk6'); s.boats(.44, 3.6, .42, 8, 'navyd')
@model('county-class', 158)
def county_(): county(False)
@model('hms-glamorgan', 158, plat='county')
def glamorgan(): county(True)

# ---------- others ----------
@model('alvand-class', 94.5, plat='alvand ship')
def alvand():
    s = Ship(94.5, 11.07, [(0, 3.6), (.16, 3.6), (.17, 5.4), (.7, 5.6), (.85, 7), (1, 8.8)]); s.ports(.2, .86); s.put(g.limbo, .1, .2); [s.put(g.c802_box, .235, 0.4, y=k * 1.6, yaw=k * 28) for k in S2]; s.put(g.oerlikon35, .3, 3.2, yaw=180); s.blk(.27, .72, .72, 0, 3, i=.3); s.funnel(.40, .485, .52, 2.6, 9.6, b=2); s.blk(.53, .73, .8, 0, 4.8, i=.4, f=.8); s.bridge(.6, .725, .74, 4.6, 7.8, f=1.2); s.pole(.565, 4, 19, .5, yards=((12, 3.6), (15, 2.8))); s.put(g.dome_small, .565, 19); s.put(g.dome_small, .665, 7.8); s.put(g.mk8, .845, .2); s.boats(.36, 3.4, .36, 5, 'orange')
@model('ara-general-belgrano', 185.4, plat='belgrano')
def belgrano():
    s = Ship(185.4, 18.8, [(0, 6.4), (.6, 6.6), (.8, 8), (1, 11)], fine=.5); s.ports(.2, .86)
    s.put(g.crane, .015, .2); s.blk(.165, .30, .5, 0, 3.6, i=.3); s.put(g.six_in, .12, .4, yaw=180, name='g6'); s.put(g.six_in, .205, 3.8, yaw=180, name='g6'); s.blk(.28, .75, .62, 0, 3.4, i=.4); s.blk(.60, .74, .56, 3, 9, i=.4, f=.8); s.bridge(.64, .725, .46, 8.8, 13.2, f=1)
    s.put(g.six_in, .905, .4, name='g6'); s.blk(.80, .865, .5, 0, 2.8, i=.3); s.put(g.six_in, .835, 3.0, name='g6'); s.blk(.745, .80, .48, 0, 1.6, i=.2); s.put(g.six_in, .765, 1.0, name='g6')
    s.funnel(.545, .59, .42, 3, 18); s.funnel(.42, .465, .42, 3, 17); s.pole(.625, 9, 31, .65, yards=((19, 5.6), (24, 4.4))); s.put(g.sps40, .625, 27); s.pole(.375, 3, 27, .6, yards=((17, 4.4), (22, 3.4))); s.put(g.dish_big, .375, 23.5); s.blk(.33, .36, .4, 3, 8, i=.3); s.put(g.director, .345, 8); s.put(g.director, .68, 13.2)
    for u in (.41, .5, .565): [s.put(g.five_in, u, 3.6 - 2.2, y=k * 7.6, yaw=k * 70, name='g5') for k in S2]
    [s.put(g.seacat, .3, 3.8, y=k * 4, yaw=k * 100, name='seacat') for k in S2]; s.boats(.49, 5, .28, 8, 'navyd')
@model('saar3-class', 45, plat='saar3')
def saar3():
    s = Ship(45, 7.62, [(0, 1.9), (.6, 2.3), (1, 4.2)], keel=.6); s.blk(.5, .76, .66, 0, 2.0, i=.3, f=1.2, b=.3); s.bridge(.56, .72, .56, 1.9, 3.7, f=.9, i=.3); s.lat(.56, 2, 9.4, .9, .3, bays=4); s.pole(.56, 9, 12, .12, yards=((8, 1.6),)); s.put(g.nav_radar, .56, 9.6, k=.7); s.put(g.dome_small, .53, 3.6, k=.45); s.put(g.mk75, .87, .1, k=.62); s.blk(.36, .5, .42, 0, 1.0, i=.2)
    for u, y, yw in ((.12, 1.7, 22), (.12, -1.7, -22), (.27, 1.7, 22), (.27, -1.7, -22), (.40, 1.9, 60), (.42, -1.9, -60)): s.put(g.gabriel_box, u, .7, y=y, yaw=yw)
@model('osa-class', 38.6, plat='osa')
def osa():
    s = Ship(38.6, 7.64, [(0, 1.9), (.6, 2.2), (1, 3.8)], keel=.6); s.blk(.40, .70, .5, 0, 2.0, i=.4, f=1, b=.4); s.bridge(.5, .68, .42, 1.9, 3.5, f=.8, i=.3); s.pole(.47, 2, 9.4, .22, yards=((6.8, 1.4),)); s.put(g.nav_radar, .47, 7.6, k=.8); s.blk(.33, .37, .3, 0, 3.2, i=.2); s.put(g.dome_small, .35, 3.4, k=.5); s.put(g.ak230, .865, .1); s.put(g.ak230, .08, .1, yaw=180)
    for u, p in ((.255, 11), (.56, 11)):
        for k in S2:
            with at(s.x(u), k * 2.55, s.z(u) + 1.15, yaw=k * 3, pitch=p): g.styx_box()

# ---------- carriers ----------
def jetp(m='jetd', k=1):
    """Tiny parked jet for flight decks."""
    body([(7, .1, .1, 1.6), (4, .7, .8, 1.6), (-4, .9, .8, 1.6), (-7, .5, .5, 1.6)], m, 8); wings((2.5, -3, .6, 1.8, .4), (-1.6, -3, 5.2 * k, 1.8, .3), m); wings((-4, -6.6, .6, 1.8, .3), (-5.6, -6.8, 2.8, 1.8, .3), m); [fin((-3.4, -6, s * .9, 2, .3), (-5.4, -6.8, s * 1.3, 4.6, .3), m) for s in S2]; body([(4.6, .1, .1, 2.1), (3.6, .45, .55, 2.4), (2, .1, .2, 2.3)], 'glass', 8)
def line(p, q, w, z, m='white'):
    a = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
    with at((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, z, yaw=a): box(0, 0, 0, math.dist(p, q), w, .1, m)
def carrier(L, B, D, deck, m='navy', dk='flight', hullb=None, fwd=None):
    s = Ship(L * .955, hullb, [(0, D - 3), (.8, D - 3), (1, D - 1.5)], m, dk, fine=.62, rake=.07, keel=2.2, flare=.8); plan(deck, D - 2.6, D - .2, m); plan(deck, D - .2, D, dk); return s
def usn(L, isl, n=26, m='navy'):
    k = L / 333; D = 19.5; P = [(-166, -30), (-166, 14), (-120, 14), (-112, 33), (28, 38), (52, 36), (84, 21), (150, 17), (166, 11), (166, -12), (70, -22), (62, -36), (-104, -37), (-116, -31)]; P = [(x * k, y) for x, y in P]
    s = carrier(L, 77, D, P, m, hullb=41); line((-160 * k, 0), (84 * k, 31), .9, D + .1); line((-160 * k, -13), (92 * k, 18), .9, D + .1); line((-160 * k, 14), (70 * k, 42 - 5), .9, D + .1); line((165 * k, 0), (20 * k, -2), .7, D + .1); line((165 * k, -10), (62 * k, -20), .7, D + .1, 'yellow'); [line((x * k, y), (x * k + 90 * k, y * .82), .8, D + .12, 'steel') for x, y in ((72, 8), (72, -13))]
    for x in (-125, -112, -99): line((x * k, -9), (x * k + 3, 20), .5, D + .1, 'steel')
    x = isl * k
    with at(x, -30.5, D): blk(-15, 15, 9, 0, 8, m); blk(-12, 13, 8, 8, 15, m, f=.8, b=1); blk(-11, 12.8, 9.6, 12.2, 14.0, 'glass'); blk(-9, 9, 7, 15, 20, m, f=1, b=1); blk(-8, 9.2, 8, 17.2, 18.6, 'glass'); cyl((-1, 0, 20), (-1, 0, 40), .9, 'navyd', .5); [cyl((-1, -w, h), (-1, w, h), .35, 'navyd') for h, w in ((27, 7), (32, 5.5), (36, 4))]
    with at(x + 5, -30.5, D + 23): cyl((0, 0, -4), (0, 0, 0), .8, 'navyd'); box(0, 0, 1.6, .8, 7.5, 3.6, 'navyd')
    R = [(-60 + i * 11, -30, 60) for i in range(3)] + [(-100 + i * 12, -29, 70) for i in range(3)] + [(30 + i * 12, -27, 80) for i in range(3)] + [(98 + i * 11, -9 + i, 125) for i in range(4)] + [(92 + i * 11, 8 - i, -125) for i in range(4)] + [(74, -5, 0), (-150, -22, 50), (-140, -24, 50)]
    for a, y, yw in R[:n]:
        if abs(a * k - x) > 20 or y > -20:
            with at(a * k, y, D, yaw=yw): jetp()
    s.put(g.phalanx, .02, 0, y=-17, yaw=180, z=D - 4); return s
CV = dict(az=-46, el=27)
@model('nimitz-class', 332.8, plat='nimitz', **CV)
def nimitz(): usn(332.8, -38)
@model('ford', 337, **CV)
def ford(): usn(337, -66)
@model('charles-de-gaulle', 261.5, **CV)
def cdg():
    D = 17.5; s = carrier(261.5, 64.4, D, [(-130, -20), (-130, 14), (-96, 15), (-86, 27), (20, 32), (62, 24), (84, 15), (128, 11), (130, 8), (130, -9), (96, -17), (30, -29), (-76, -30), (-92, -22)], hullb=31.5)
    line((-126, 1), (66, 23), .8, D + .1); line((-126, -9), (64, 12), .8, D + .1); line((128, -2), (40, -5), .7, D + .12, 'steel'); line((56, 17), (-20, 11), .7, D + .12, 'steel')
    with at(34, -23, D): blk(-15, 16, 9, 0, 9, 'navy', f=1); blk(-12, 14, 8, 9, 15, 'navy', f=1.4, b=1.5); blk(-9, 13.4, 9, 11.8, 13.4, 'glass'); blk(-8, 6, 6.4, 15, 21, 'navy', f=1.6, b=1.6, s=1); sph(9, 0, 17, 3, 'cream'); sph(-11, 0, 18, 2.4, 'cream'); cyl((-1, 0, 21), (-1, 0, 37), .9, 'navyd', .5); [cyl((-1, -w, h), (-1, w, h), .35, 'navyd') for h, w in ((27, 5.5), (32, 4))]
    for a, y, yw in [(-70 + i * 12, -23, 65) for i in range(5)] + [(84 + i * 12, -8 + i * .6, 125) for i in range(3)] + [(-116, -12, 40)]:
        with at(a, y, D, yaw=yw): jetp()
def rn_deck(L, D, P, m='rn', b=30): return carrier(L, 0, D, P, m, 'flight', hullb=b)
def ski(x0, x1, y0, y1, z, h, m):
    n = 8; c = [(x0 + (x1 - x0) * i / n, z + h * (i / n) ** 2) for i in range(n + 1)]; prism([(x0, z - 1)] + c + [(x1, z - 1)], y0, y1, m); prism([(a, b + .02) for a, b in c] + [(a, b + .25) for a, b in reversed(c)], y0 + .2, y1 - .2, 'flight')
@model('queen-elizabeth-class', 284, **CV)
def qe():
    D = 19; s = rn_deck(284, D, [(-142, -30), (-142, 24), (-128, 33), (60, 33), (84, 20), (108, 18), (108, -18), (76, -36), (-120, -37)], b=39); ski(94, 141, 2, 19, D, 6, 'rn'); plan([(106, -17), (106, 4), (136, 4), (128, -10)], D - 2.6, D, 'flight'); line((-138, 9), (96, 9), .9, D + .1); line((-138, 9), (96, 9), .3, D + .2, 'yellow')
    for x, top in ((40, 1), (-32, 0)):
        with at(x, -29, D): blk(-17, 17, 10, 0, 8, 'rn', f=1, b=1); blk(-13, 14, 9, 8, 15, 'rn', f=1.5, b=1.5); blk(-10, 13.4, 10, 11.4, 13.2, 'glass'); blk(-12, -3, 6, 15, 23, 'rn', f=1, b=1, s=.8); blk(-10.4, -4.4, 4, 23, 24.4, 'black')
        with at(x + 5, -29, D + 15): blk(-3.5, 3.5, 6, 0, 9 if top else 6, 'rn', f=.8, b=.8, s=1.2); (box(0, 0, 12.4, 2.4, 9, 5, 'navyd'), cyl((0, 0, 9), (0, 0, 10), 1.6, 'navyd')) if top else (cyl((0, 0, 6), (0, 0, 17), .7, 'navyd'), box(0, 0, 13, .7, 7, 1.6, 'navyd'))
    for i in range(6):
        with at(-122 + i * 14, -26 if i > 3 else -27, D, yaw=62): jetp(k=.95)
    for i in range(3):
        with at(-60 + i * 26, 24, D, yaw=-40): jetp(k=.95)
@model('hms-hermes', 226.9, plat='hermes', **CV)
def hermes():
    D = 14.5; s = rn_deck(226.9, D, [(-113, -14), (-113, 14), (-70, 16), (-40, 25), (20, 25), (50, 15), (96, 12), (100, 9), (100, -12), (60, -19), (-80, -19)], b=27.4); ski(74, 113, -9, 9, D, 5, 'rn'); line((-108, 0), (78, 0), .9, D + .1)
    with at(6, -14.5, D): blk(-24, 22, 8, 0, 9, 'rn'); blk(6, 20, 7, 9, 15, 'rn', f=1); blk(8, 20, 8, 12, 13.6, 'glass'); blk(-14, -2, 6.6, 9, 19, 'rn', f=1, b=2); blk(-11, -3.4, 4.6, 19, 20.4, 'black'); 
    with at(12, -14.5, D + 14): lattice(0, 20, 2.6, .9, 'navyd', 5, .3); cyl((0, -5, 14), (0, 5, 14), .3, 'navyd')
    with at(12, -14.5, D + 34.5): g.t965()
    with at(-22, -14.5, D + 8): cyl((0, 0, 0), (0, 0, 14), .7, 'navyd'); cyl((0, -4, 11), (0, 4, 11), .3, 'navyd')
    for i in range(6): 
        with at(-100 + i * 14, 6 if i % 2 else -9, D, yaw=30): jetp('ednavy', .8)
    mark('seaharrier', -58, 0, D + 4); mark('seacat', -108, -12, D); mark('seacat', 4, 25, D)
@model('hms-invincible', 210, plat='invincible', **CV)
def invincible():
    D = 14; s = rn_deck(210, D, [(-105, -13), (-105, 14), (60, 14), (82, 10), (84, 4), (84, -6), (62, -10), (58, -17), (-96, -17)], b=27.5); ski(62, 98, 0, 12.5, D, 4, 'rn'); line((-100, 6), (66, 6), .9, D + .1)
    with at(-2, -12, D): blk(-34, 32, 8.4, 0, 7, 'rn', f=1); blk(12, 31, 8, 7, 12, 'rn', f=1.2); blk(15, 30.6, 9, 9.4, 11, 'glass'); blk(4, 14, 6.4, 7, 19, 'rn', f=1, b=1.4); blk(6, 12, 4.4, 19, 20.4, 'black'); blk(-26, -16, 6.4, 7, 18, 'rn', f=1, b=1.4); blk(-24, -18, 4.4, 18, 19.4, 'black'); sph(26, 0, 14.6, 2.6, 'cream'); sph(-31, 0, 9.6, 2.6, 'cream'); blk(-8, -2, 5, 7, 20, 'rn', f=1, b=1, s=1); cyl((-5, 0, 20), (-5, 0, 27), .6, 'navyd')
    with at(-7, -12, D + 27): g.t992()
    with at(17, -12, D + 12): cyl((0, 0, 0), (0, 0, 9), .8, 'navyd'); 
    with at(17, -12, D + 21): g.t965(1)
    with at(80, -6, D - .2): g.seadart_launcher(); mark('seadart', 0, 0, 3)
    for i in range(5):
        with at(-92 + i * 14, 0 if i % 2 else -6, D, yaw=28): jetp('ednavy', .8)
    mark('seaharrier', -60, 0, D + 4)

# ---------- submarines ----------
def boat(L, R0, m='sub', sail=(.60, .72, 5.6, 1.9), planes='sail', tail='cross', bow=.12, stern=.32, hump=0, zc=0, screw='gun', prop=True):
    X = lambda u: (u - .5) * L
    body([(X(0) + .02 * L, R0 * .1, R0 * .1), (X(.06), R0 * .34, R0 * .34), (X(.14), R0 * .62, R0 * .64), (X(.22), R0 * .85, R0 * .87), (X(stern), R0, R0), (X(1 - bow), R0, R0), (X(1 - bow * .5), R0 * .88, R0 * .88), (X(1 - bow * .18), R0 * .6, R0 * .6), (X(1) - .01, R0 * .1, R0 * .1)], m, 30)
    if hump: body([(X(.2), .3, .3, R0 * .8), (X(.28), R0 * .62, R0 * .36, R0 * .82), (X(.82), R0 * .62, R0 * .36, R0 * .82), (X(.88), .3, .3, R0 * .7)], m, 18)
    a, b, h, w = sail; R = lambda x0, x1, z, k=1: [(x0 + (x1 - x0) * t, y * w * k, z) for t, y in ((0, 0), (.25, .42), (.65, .5), (.92, .3), (1, 0), (.92, -.3), (.65, -.5), (.25, -.42))]; rings(m, [R(X(a), X(b), R0 * .7), R(X(a) + .4, X(b) - .5, R0 + h, .8)]); [cyl((X(b) - (X(b) - X(a)) * t, 0, R0 + h - .2), (X(b) - (X(b) - X(a)) * t, 0, R0 + h + e), .22, 'gun', n=8) for t, e in ((.3, 2.6), (.42, 3.6), (.55, 1.8))]
    x1 = X(b) - (X(b) - X(a)) * .3
    if planes == 'sail': wings((x1 + 1.2, x1 - 1.4, w * .3, R0 + h * .5, .3), (x1 + .5, x1 - 1.2, 4.2, R0 + h * .5, .16), m)
    else: wings((X(.91) + 1, X(.91) - 1.2, R0 * .7, R0 * .35, .3), (X(.91) + .4, X(.91) - 1, R0 + 2.6, R0 * .35, .16), m)
    for k in range(4):
        with at(roll=(45 if tail == 'x' else 0) + k * 90): fin((X(.115), X(.05), 0, R0 * .3, .4), (X(.085), X(.05), 0, R0 * (1.25 if tail == 'x' else 1.12), .2), m)
    if prop:
        for k in range(7):
            with at(X(.012), 0, 0, roll=k * 360 / 7): box(0, .25, R0 * .32, .3, .75, R0 * .6, 'brass')
        cyl((X(0), 0, 0), (X(.03), 0, 0), .4, 'brass', .6)
    body([(X(.96), R0 * .3, R0 * .3, -R0 * .3), (X(.97), R0 * .3, R0 * .3, -R0 * .3)], m)
SUB = dict(az=-54, el=14)
@model('churchill', 86.9, plat='sub', **SUB)
def churchill(): boat(86.9, 5.05, sail=(.60, .70, 5.2, 2.2), planes='hull', stern=.4, bow=.16); box(8, 0, 5.1, 40, 1.6, .3, 'subd')
@model('soryu-class', 84, **SUB)
def soryu(): boat(84, 4.55, sail=(.63, .755, 5.4, 2.1), tail='x', stern=.3, hump=1)
@model('hai-kun-class', 70, **SUB)
def haikun(): boat(70, 4.0, sail=(.56, .68, 5.2, 2.0), planes='hull', tail='x', stern=.3, hump=1)
@model('type-212a', 56, **SUB)
def t212(): boat(56, 3.45, m='subd', sail=(.52, .67, 4.6, 1.9), tail='x', stern=.42, bow=.2, hump=1)

# ---------- extra ships that only appear in battles ----------
@model('_sumner', 114.8, plat='sumner')
def sumner():
    s = Ship(114.8, 12.5, [(0, 3.6), (.45, 3.8), (.46, 5.4), (.75, 6), (1, 8.6)], fine=.5); s.ports(.2, .86); s.put(g.mk6, .11, .2, yaw=180, name='g5'); s.blk(.2, .46, .5, 0, 2.6, i=.3); s.flight(.21, .29, .5, 2.7); s.blk(.46, .7, .66, 0, 3, i=.3); s.funnel(.335, .385, .42, 2.4, 11); s.funnel(.475, .525, .42, 2.6, 11.4); s.blk(.58, .7, .62, 2.8, 6, i=.3); s.bridge(.61, .695, .54, 5.8, 9, f=.8); s.pole(.555, 3, 23, .5, yards=((14, 3.8), (18, 3))); s.put(g.sps40, .555, 20); s.put(g.director, .635, 9, k=.8); s.put(g.mk6, .775, 2.2, name='g5'); s.blk(.745, .80, .5, 0, 2.2); s.put(g.mk6, .87, .2, name='g5'); s.boats(.43, 3, .38, 6, 'navyd'); s.put(g.exocet_box, .42, 2.4, y=1.5, yaw=30)
@model('_belknap', 167, plat='belknap')
def belknap():
    s = Ship(166.7, 16.7, [(0, 5.4), (.3, 5.6), (.31, 7.4), (.75, 8), (1, 12)]); s.ports(.2, .86); s.put(g.mk42, .1, .2, yaw=180); s.flight(.17, .27); s.blk(.30, .72, .74, 0, 4, i=.4); s.blk(.30, .38, .8, 0, 6.4, i=.3); s.blk(.42, .5, .5, 4, 13, i=1, f=1.5, b=1.5); s.blk(.555, .625, .5, 4, 14, i=1, f=1.5, b=1.5)
    for u, h in ((.46, 13), (.59, 14)): s.blk(u - .018, u + .018, .24, h, h + 2, 'black'); s.lat(u, h, h + 13, 1.8, .7, bays=4)
    s.put(g.sps49, .46, 26.4); s.put(g.sps40, .59, 27.4); s.blk(.62, .74, .8, 0, 6.6, i=.4); s.bridge(.66, .735, .74, 6.4, 10.4, f=.8); s.put(g.spg60, .69, 10.6); s.put(g.spg60, .66, 10.6 + 1.6); s.put(g.spg60, .39, 6.8, yaw=180); s.put(g.seadart_launcher, .84, .3); s.put(g.harpoon_quad, .345, 6.6, yaw=90); s.put(g.phalanx, .53, 4.2, y=5, yaw=90); s.put(g.phalanx, .53, 4.2, y=-5, yaw=-90)
@model('_boghammar', 13, plat='boghammar')
def boghammar():
    s = Ship(13, 3, [(0, .9), (.6, 1.1), (1, 1.7)], 'jet', 'cream', keel=.25, transom=.95); s.blk(.42, .62, .7, 0, 1.2, 'jet', f=.6, i=.2); box(s.x(.60), 0, 1.95, .3, 1.7, .4, 'glass'); s.pole(.44, 1, 3.2, .05); s.put(g.oerlikon, .8, 0, k=.6); [cyl((s.x(.2) + i * .1, k * .6, 1.5), (s.x(.35), k * .6, 1.9), .09, 'gun') for i in (0, 1) for k in S2]
@model('_adams', 133, plat='adams')
def adams():
    s = Ship(133, 14.3, [(0, 4.6), (.55, 5.4), (.8, 7), (1, 10)]); s.put(g.mk13, .1, .3, yaw=180); s.put(g.mk42, .245, 2.8, yaw=180); s.blk(.21, .29, .5, 0, 2.8, i=.3); s.blk(.29, .72, .7, 0, 3.2, i=.3); s.funnel(.365, .42, .46, 3, 13); s.funnel(.525, .58, .46, 3, 13.6); s.put(g.sps40, .39, 16); s.pole(.39, 13, 16.4, .4); s.blk(.58, .72, .72, 3, 7, i=.4); s.bridge(.63, .715, .64, 6.8, 10.6, f=.9); s.pole(.6, 7, 25, .55, yards=((15, 4.2), (20, 3.2))); s.put(g.sps49, .6, 21, k=.7); s.put(g.spg60, .325, 3.4, yaw=180, k=.8); s.put(g.spg60, .455, 3.4, yaw=180, k=.8); s.blk(.755, .79, .5, 0, 1.6); s.put(g.mk42, .845, .2); s.boats(.48, 3.4, .4, 7, 'navyd')
@model('komar-class', 27, plat='komar')
def komar():
    s = Ship(27, 6.3, [(0, 1.4), (.6, 1.8), (1, 3.1)], keel=.5); s.blk(.42, .68, .5, 0, 1.5, i=.3, f=.8, b=.3); s.bridge(.48, .62, .4, 1.4, 2.9, f=.6, i=.25); s.pole(.46, 1.4, 6.6, .16, yards=((5, 1.1),)); s.put(g.nav_radar, .46, 5.2, k=.6); s.put(g.oerlikon35, .8, .1, k=.6)
    for k in S2:
        with at(s.x(.25), k * 1.95, s.z(.25) + 1.0, yaw=k * 4, pitch=11, s=.9): g.styx_box()
@model('p-4-class', 19.1, plat='p4')
def p4():
    s = Ship(19.1, 3.6, [(0, .9), (.6, 1.4), (1, 2.0)], keel=.35); s.blk(.40, .62, .56, 0, 1.0, i=.2, f=.8); box(s.x(.58), 0, 2.6, .3, 1.7, .5, 'glass'); s.pole(.44, 1, 4.6, .09, yards=((3.6, .7),)); s.put(g.oerlikon35, .25, .1, yaw=180, k=.5); [cyl((s.x(.34), k * 1.35, 1.75), (s.x(.68), k * 1.45, 1.95), .26, 'navyd') for k in S2]
@model('_t43', 58, plat='t43')
def t43():
    s = Ship(58, 8.4, [(0, 2.4), (.5, 2.6), (.52, 4.4), (1, 6)]); s.put(g.crane, .05, .1, k=.45); s.blk(.30, .515, .66, 0, 4.4, i=.2); s.blk(.51, .74, .66, 0, 2.6, i=.2); s.funnel(.43, .5, .42, 4.0, 8.8); s.bridge(.58, .70, .56, 2.4, 6.6, f=.6); s.pole(.56, 3, 14, .35, yards=((10, 2.4),)); s.put(g.nav_radar, .56, 12); s.put(g.oerlikon35, .83, .1, k=.9); s.put(g.oerlikon35, .24, .1, yaw=180, k=.9); s.boats(.38, 1, .36, 4.5, 'navyd'); box(s.x(.12), 0, 2.9, 3, 3.6, 1, 'gun')
@model('auk-class', 67.4, plat='auk')
def auk():
    s = Ship(67.4, 9.8, [(0, 2.8), (.58, 3.0), (.59, 5.0), (.8, 5.6), (1, 7.2)], fine=.5); s.ports(.12, .9, step=3.4); s.blk(.34, .60, .62, 0, 2.5, i=.25); s.blk(.595, .72, .72, 0, 2.5, i=.3); s.bridge(.60, .70, .56, 2.3, 4.9, f=.5, i=.3); s.funnel(.42, .485, .36, 2.3, 7.4); s.pole(.565, 2.4, 16.5, .3, yards=((11, 2.6), (13.4, 1.8))); s.put(g.nav_radar, .565, 14.5); s.put(g.three_in, .83, .1); s.put(g.three_in, .275, 2.0, yaw=180); s.blk(.24, .31, .4, 0, 2.0)
    [s.put(g.bofors40, .36, 2.5, y=k * 2.4, yaw=k * 60, k=.75) for k in S2]; [s.put(g.oerlikon, u, h, y=k * y, yaw=k * 70) for u, h, y in ((.52, 2.5, 2.6), (.67, 2.4, 3.6), (.2, .1, 3.4)) for k in S2]; s.boats(.47, 2.8, .4, 4.6, 'navyd'); [cyl((s.x(.02 + i * .016), k * 2.6, 3.4), (s.x(.02 + i * .016), k * 3.5, 3.4), .42, 'gun', n=10) for i in range(6) for k in S2]; s.put(g.crane, .07, .1, k=.4)
@model('pc-461-class', 52.7, plat='pc461')
def pc461():
    s = Ship(52.7, 7, [(0, 2.0), (.45, 2.3), (.8, 3.4), (1, 5.0)], fine=.45, keel=1.0); s.ports(.12, .9, step=3.2); s.blk(.34, .64, .5, 0, 1.6, i=.2); s.blk(.52, .64, .62, 0, 2.3, i=.25); s.bridge(.54, .63, .46, 2.2, 4.3, f=.4, i=.2); s.funnel(.425, .465, .26, 1.5, 4.4); s.pole(.515, 2, 12.5, .22, yards=((8.6, 1.8), (10.4, 1.2))); s.put(g.nav_radar, .515, 11, k=.8); s.put(g.three_in, .80, .1, k=.95); s.put(g.bofors40, .27, .5, yaw=180, k=.8); s.blk(.24, .30, .4, 0, .5)
    [s.put(g.oerlikon, u, h, y=k * y, yaw=k * 65, k=.9) for u, h, y in ((.49, 1.6, 1.5), (.60, 2.3, 2.0)) for k in S2]; [cyl((s.x(.02 + i * .018), k * 1.7, 2.6), (s.x(.02 + i * .018), k * 2.5, 2.6), .36, 'gun', n=10) for i in range(5) for k in S2]; [s.put(g.mk32_tubes, .16, 0, y=k * 2.2, yaw=k * 90, k=.4) for k in S2]; s.boats(.38, 2.2, .28, 3.6, 'navyd')
@model('blackwood-class', 94.5, plat='blackwood')
def blackwood():
    s = Ship(94.5, 10.1, [(0, 3.4), (.22, 3.6), (.23, 5.8), (.75, 6.4), (1, 9.4)], **RN); s.ports(.24, .9); [s.put(g.limbo, u, .2, name='limbo') for u in (.09, .175)]; s.blk(.25, .53, .56, 0, 2.6, i=.3); s.funnel(.405, .465, .46, 2.4, 9.6); s.blk(.54, .71, .74, 0, 4.4, i=.4, f=.6); s.bridge(.58, .70, .66, 4.2, 7.4, f=1); s.lat(.535, 2.4, 15, 1.7, .6, bays=4); s.put(g.nav_radar, .535, 15.2); s.pole(.535, 15, 20, .25, yards=((17, 2.6),))
    s.put(g.bofors40, .80, .2, name='g40'); [s.put(g.bofors40, .32, 2.6, y=k * 1.9, yaw=k * 80, k=.85) for k in S2]; [s.put(g.tt4, .50, .2, y=k * 3.6, yaw=k * 40, k=.55) for k in S2]; s.boats(.365, 3.2, .4, 6, 'navyd'); s.blk(.23, .245, .5, 0, 2.4)
@model('ins-eilat', 110.5, plat='zclass')
def zclass():
    s = Ship(110.5, 10.9, [(0, 3.2), (.66, 3.8), (.67, 6.2), (.85, 7), (1, 9)], fine=.48); s.ports(.1, .92); s.put(g.single45, .085, .2, yaw=180, name='g45'); s.blk(.13, .24, .46, 0, 2.6, i=.2); s.put(g.single45, .165, 2.6, yaw=180, name='g45'); s.put(g.single45, .875, .2, name='g45'); s.blk(.755, .82, .5, 0, 2.6, i=.2); s.put(g.single45, .795, 2.6, name='g45')
    s.blk(.67, .76, .72, 0, 3, i=.2); s.bridge(.685, .755, .54, 2.8, 7.4, f=.6, i=.3); s.funnel(.545, .605, .42, .2, 10.4, b=1.4); s.lat(.64, .2, 19, 2.2, .7, bays=6); s.put(g.nav_radar, .64, 19.2, k=1.3); s.put(g.director, .70, 7.6); [s.put(g.tt4, u, .3, yaw=0) for u in (.37, .455)]; s.blk(.27, .32, .5, 0, 3.2, i=.2); s.put(g.bofors40, .295, 3.2, yaw=180); s.blk(.405, .425, .4, 0, 3.6); s.put(g.nav_radar, .415, 6); s.pole(.415, 3, 7, .3); [s.put(g.bofors40, .51, .3, y=k * 3.4, yaw=k * 70, k=.8) for k in S2]; s.boats(.60, 2.4, .46, 6, 'navyd')
@model('pns-khaibar', 115.5, plat='battle')
def battle():
    s = Ship(115.5, 12.2, [(0, 4), (.60, 4.6), (.61, 7), (.85, 8), (1, 10.4)], **RN); s.ports(.1, .92); s.put(g.mk6, .885, .2, name='g45'); s.blk(.755, .835, .56, 0, 2.6, i=.2); s.put(g.mk6, .80, 2.6, name='g45'); s.blk(.62, .76, .74, 0, 3.4, i=.3); s.bridge(.66, .75, .6, 3.2, 8.2, f=.8); s.funnel(.50, .57, .44, .2, 12, b=1.5); s.lat(.61, .3, 21, 2.4, .8, bays=6); s.put(g.sps40, .61, 21.2, k=.8); s.put(g.director, .685, 8.4)
    [s.put(g.tt4, u, .3, k=1, yaw=0) for u in (.36, .44)]; s.blk(.12, .32, .52, 0, 3, i=.3); s.blk(.21, .26, .44, 3, 5, i=.3); [s.put(g.bofors40, u, h, yaw=180) for u, h in ((.15, 3), (.235, 5))]; [s.put(g.bofors40, .285, 3, y=k * 2.4, yaw=k * 80) for k in S2]; s.pole(.32, 3, 13, .35, yards=((10, 2.4),)); s.put(g.limbo, .06, .2, name='squid', k=.8); s.boats(.55, 2.6, .45, 7, 'navyd')
@model('daphne-class', 57.75, plat='daphne', **SUB)
def daphne():
    boat(57.75, 2.9, m='subd', sail=(.46, .60, 4.0, 1.9), planes='hull', stern=.3, bow=.16, hump=1); sph(21.5, 0, 2.6, 1.0, 'gun', 1.3)
@model('_freighter', 130, plat='freighter')
def freighter():
    s = Ship(130, 18, [(0, 9), (.12, 9), (.13, 7), (.86, 7.4), (.87, 10), (1, 12)], m='ednavy', deck='wood', keel=2.4); s.ports(.02, .12); s.blk(.38, .56, .86, 0, 6.5, 'cream', i=.4); s.blk(.41, .55, .74, 6.4, 9.4, 'cream', i=.4); s.bridge(.47, .55, .8, 9.2, 12.6, m='cream', f=.6); s.funnel(.415, .465, .3, 9, 17, m='red'); s.blk(.02, .11, .7, 0, 3, 'cream', i=.3)
    for u in (.24, .70): s.pole(u, 0, 21, .55, 'cream'); [tube([(s.x(u), k * .8, s.z(u) + 2.6), (s.x(u) + d * 14, k * 4.5, s.z(u) + 14)], .28, 'cream') for k in S2 for d in S2]; s.blk(u - .015, u + .015, .5, 0, 2.6, 'cream')
    [s.blk(a, b, .5, 0, 1.6, 'army') for a, b in ((.15, .22), (.26, .35), (.59, .68), (.725, .83))]; s.boats(.44, 8, .44, 7, 'orange'); s.pole(.93, 0, 12, .35, 'cream')
@model('_mso', 44, plat='mso')
def mso():
    s = Ship(44, 8.4, [(0, 2.2), (.5, 2.5), (.52, 4.2), (1, 6)], keel=1.0); s.ports(.5, .9, step=3); s.blk(.36, .52, .6, 0, 3.9, i=.2); s.blk(.525, .68, .62, 0, 2.2, i=.2); s.bridge(.53, .66, .54, 2, 4.8, f=.5, i=.3); s.funnel(.42, .49, .34, 3.6, 8); s.pole(.525, 2, 13, .26, yards=((9.4, 2),)); s.put(g.nav_radar, .525, 11, k=.8); s.put(g.oerlikon35, .82, .1, k=.8); s.put(g.crane, .06, .1, k=.42); box(s.x(.16), 0, 2.9, 3.4, 4.4, 1.2, 'gun'); cyl((s.x(.25), -1.8, 3.3), (s.x(.25), 1.8, 3.3), .95, 'copper', n=20); s.boats(.40, 4.2, .3, 4, 'navyd')
@model('_gunboat55', 26, plat='gunboat55')
def gunboat55():
    s = Ship(26, 5.2, [(0, 1.3), (.6, 1.7), (1, 2.7)], keel=.5); s.blk(.40, .64, .52, 0, 1.4, i=.2, f=.5); s.bridge(.48, .62, .42, 1.3, 2.9, f=.4, i=.2); s.pole(.45, 1.3, 6.4, .14, yards=((4.8, 1),)); s.put(g.nav_radar, .45, 5.4, k=.5); s.put(g.bofors40, .78, .05, k=.72); s.put(g.bofors40, .24, .05, yaw=180, k=.72); [s.put(g.oerlikon, .36, .1, y=k * 1.6, yaw=k * 60, k=.7) for k in S2]; [cyl((s.x(.05 + i * .035), k * 1.4, 1.65), (s.x(.05 + i * .035), k * 2.0, 1.65), .3, 'gun', n=10) for i in range(3) for k in S2]

# ---------- cold-war and modern units of the later batches ----------
model('rothesay-class', 113)(rothesay)
@model('slava-class', 186.4, plat='slava')
def slava():
    s = Ship(186.4, 20.8, [(0, 6.6), (.13, 6.6), (.14, 7.4), (.62, 8.2), (.82, 10), (1, 13.6)]); s.ports(.1, .9); s.flight(.015, .12, .7); s.blk(.125, .20, .74, 0, 4.2, i=.4); s.put(g.dome3f, .18, 4.4)
    for u in (.265, .31): [s.put(lambda: (cyl((0, 0, 0), (0, 0, .5), 1.7, 'navyd', n=22), cyl((0, 0, .5), (0, 0, .7), .5, 'gun')), u, .1, y=k * 3.4) for k in S2]
    s.blk(.345, .40, .7, 0, 5.6, i=.4, f=.8); s.funnel(.41, .475, .56, 0, 14, b=1.6); s.blk(.425, .46, .4, 13, 17, i=1); s.lat(.44, 17, 23, 1.6, .8, bays=2); s.put(g.sps49, .44, 24)
    s.blk(.49, .74, .56, 0, 6.6, i=.4, f=.8); s.bridge(.655, .735, .6, 6.4, 12.4, f=1.6, i=1); s.blk(.585, .66, .5, 6, 21, i=2.6, f=3.4, b=3); s.pole(.625, 21, 34, .5, yards=((25, 4.4), (28.5, 3))); s.put(g.dome3d, .612, 22.4); s.put(g.dome_small, .70, 12.4); [s.put(g.dome_small, .53, 6.8, y=k * 3.6) for k in S2]; s.put(g.director, .385, 5.8, yaw=180)
    for k in S2:
        for i in range(4):
            for h in (0, 1):
                with at(s.x(.53 + i * .075), k * (6.6 + h * 1.5), s.z(.55 + i * .06) + 1.9 + h * 2.0, pitch=10, yaw=k * 1): cyl((-6.2, 0, 0), (6.2, 0, 0), 1.35, 'navyd', n=22); cyl((6.2, 0, 0), (6.6, 0, 0), 1.45, 'gun', n=22); cyl((6.6, 0, 0), (6.64, 0, 0), 1.15, 'cream', n=20); [cyl((x, 0, 0), (x + .5, 0, 0), 1.46, 'navy', n=22) for x in (-6.2, -2, 2.2)]
        [s.put(g.ak630, u, h, y=k * 7.6, yaw=k * 60, k=.95) for u, h in ((.36, .3), (.40, .3))]
    s.put(g.ak130, .885, .2); [s.put(g.ak630, .80, 1.6, y=k * 3.6, yaw=k * 25, k=.95) for k in S2]; s.blk(.775, .82, .6, 0, 1.6, i=.3); s.boats(.375, 3.4, .43, 7, 'navyd'); s.put(g.limbo, .80, 1.6, k=.8)
@model('tarantul-class', 56.1, plat='tarantul')
def tarantul():
    s = Ship(56.1, 10.2, [(0, 3.0), (.55, 3.4), (.8, 4.4), (1, 6.4)], keel=.9); s.ports(.6, .9, step=3); s.blk(.20, .70, .56, 0, 2.5, i=.4); s.blk(.42, .66, .5, 2.3, 4.6, i=.3, f=.6); s.bridge(.54, .665, .56, 2.4, 6.8, f=1.2, i=.4); s.funnel(.29, .36, .3, 2.3, 4.6)
    s.put(g.band_stand, .60, 6.8, k=.72); s.lat(.475, 4.5, 13.6, 1.5, .7, bays=4); s.pole(.475, 13.6, 18, .16, yards=((15, 1.8),)); s.put(g.nav_radar, .475, 13.8, k=1.1); s.put(g.dome_small, .43, 4.7, k=.6)
    for k in S2:
        for h in (0, 1):
            with at(s.x(.44), k * 3.75, s.z(.44) + 1.15 + h * 1.4, yaw=k * 3, pitch=9): body([(-4.9, .5, .5), (-4.8, .66, .66), (4.7, .66, .66), (4.9, .5, .5)], 'navyd', 18); [cyl((x, 0, 0), (x + .22, 0, 0), .73, 'navy', n=18) for x in (-3.9, -1.3, 1.3, 3.9)]
        s.put(g.ak630, .155, 1.3, y=k * 2.2, yaw=180, k=.82)
    s.blk(.12, .20, .66, 0, 1.3, i=.2); s.put(g.ak176, .845, .1, k=.92); s.boats(.27, 3.2, .26, 3.8, 'orange')
@model('pohang-class', 88.3, plat='pohang')
def pohang():
    s = Ship(88.3, 10, [(0, 3.4), (.55, 3.8), (.8, 5.2), (1, 7.6)]); s.ports(.2, .88, step=4); s.blk(.24, .74, .66, 0, 2.7, i=.3); s.blk(.52, .74, .72, 2.4, 5, i=.3, f=.8); s.bridge(.60, .73, .66, 2.6, 8, f=1.2, i=.4); s.funnel(.375, .465, .46, 2.4, 9.4, b=1.8); s.lat(.555, 5, 17, 1.9, .7, bays=5); s.put(g.nav_radar, .555, 17.2, k=1.2); s.pole(.555, 17, 21, .2, yards=((18.6, 2.4),)); s.put(g.dome_small, .645, 8.1, k=.9)
    s.put(g.mk75, .845, .1, name='mk75'); s.put(g.mk75, .15, .1, yaw=180); s.blk(.755, .795, .5, 0, 1.6, i=.2); s.put(g.bofors40, .775, 1.6, k=.95); s.blk(.215, .255, .5, 0, 2.6, i=.2); s.put(g.bofors40, .235, 2.6, yaw=180, k=.95); [s.put(g.mk32_tubes, .32, .1, y=k * 3.8, yaw=k * 90, k=.8) for k in S2]; [s.put(lambda: g.canister_at(0, 0, .8, 4.6, .32, 'navy'), .29 + i * .02, 2.7, yaw=(-1) ** i * 90) for i in range(4)]; s.boats(.50, 3.2, .40, 5, 'orange'); [cyl((s.x(.03 + i * .02), k * 3.4, 4.0), (s.x(.03 + i * .02), k * 4.2, 4.0), .34, 'gun', n=10) for i in range(4) for k in S2]
@model('_endurance', 93, plat='endurance')
def endurance():
    s = Ship(93, 14, [(0, 6.4), (.3, 6.4), (.31, 4.8), (.72, 5.0), (.73, 7.2), (1, 9.4)], m='red', deck='rndeck', belt='red'); s.ports(.05, .28); s.ports(.74, .92); s.flight(.03, .17, .8); s.blk(.18, .285, .78, 0, 5.4, 'red', i=.3); s.blk(.29, .46, .74, 0, 7.4, 'cream', i=.4); s.bridge(.36, .455, .84, 7.2, 10.6, f=.8, m='cream'); s.funnel(.29, .345, .36, 7, 13.6, m='yellow'); s.pole(.39, 10, 22, .4, 'cream', yards=((15, 3), (18, 2))); s.put(g.nav_radar, .39, 19)
    s.pole(.62, 0, 16, .4, 'cream'); [tube([(s.x(.62), k * .6, s.z(.62) + 2), (s.x(.52), k * 3.4, s.z(.62) + 11)], .24, 'cream') for k in S2]; s.blk(.54, .69, .56, 0, 1.4, 'army'); s.boats(.40, 5.4, .42, 7, 'orange'); s.put(g.oerlikon, .80, .2, k=1.1)
@model('balao-class', 93.6, plat='balao', **SUB)
def balao():
    L = 93.6; X = lambda u: (u - .5) * L; m = 'subd'
    body([(X(0), .2, .4, .5), (X(.05), 1.0, 1.1, .1), (X(.14), 2.3, 1.9, -.4), (X(.28), 3.6, 2.4, -.8), (X(.45), 4.1, 2.6, -.9), (X(.66), 4.0, 2.6, -.9), (X(.82), 2.9, 2.4, -.6), (X(.93), 1.5, 2.1, 0), (X(.985), .55, 1.6, .6), (X(1), .15, 1.0, 1.1)], m, 30)
    s = Ship(L, 5.6, [(0, 1.7), (.5, 2.1), (.85, 2.6), (1, 3.4)], m=m, deck='sub', belt=m, transom=.35, fine=.6, keel=.6); z = 2.1
    rings('sub', [[(X(.47) + (X(.60) - X(.47)) * t, y * 2.6, h) for t, y in ((0, 0), (.12, .4), (.4, .5), (.8, .42), (1, 0), (.8, -.42), (.4, -.5), (.12, -.4))] for h in (z - .3, z + 4.6)]); box(X(.585), 0, z + 4.0, 1.4, 1.7, .5, 'glass'); [cyl((X(u), 0, z + 4), (X(u), 0, z + h), r, 'gun', n=10) for u, h, r in ((.555, 9.4, .3), (.54, 8.4, .26), (.523, 7.2, .42), (.505, 6.2, .3))]
    wings((X(.885) + 1.2, X(.885) - 1.4, 1.2, 1.3, .3), (X(.885) + .4, X(.885) - 1.2, 4.4, 1.3, .16), m); wings((X(.075) + 1.2, X(.075) - 1.0, .4, -.3, .3), (X(.075) + .4, X(.075) - .9, 3.5, -.3, .16), m); fin((X(.03) + .9, X(.03) - 1.0, 0, -2.4, .3), (X(.03) + .7, X(.03) - .9, 0, .6, .24), m)
    for k in S2: cyl((X(.16), k * 1.5, -1.5), (X(.055), k * 1.5, -1.6), .16, 'gun', n=8); [box(X(.052), k * 1.5, -1.6, .2, .4 if q else 2.0, 2.0 if q else .4, 'brass') for q in (0, 1)]; [box(X(.3 + i * .045), k * 2.75, 1.4, 1.5, .1, .28, 'black') for i in range(12) if not .44 < .3 + i * .045 < .46]
    body([(X(.945) - .8, .1, .1, 3.2), (X(.945), .5, .45, 3.6), (X(.945) + .9, .1, .1, 3.2)], 'gun', 14); tube([(X(1) - 1, 0, 3.4), (X(.60), 0, z + 5), (X(.03), 0, 1.9)], .05, 'gun')
    mark('dc', X(.62), 3, 0)
@model('yono-class', 29, plat='yono', **SUB)
def yono():
    boat(29, 1.4, m='subd', sail=(.50, .66, 2.0, 1.25), planes='hull', stern=.26, bow=.14, hump=1); [cyl((2.5, k * 1.25, -.75), (11.5, k * 1.25, -.75), .29, 'gun', n=14) for k in S2]
@model('magura-v5', 5.5, plat='magura')
def magura():
    s = Ship(5.5, 1.5, [(0, .42), (.55, .48), (1, .72)], 'gun', 'black', keel=.12, transom=.92, fine=.35, rake=.08, belt='black'); L = 5.5
    rings('black', [[(-2.5, -.5, .4), (1.2, -.5, .46), (2.0, 0, .56), (1.2, .5, .46), (-2.5, .5, .4)], [(-2.3, -.32, .66), (.7, -.32, .74), (1.35, 0, .72), (.7, .32, .74), (-2.3, .32, .66)]])
    cyl((.35, 0, .7), (.35, 0, .98), .07, 'gun'); sph(.35, 0, 1.06, .13, 'gun'); cyl((.44, 0, 1.06), (.49, 0, 1.06), .08, 'glass', n=14); box(-1.5, 0, .7, .75, .42, .07, 'cream'); [tube([(-2.1, k * .22, .62), (-2.25, k * .24, 1.35)], .02, 'black') for k in S2]; box(-.5, 0, .72, .5, .3, .06, 'steel'); [cyl((-2.7, k * .28, .12), (-2.86, k * .28, .1), .11, 'steel', n=14) for k in S2]

# ---------- fourth batch: Paracels, Yeonpyeong, Cuba 1962, Red Sea, Indian Ocean ----------
@model('barnegat-class', 94.7, plat='barnegat')
def barnegat():
    s = Ship(94.7, 12.5, [(0, 3.6), (.26, 3.8), (.27, 6.0), (.75, 6.4), (1, 9.0)], fine=.5); s.ports(.06, .9); s.ports(.3, .9, h=-3.9); s.blk(.27, .72, .66, 0, 2.6, i=.3); s.blk(.52, .72, .74, 2.4, 5.0, i=.3); s.bridge(.58, .71, .62, 4.8, 8.2, f=.8, i=.4); s.funnel(.42, .485, .4, 2.4, 9.8, b=1.2)
    s.lat(.56, 5, 18, 1.9, .6, bays=5); s.put(g.sps40, .56, 18.2, k=.75); s.pole(.56, 18, 23, .22, yards=((16, 3.4), (20.6, 2.2))); s.put(g.director, .655, 8.2, k=.75); s.put(g.five_in, .83, .2, k=1.05); s.blk(.755, .785, .5, 0, 1.4); s.put(g.crane, .16, .1, k=.7); s.pole(.36, 2.5, 13, .3, yards=((10, 2.4),))
    [s.put(g.bofors40, .32, 2.6, y=k * 2.6, yaw=k * 80) for k in S2]; [s.put(g.oerlikon, u, h, y=y * k, yaw=k * 70) for u, h, y in ((.50, 2.6, 3.4), (.735, .1, 3.4)) for k in S2]; s.boats(.46, 4.0, .42, 6.4, 'navyd'); s.blk(.05, .11, .4, 0, 1.0, 'wood')
@model('edsall-class', 93.3, plat='edsall')
def edsall():
    s = Ship(93.3, 11.1, [(0, 3.0), (.34, 3.2), (.6, 3.6), (.8, 4.8), (1, 7.2)], fine=.5); s.ports(.08, .92); s.blk(.26, .73, .74, 0, 2.5, i=.25); s.blk(.52, .70, .62, 2.3, 4.9, i=.3); s.bridge(.59, .69, .52, 4.7, 7.8, f=.6, i=.3); s.funnel(.43, .485, .4, 2.3, 9.4, b=1.2); s.blk(.28, .38, .5, 2.3, 4.6, i=.3)
    s.lat(.55, 4.8, 18, 1.7, .6, bays=5); s.put(g.sps40, .55, 18.2, k=.8); s.pole(.55, 18, 23, .2, yards=((15.5, 3), (20.5, 2))); s.lat(.335, 4.5, 14, 1.5, .7, bays=4); s.put(g.dish_big, .335, 14.4, k=.6)
    s.put(g.three_in, .80, .1, k=1.1); [box(s.x(.80) - 1.3, k * 1.6, s.z(.8) + 1.4, 3.4, .12, 1.9, 'navyd') for k in S2]; s.put(g.three_in, .13, .1, yaw=180, k=1.1); s.put(g.bofors40, .735, 2.5, k=.9); s.blk(.715, .755, .5, 0, 2.4); s.put(g.limbo, .765, .1, k=.6); [s.put(g.oerlikon, u, 2.5, y=k * 3.2, yaw=k * 75) for u in (.40, .505) for k in S2]; [cyl((s.x(.02 + i * .012), k * 3.4, 3.7), (s.x(.02 + i * .012), k * 4.3, 3.7), .4, 'gun', n=10) for i in range(6) for k in S2]; s.boats(.39, 2.9, .38, 5.4, 'navyd')
@model('admirable-class', 56.24, plat='admirable')
def admirable():
    s = Ship(56.24, 10.06, [(0, 2.5), (.40, 2.7), (.41, 4.6), (.8, 5.2), (1, 6.8)], fine=.48); s.ports(.42, .92, step=3.2); s.blk(.42, .70, .6, 0, 2.3, i=.25); s.bridge(.56, .685, .52, 2.1, 5.0, f=.5, i=.3); s.funnel(.455, .505, .24, 2, 5.6); s.pole(.555, 2.2, 14.6, .28, yards=((9.6, 2.4), (12, 1.6))); s.put(g.nav_radar, .555, 13); s.put(g.three_in, .82, .1)
    s.blk(.30, .40, .5, 0, 1.6); [s.put(g.bofors40, .345, 1.6, y=k * 1.7, yaw=k * 110, k=.75) for k in S2]; [s.put(g.oerlikon, .52, 2.3, y=k * 2.4, yaw=k * 70) for k in S2]; s.put(g.oerlikon, .71, 1.0); s.put(g.crane, .05, .1, k=.4); cyl((s.x(.20), -2, 3.6), (s.x(.20), 2, 3.6), 1.0, 'copper', n=20); s.boats(.44, 3.0, .38, 4.6, 'navyd'); [cyl((s.x(.02 + i * .02), k * 3.0, 3.1), (s.x(.02 + i * .02), k * 3.8, 3.1), .38, 'gun', n=10) for i in range(4) for k in S2]
@model('kronshtadt-class', 52.2, plat='kronshtadt')
def kronshtadt():
    s = Ship(52.2, 6.5, [(0, 1.9), (.5, 2.2), (.52, 3.4), (.82, 3.9), (1, 5.4)], fine=.48, keel=1.0); s.ports(.1, .9, step=3); s.blk(.36, .66, .56, 0, 1.8, i=.2); s.blk(.52, .655, .62, 0, 2.2, i=.2); s.bridge(.55, .65, .5, 2.0, 4.4, f=.4, i=.2); s.funnel(.42, .47, .28, 1.6, 4.8); s.pole(.535, 2, 12.5, .22, yards=((8.6, 1.8), (10.6, 1.2))); s.put(g.nav_radar, .535, 10.8, k=.8)
    s.put(g.five_in, .80, .1, k=.62); s.put(g.bofors40, .29, .8, yaw=180, k=.7); s.blk(.26, .32, .42, 0, .8); s.put(g.bofors40, .175, .2, yaw=180, k=.7); [s.put(g.oerlikon, .50, 1.8, y=k * 1.4, yaw=k * 70, k=.85) for k in S2]; [cyl((s.x(.02 + i * .02), k * 1.5, 2.5), (s.x(.02 + i * .02), k * 2.3, 2.5), .36, 'gun', n=10) for i in range(5) for k in S2]; s.boats(.40, 2.4, .3, 3.8, 'navyd')
model('type-010', 58)(t43)
@model('type-037', 58.77, plat='hainan')
def hainan():
    s = Ship(58.77, 7.2, [(0, 2.0), (.55, 2.4), (.8, 3.4), (1, 5.2)], fine=.46, keel=1.0); s.ports(.5, .9, step=3); s.blk(.34, .70, .5, 0, 1.9, i=.25); s.bridge(.545, .68, .52, 1.8, 4.9, f=.8, i=.3); s.lat(.525, 1.8, 11.5, 1.2, .4, bays=5); s.pole(.525, 11, 14, .14, yards=((9, 1.6),)); s.put(g.nav_radar, .525, 11.6, k=.8); s.funnel(.40, .45, .26, 1.7, 3.7)
    s.put(g.bofors40, .82, .1, k=1.05); s.put(g.bofors40, .175, .1, yaw=180, k=1.05); s.put(g.ak230, .725, 1.1, k=.75); s.blk(.70, .75, .4, 0, 1.0); s.put(g.ak230, .305, 1.2, yaw=180, k=.75); s.blk(.28, .33, .4, 0, 1.1); [s.put(g.limbo, .91, .1, y=k * .9, k=.4) for k in S2]; [cyl((s.x(.02 + i * .02), k * 1.7, 2.6), (s.x(.02 + i * .02), k * 2.5, 2.6), .38, 'gun', n=10) for i in range(4) for k in S2]
@model('chamsuri-class', 37, plat='chamsuri')
def chamsuri():
    s = Ship(37, 6.9, [(0, 1.8), (.55, 2.2), (1, 3.9)], keel=.6); s.blk(.34, .70, .54, 0, 1.8, i=.3, f=.8, b=.3); s.bridge(.46, .66, .5, 1.7, 3.9, f=1.0, i=.35); s.lat(.44, 1.8, 9, .9, .35, bays=4); s.pole(.44, 9, 11, .1, yards=((7.6, 1.4),)); s.put(g.nav_radar, .44, 7.4, k=.7); s.put(g.dome_small, .53, 3.9, k=.4); s.put(g.bofors40, .83, .1, k=.85)
    s.blk(.22, .32, .5, 0, 1.0, i=.2); [s.put(lambda: (cyl((0, 0, 0), (0, 0, .7), .5, 'navyd'), blk(-.5, .5, .9, .6, 1.5, 'navy', f=.2, s=.1), [cyl((.3, a, 1.1 + c), (1.7, a, 1.35 + c), .06, 'gun') for a in (-.13, .13) for c in (-.12, .12)]), u, h, yaw=180) for u, h in ((.27, 1.0), (.10, .1))]; [s.put(g.oerlikon, .56, 1.8, y=k * 2.0, yaw=k * 60, k=.6) for k in S2]
@model('so-1-class', 42, plat='so1')
def so1():
    s = Ship(42, 6.1, [(0, 1.6), (.55, 1.9), (.8, 2.8), (1, 4.2)], fine=.46, keel=.8); s.ports(.5, .9, step=3); s.blk(.36, .66, .52, 0, 1.6, i=.2); s.bridge(.48, .635, .5, 1.5, 4.0, f=.5, i=.25); s.pole(.46, 1.6, 9.6, .2, yards=((7, 1.5),)); s.put(g.nav_radar, .46, 8.4, k=.7); s.put(g.five_in, .80, .1, k=.6); s.put(g.bofors40, .25, .1, yaw=180, k=.7); s.put(g.oerlikon35, .36, 1.6, yaw=180, k=.6); s.blk(.34, .38, .4, 0, 1.6)
    [s.put(g.limbo, .90, .1, y=k * .8, k=.36) for k in S2]; [cyl((s.x(.02 + i * .025), k * 1.4, 2.1), (s.x(.02 + i * .025), k * 2.1, 2.1), .34, 'gun', n=10) for i in range(4) for k in S2]
@model('fletcher-class', 114.8, plat='fletcher')
def fletcher():
    s = Ship(114.8, 12.0, [(0, 3.2), (.5, 3.8), (.75, 5.0), (1, 7.8)], fine=.48); s.ports(.08, .92); s.blk(.14, .70, .52, 0, 2.8, i=.3); s.blk(.57, .70, .62, 0, 5.2, i=.3); s.bridge(.61, .685, .52, 5.0, 8.6, f=.7, i=.3); [s.funnel(a, a + .05, .34, 2.6, 11.4, b=1.2) for a in (.36, .48)]
    s.pole(.575, 2.8, 24, .45, yards=((14, 3.6), (18.6, 2.8))); s.put(g.sps40, .575, 20.6, k=.9); s.put(g.director, .635, 8.6, k=.8); [s.put(g.five_in, u, h, yaw=y) for u, h, y in ((.86, .2, 0), (.755, 2.8, 0), (.175, 2.8, 180), (.075, .2, 180))]; s.blk(.725, .79, .46, 0, 2.7, i=.2)
    s.put(g.bofors40, .245, 5.0, yaw=180); s.blk(.22, .27, .4, 2.7, 5.0); s.put(g.tt4, .425, 2.9, k=.9); [s.put(g.bofors40, .545, 2.8, y=k * 2.8, yaw=k * 75, k=.85) for k in S2]; [s.put(g.mk32_tubes, .315, .2, y=k * 4, yaw=k * 80, k=.55) for k in S2]; [cyl((s.x(.012 + i * .011), k * 3.2, 4.0), (s.x(.012 + i * .011), k * 4.2, 4.0), .42, 'gun', n=10) for i in range(6) for k in S2]; [s.put(g.limbo, .725, .1, y=k * 3.4, k=.5) for k in S2]; s.boats(.395, 2.9, .43, 6.4, 'navyd')
@model('moudge-class', 95, plat='dena')
def dena():
    s = Ship(95, 11.1, [(0, 3.8), (.22, 3.8), (.23, 5.6), (.7, 5.8), (.85, 7), (1, 8.8)]); s.ports(.25, .86); s.flight(.02, .20); s.blk(.23, .72, .78, 0, 3.0, i=.3); [s.put(g.c802_box, .30, 3.1, y=k * 1.8, yaw=k * 32) for k in S2]; s.funnel(.38, .47, .5, 2.8, 9.4, b=1.8); s.blk(.52, .735, .84, 0, 5.2, i=.5, f=.8); s.bridge(.60, .73, .78, 5.0, 8.6, f=1.4, i=.7)
    s.blk(.535, .585, .4, 5, 12.5, i=.9, f=1, b=.8); s.pole(.56, 12.5, 21, .4, yards=((14.6, 3.6), (17.6, 2.8))); s.put(lambda: (cyl((0, 0, -.3), (0, 0, .6), .4, 'navyd'), box(.3, 0, 1.9, .35, 4.6, 2.8, 'navyd'), box(.5, 0, 1.9, .1, 4.2, 2.4, 'gun')), .56, 12.8); s.put(g.dome_small, .655, 8.6, k=.9); s.put(g.mk75, .86, .2, k=.95); s.put(g.bofors40, .755, 1.6); s.blk(.74, .785, .46, 0, 1.6, i=.2); s.put(g.mk13, .27, 3.0, yaw=180, k=.55); [s.put(g.oerlikon, .50, 3.1, y=k * 3.8, yaw=k * 80) for k in S2]; [s.put(g.mk32_tubes, .35, .1, y=k * 4.9, yaw=k * 80, k=.6) for k in S2]; s.boats(.435, 3.0, .46, 5.6, 'orange')
@model('foxtrot-class', 91.3, plat='foxtrot', **SUB)
def foxtrot():
    boat(91.3, 3.75, m='subd', sail=(.52, .66, 5.0, 2.2), planes='hull', stern=.3, bow=.14, hump=1); body([(38, .4, .8, 2.0), (41, 1.3, 1.5, 2.2), (44.4, 1.1, 1.2, 2.0), (45.6, .2, .3, 1.6)], 'subd', 16); box(4.8, 0, 7.6, 1.2, 1.9, 1.0, 'glass')
@model('los-angeles-class', 109.7, plat='los-angeles', **SUB)
def losangeles(): boat(109.7, 5.0, sail=(.665, .745, 5.0, 2.0), planes='sail', stern=.34, bow=.13)
@model('essex-class', 271, plat='essex')
def essex():
    L = 271; s = Ship(L, 30.8, [(0, 11), (1, 12.4)], keel=3, fine=.6); X = lambda u: (u - .5) * L; z = 16.6; s.blk(.02, .95, .92, 0, z - 11, i=-.4); s.ports(.05, .92, h=-3, step=7)
    plan([(X(.0), -15), (X(.10), -17), (X(.55), -20), (X(.80), -16), (X(.985), -10.5), (X(.985), 10.5), (X(.70), 16), (X(.52), 26), (X(.24), 25), (X(.10), 17), (X(.0), 15)], z, z + 1.6, 'flight'); d = z + 1.66
    line((X(.01), 1), (X(.98), 1), 1.0, d); line((X(.04), -2), (X(.62), 21), 1.0, d); line((X(.09), 10), (X(.55), 28 - 2), .8, d)
    with at(X(.62), -15.6, d): blk(-22, 20, 6.4, 0, 9, 'navy', f=2, b=1, s=.4); blk(-14, 14, 5.6, 8.6, 14, 'navy', f=2, b=1, s=.4); box(13, 0, 12.2, .6, 5.2, 1.4, 'glass'); blk(-10, 0, 5, 13.6, 24, 'navy', f=1, b=1, s=.8); blk(-9, -1, 3.8, 24, 26, 'black'); cyl((5, 0, 13), (5, 0, 40), .7, 'navyd', n=8); [cyl((5, -4, h), (5, 4, h), .3, 'navyd', n=6) for h in (28, 34)]
    with at(X(.62) + 5, -15.6, d + 30): g.sps40()
    for u, y, a in ((.70, 10, 170), (.76, 9, 170), (.82, 7, 175), (.88, -6, 180), (.30, -11, 20), (.36, -11, 20), (.42, -12, 20)):
        with at(X(u), y, d - .2, yaw=a, s=.95): body([(6, .2, .3, 1.8), (4.4, .9, 1.0, 1.9), (-1, .9, 1.0, 1.9), (-6, .3, .4, 2.2)], 'jet', 8); wings((1.6, -1.0, .8, 2.7, .4), (.8, -.8, 4.6, 2.9, .3), 'jet'); [cyl((3.2, k * 2.7, 2.3), (-1, k * 2.7, 2.3), .5, 'jetd', n=8) for k in S2]; fin((-4.6, -6, 0, 2.2, .3), (-5.4, -6.2, 0, 5.0, .2), 'jet')
    [s.put(g.five_in, u, 3.0, y=k * 15.6, yaw=k * 70, k=1.2) for u in (.16, .86) for k in S2]
@model('_bulker', 190, plat='bulker')
def bulker():
    s = Ship(190, 30, [(0, 9.6), (.84, 9.8), (.93, 11), (.94, 13), (1, 14.4)], m='red', deck='red', keel=3.4, fine=.72, transom=.94); s.blk(.02, .125, .84, 0, 5, 'cream', i=.4); s.blk(.035, .12, .72, 4.8, 14, 'cream', i=.4); s.bridge(.05, .12, .80, 13.6, 18, m='cream', f=.8); s.funnel(.03, .06, .26, 13, 23, m='ednavy'); s.pole(.09, 18, 27, .4, 'cream', yards=((23, 4),))
    for i in range(5):
        u = .155 + i * .152; s.blk(u, u + .115, .62, 0, 2.6, 'army', i=.3)
        if i < 4: v = u + .132; s.pole(v, 0, 16, 1.1, 'cream'); tube([(s.x(v), 0, s.z(v) + 15), (s.x(v) - 20, 0, s.z(v) + 10)], .6, 'cream')
    s.pole(.965, 0, 12, .4, 'cream'); s.boats(.03, 6, .42, 7, 'orange')
@model('_tarangini', 54, plat='tarangini')
def tarangini():
    s = Ship(46, 8.5, [(0, 3.4), (.5, 3.0), (.8, 3.6), (1, 5.0)], m='white', deck='wood', keel=1.6, fine=.45); s.ports(.1, .9, h=-1.2, step=3); s.blk(.18, .34, .5, 0, 1.8, 'white', i=.2); s.blk(.52, .62, .4, 0, 1.6, 'white', i=.2); tube([(s.x(.97), 0, 4.8), (27.6, 0, 7.8)], .22, 'wood')
    for u, h in ((.78, 32), (.50, 34), (.22, 29)):
        x = s.x(u); cyl((x, 0, 3), (x, 0, h), .34, 'wood', .16, n=8)
        if u > .3:
            for z0, z1, w in ((8, 14.4, 7.6), (15, 20.8, 6.6), (21.4, 26, 5.4), (26.6, h - 1.2, 4)): cyl((x + .5, -w, z1), (x + .5, w, z1), .16, 'wood', n=6); rings('cream', [[(x + .5 + b, y, z) for y in (-w * k, w * k)] + [(x + .36 + b, y, z) for y in (w * k, -w * k)] for z, k, b in ((z0, 1.08, .2), ((z0 + z1) / 2, 1.05, 1.5), (z1, 1, .1))])
        else: prism([(x - .3, 7), (x - 11, 7.6), (x - 8.4, 20), (x - .3, 18)], -.08, .08, 'cream'); prism([(x - .3, 18.8), (x - 7.6, 20.6), (x - .3, 28)], -.08, .08, 'cream')
    for a, b, c in (((27.2, 7.8), (s.x(.80), 27), (s.x(.86), 8.4)), ((24, 6.8), (s.x(.80), 19), (s.x(.84), 7))): prism([a, b, c], -.07, .07, 'cream')
    for a, b, c in (((s.x(.76), 26), (s.x(.52), 10), (s.x(.70), 11)), ((s.x(.48), 27), (s.x(.25), 9), (s.x(.42), 11))): prism([a, b, c], -.07, .07, 'cream')

# ---------- fifth batch ----------
@model('type-209', 55.9, plat='type209', **SUB)
def type209(): boat(55.9, 3.1, m='subd', sail=(.50, .645, 4.0, 1.9), planes='hull', stern=.36, bow=.16, hump=1)
@model('kilo-class', 73.8, plat='kilo', **SUB)
def kilo():
    boat(73.8, 4.95, m='subd', sail=(.47, .70, 4.6, 2.4), planes='hull', stern=.38, bow=.2, hump=1); box(11.6, 0, 8.7, 1.0, 2.0, .9, 'glass')
@model('ohio-class', 170.7, plat='ohio', **SUB)
def ohio():
    boat(170.7, 6.4, sail=(.755, .81, 6.4, 2.2), planes='sail', stern=.24, bow=.1); X = lambda u: (u - .5) * 170.7; body([(X(.30), .3, .3, 5.6), (X(.34), 3.6, 2.0, 5.2), (X(.73), 3.6, 2.0, 5.2), (X(.752), .3, .3, 5.6)], 'sub', 20); [cyl((X(.36) + i * 5.3, s * 1.7, 6.6), (X(.36) + i * 5.3, s * 1.7, 7.35), 1.25, 'subd', n=16) for i in range(12) for s in S2]
@model('kaman-class', 47, plat='kaman')
def kaman():
    s = Ship(47, 7, [(0, 1.9), (.6, 2.3), (1, 4.0)], keel=.6); s.blk(.46, .74, .62, 0, 2.0, i=.3, f=1.0, b=.3); s.bridge(.55, .71, .52, 1.9, 3.8, f=.9, i=.3); s.lat(.54, 2, 9.0, .9, .3, bays=4); s.pole(.54, 8.8, 11.6, .12, yards=((8, 1.6),)); s.put(g.nav_radar, .54, 9.2, k=.7); s.put(g.dome_small, .59, 3.7, k=.5); s.put(g.mk75, .865, .1, k=.85, name='gun'); s.put(g.bofors40, .07, .1, yaw=180, k=.62); s.blk(.36, .47, .4, 0, .9, i=.2)
    for u, y in ((.2, 1), (.31, -1)): s.put(g.harpoon_quad, u, .1, yaw=y * 60, k=.72, name='harpoon')
@model('_p6', 25.4, plat='p6')
def p6():
    s = Ship(25.4, 6.24, [(0, 1.3), (.6, 1.8), (1, 3.0)], keel=.45); s.blk(.42, .66, .46, 0, 1.4, i=.25, f=.8); s.bridge(.48, .6, .38, 1.3, 2.7, f=.6, i=.2); s.pole(.45, 1.4, 6.4, .14, yards=((4.8, 1.0),)); s.put(g.nav_radar, .45, 4.8, k=.55); s.put(g.oerlikon35, .78, .1, k=.85); s.put(g.oerlikon35, .2, .1, yaw=180, k=.85); [cyl((s.x(.36), k * 2.35, 2.35), (s.x(.68), k * 2.5, 2.75), .36, 'navyd') for k in S2]
@model('admiral-grigorovich-class', 124.8, plat='grigorovich')
def grigorovich():
    s = Ship(124.8, 15.2, [(0, 5.6), (.6, 5.9), (.82, 7.6), (1, 10.6)]); s.ports(.25, .88); s.flight(.015, .14); s.blk(.15, .26, .84, 0, 5.8, i=.6, b=.3); s.blk(.147, .152, .42, .3, 4.8, 'gun'); s.blk(.25, .52, .74, 0, 3.8, i=.6); s.funnel(.36, .43, .46, 3.6, 9.6, b=1.6); s.blk(.33, .45, .5, 3.6, 6.4, i=.6)
    s.blk(.50, .73, .9, 0, 5.6, i=1.0, f=1.4, b=.6); s.bridge(.585, .715, .74, 5.4, 9.0, f=1.8, i=.9); s.tower(.545, .615, .42, 5, 17.0, f=2.0, b=1.2, i=1.6); s.pole(.575, 17, 23, .35, yards=((18.4, 3.0),)); s.put(g.sps49, .575, 17.6, k=.75); s.tower(.455, .50, .3, 3.6, 11.4, f=1.0, b=1.0, i=1.0); s.put(g.dome_small, .478, 11.4, k=.9); s.put(g.dome_small, .66, 8.8, k=.9); [s.put(g.stir, .52, 5.6, y=k * 3.6, k=.7) for k in S2]
    s.vls(.735, .765, .42, 1.0); s.vls(.775, .81, .46, .5); s.put(g.ak176, .885, .2, k=1.15, name='gun'); s.put(g.limbo, .83, .4, k=.9); [s.put(g.ak630, .235, 5.8, y=k * 4.2, yaw=180 - k * 40, k=.95) for k in S2]; [s.put(g.mk32_tubes, .31, 3.8, y=k * 5.0, yaw=k * 80, k=.9) for k in S2]; s.boats(.40, 4.4, .42, 7, 'orange')
@model('ropucha-class', 112.5, plat='ropucha')
def ropucha():
    s = Ship(112.5, 15, [(0, 7.0), (.45, 7.2), (.8, 8.6), (.86, 10.2), (1, 11.6)], keel=1.2, fine=.72, rake=.03); s.ports(.06, .9, -2.6); s.blk(.09, .50, .86, 0, 3.4, i=.5); s.blk(.18, .48, .78, 3.2, 6.4, i=.5, f=.6); s.bridge(.36, .47, .84, 6.2, 9.6, f=1.0, i=.5); s.funnel(.215, .30, .56, 6.2, 11.0, b=1.4); s.lat(.395, 9.4, 20, 2.2, .8, bays=5); s.pole(.395, 20, 25, .25, yards=((21.4, 2.6),)); s.put(g.nav_radar, .395, 20.4, k=1.4); s.put(g.nav_radar, .44, 9.6)
    s.put(g.ak230, .515, 3.4, k=1.5, name='gun'); s.blk(.50, .53, .42, 0, 3.4, i=.4); s.put(g.ak230, .13, 3.6, yaw=180, k=1.5); s.boats(.33, 5.0, .47, 7.5, 'orange'); [s.blk(.58 + i * .1, .655 + i * .1, .62, 0, .5, 'navyd') for i in range(3)]; s.put(g.crane, .56, .1, yaw=180, k=.8)
    [s.put(lambda: (cyl((0, 0, 0), (0, 0, 1.4), .5, 'navyd'), box(.2, 0, 2.2, 1.8, 2.4, 1.2, 'gun')), .88, .1, y=k * 3.4, k=.9) for k in S2]; [cyl((s.x(.965), k * 1.6, 11.2), (s.x(.965), k * 1.6, 13.4), .16, 'navyd') for k in S2]
@model('project-22160', 94, plat='bykov')
def bykov():
    s = Ship(94, 14, [(0, 4.6), (.2, 4.6), (.21, 5.8), (.7, 6.4), (1, 9.4)], fine=.5); s.flight(.015, .2); s.blk(.215, .50, .86, 0, 4.6, i=1.1, b=.3); s.blk(.212, .217, .46, .3, 4.0, 'gun'); s.blk(.48, .735, .9, 0, 4.8, i=1.2, f=2.0); s.bridge(.56, .71, .74, 4.6, 8.0, f=2.0, i=1.2); s.tower(.50, .60, .46, 7.0, 15.6, f=2.0, b=1.6, i=2.0); s.pole(.545, 15.4, 21, .3, yards=((17, 2.4),)); s.put(g.dome_small, .565, 15.6, k=.9); s.funnel(.36, .43, .44, 4.4, 7.4, b=1.2); s.put(g.dome_small, .655, 8.0, k=.8)
    s.put(g.ak176, .85, .1, k=1.05, name='gun'); [s.put(g.oerlikon, .47, 4.8, y=k * 4.4, yaw=k * 80) for k in S2]; s.boats(.30, 1.6, .46, 6.5, 'orange')
    with at(s.x(.11), 0, s.z(.1) + .1, yaw=180): box(0, 0, 1.0, 6.4, 2.6, 1.3, 'green'); [cyl((x, s_ * 1.1, .4), (x, s_ * 1.45, .4), .4, 'gun', n=14) for x in (-2.2, -1.1, 0, 1.1, 2.2) for s_ in S2]; box(-.3, 0, 2.6, 2.8, 2.3, 1.8, 'green'); box(1.4, 0, 3.0, .3, 1.5, 1.3, 'army'); box(-1.6, 0, 4.0, .4, 2.4, .8, 'army')
@model('_type21-decoy', 117)
def type21_decoy():
    """Frigate with its noise-making decoy streaming astern."""
    type21(); tube([(-57, 0, 4), (-64, 0, -3), (-82, 0, -9.4)], .22, 'gun'); body([(-79, .1, .1, -9.6), (-80, .7, .7, -9.8), (-84, .8, .8, -10), (-87, .3, .3, -10)], 'yellow', 16); [box(-86.6, 0, -10, 1.6, a, b, 'yellow') for a, b in ((2.6, .25), (.25, 2.6))]
