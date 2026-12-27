"""Electronic warfare, decoys, command systems and data links, lasers, launch modules, mines and
breaching gear. Metres; front is +X. Outlines follow public photographs only."""
import math, kit
from kit import *
from gear import S2, dish
from armor import truck, jacks
MODELS = {}
def model(ids, size, side='side', az=-42, el=16, roll=0, plat=None):
    def wrap(fn): MODELS[ids.split()[0]] = dict(fn=fn, ids=ids.split(), size=size, side=side, az=az, el=el, roll=roll, plat=(plat or '').split()); return fn
    return wrap

# ---------- small parts ----------
def mast(x, y, z0, h, r=.12, m='steel', secs=3):
    """Telescopic mast: sections narrowing upward."""
    for k in range(secs): cyl((x, y, z0 + h * k / secs), (x, y, z0 + h * (k + 1) / secs + .05), r * (1 - k * .22), m, n=12)
    [tube([(x, y, z0 + h * .6), (x + s * h * .35, y + t * h * .35, .05)], .012, 'gun', 4) for s, t in ((1, 1), (-1, 1), (1, -1), (-1, -1))]
def lp(x, y, z, w, m='steel', yaw=0, pitch=0, n=7):
    """Log-periodic antenna: a boom with elements that shrink toward the tip."""
    with at(x, y, z, yaw=yaw, pitch=pitch):
        cyl((0, 0, 0), (w * 1.2, 0, 0), .03, m, n=6)
        for k in range(n): e = w * (1 - k * .11); u = w * 1.2 * k / (n - 1); cyl((u, -e / 2, 0), (u, e / 2, 0), .018, m, n=4)
def whip(x, y, z, h, m='black', r=.025): cyl((x, y, z), (x, y, z + h), r, m, r * .4, n=6); cyl((x, y, z - .05), (x, y, z + .08), r * 3, 'gun', n=10)
def blade(x, y, z, h=.2, l=.16, m='gun', yaw=0):
    with at(x, y, z, yaw=yaw): prism([(-l / 2, 0), (l / 2, 0), (l * .1, h), (-l * .2, h)], -.012, .012, m)
def cabinet(x, y, z, l, w, h, m='navy', face='panel', yaw=0, rows=3):
    with at(x, y, z, yaw=yaw):
        box(0, 0, h / 2, l, w, h, m); box(l / 2 + .005, 0, h / 2, .01, w * .86, h * .9, face); [box(l / 2 + .015, 0, h * (.2 + .6 * k / max(1, rows - 1)), .01, w * .7, .02, 'gun') for k in range(rows)]
def tracked(G, L=6.4, W=2.85, H=1.7):
    """Light tracked carrier hull, low and boxy (MT-LB family)."""
    X = L / 2; prism([(-X, .55), (-X - .1, 1.0), (-X, H), (X - 2.0, H), (X - 1.4, H - .05), (X - .1, 1.0), (X, .85), (X - .5, .42), (-X + .3, .42)], -W / 2 + .45, W / 2 - .45, G)
    for s in S2: prism([(-X - .1, 1.05), (-X, H - .02), (X - 2.0, H - .02), (X - 1.5, H - .1), (X - .2, 1.05)], s * (W / 2 - .45), s * W / 2, G); belt(X - .5, -X + .35, .7, .58, .28, s * (W / 2 - .22), .38, [X - 1.15 - i * (L - 1.6) / 5 for i in range(6)], .3, G)
    [box(X - .9, s * .45, H - .02, .5, .5, .06, 'glass') for s in S2]
def wheels8(G, L=7.6, W=2.9):
    """Eight-wheeled armoured hull with a raised cabin."""
    X = L / 2; [tyre(x, s * (W / 2 - .2), .58, .58, .36, 'army') for x in (X - 1.2, X - 2.6, -X + 2.4, -X + 1.0) for s in S2]
    prism([(-X, .7), (-X, 1.8), (X - 1.6, 2.0), (X - .3, 1.55), (X, 1.0), (X - .4, .55), (-X + .3, .55)], -W / 2 + .1, W / 2 - .1, G)
def pod(l, r, m='white', rat=0, fins=0, flat=1.0, nose=.25, x=0, y=0, z=0, cm='gun'):
    """Store under a wing: rounded nose, straight body, tail cone; optional ram-air turbine."""
    with at(x, y, z):
        body([(l / 2, r * .15, r * .15 * flat), (l / 2 - l * nose * .4, r * .7, r * .7 * flat), (l / 2 - l * nose, r, r * flat), (-l * .3, r, r * flat), (-l / 2 + l * .06, r * .72, r * .72 * flat), (-l / 2, r * .3, r * .3 * flat)], m, 22)
        if rat: cyl((l / 2 + .02, 0, 0), (l / 2 + .14, 0, 0), r * .2, cm, n=12); [box(l / 2 + .1, 0, 0, .04, r * 1.9, r * .22, 'black') if k == 0 else box(l / 2 + .1, 0, 0, .04, r * .22, r * 1.9, 'black') for k in range(2)]
        if fins: cross(-l * .36, -l * .48, -l * .42, -l * .5, r * .7, r * .5, .03, m)
        box(l * .05, 0, r * flat + .06, l * .45, .08, .12, 'gun')
def wingslice(w=1.6, c=1.8, m='jet', t=.12, sweep=.3, y0=0):
    """A short chunk of wing to hang stores on."""
    wing((c / 2, -c / 2, y0, 0, t), (c / 2 - sweep, -c / 2 - sweep * .2, y0 + w, 0, t * .8), m)

# ---------- lasers ----------
def director(r, m='white', lens='glass', yoke='navy', h=1.3, w=None, extra=0):
    """Turret with the main beam aperture and small sensor windows."""
    w = w or r * 3.2; cyl((0, 0, 0), (0, 0, h * .55), r * 1.1, yoke, n=24); cyl((0, 0, h * .55), (0, 0, h * .62), r * 1.4, 'gun', n=24); [box(0, s * (w / 2 - .06), h * .62 + r * 1.1, r * 1.3, .12, r * 2.2, yoke) for s in S2]
    with at(0, 0, h * .62 + r * 1.3, pitch=10):
        cyl((-r * 1.3, 0, 0), (r * 1.1, 0, 0), r * 1.05, m, n=28); cyl((r * 1.1, 0, 0), (r * 1.2, 0, 0), r * .82, 'gun', n=28); cyl((r * 1.2, 0, 0), (r * 1.24, 0, 0), r * .7, lens, n=28)
        for k in range(extra): y = (k - (extra - 1) / 2) * r * .5; box(r * .7, y, r * 1.05, r * .5, r * .36, r * .3, m); box(r * .96, y, r * 1.05, .02, r * .26, r * .2, 'glass')
@model('laws', 3.2, az=-40, el=14)
def laws():
    box(0, 0, -.1, 3.0, 2.6, .2, 'deck'); box(-.6, 0, .55, 1.4, 1.6, 1.1, 'navy'); cyl((.4, 0, .1), (.4, 0, .8), .45, 'navyd', n=22)
    with at(.4, 0, .75): director(.42, 'cream', h=1.0, extra=0)
    with at(.4, 0, 2.05, pitch=10):
        for y, z, rr in ((-.36, .32, .12), (.0, .4, .12), (.36, .32, .12), (-.42, -.1, .1), (.42, -.1, .1), (0, -.3, .1)): cyl((.4, y, z), (.66, y, z), rr, 'cream', n=14); cyl((.66, y, z), (.68, y, z), rr * .8, 'glass', n=14)
@model('dragonfire', 3.4, az=-40, el=14)
def dragonfire():
    box(0, 0, -.1, 3.2, 2.8, .2, 'deck'); cyl((0, 0, 0), (0, 0, .5), 1.0, 'rn', n=26)
    with at(0, 0, .5): director(.5, 'rn', 'glass', 'rndeck', h=1.0, extra=2)
@model('iron-beam', 12, az=-40, el=16)
def ironbeam():
    G = 'sandd' if 'sandd' in kit.MAT else 'sand'; truck('sand', 11.5, [4.0, 2.6, -2.6, -4.0], W=2.55); box(-1.4, 0, 2.6, 7.0, 2.45, 2.4, G); [box(-1.4 + i * 1.1, -1.24, 2.6, .05, .03, 2.2, 'sand') for i in range(-3, 4)]; jacks([1.8, -4.6], 1.55, .1)
    with at(-3.2, 0, 3.8): director(.52, 'sand', h=1.1, extra=2)
@model('silent-hunter', 9, az=-42, el=16)
def silenthunter():
    G = 'green'; truck(G, 8.4, [2.7, -1.2, -2.6], W=2.5); box(-1.4, 0, 2.2, 4.6, 2.4, 1.6, G); box(-1.4, 0, 3.05, 4.4, 2.2, .1, 'army')
    with at(-2.2, 0, 3.1): director(.4, G, 'glass', 'army', h=.9, extra=2)
    cyl((-.2, .7, 3.1), (-.2, .7, 3.9), .06, 'steel'); sph(-.2, .7, 4.0, .16, 'gun')
@model('yal-1', 30, az=-50, el=12)
def yal1():
    """Nose of the 747 with the turret, upper deck hump and the laser modules in the aft fuselage."""
    G = 'white'; body([(15.5, .1, .1, 0), (14.6, 1.6, 1.6, -.1), (12.5, 2.9, 2.9, .1), (9.0, 3.2, 3.2, .2), (-14, 3.2, 3.2, .2)], G, 34)
    body([(12.0, .1, .1, 2.9), (10.2, 1.7, 1.2, 2.9), (6.0, 1.9, 1.3, 3.0), (-1.0, 1.9, 1.3, 3.0), (-3.0, .1, .1, 3.0)], G, 26); rings('glass', [[(10.9 + q * .5, s, 3.55 - q * .3) for s in (-1.0, 1.0)] + [(10.95 + q * .5, s, 3.55 - q * .3) for s in (1.0, -1.0)] for q in (0, 1)])
    sph(15.6, 0, .0, 1.1, 'jetd'); cyl((15.6, 0, 0), (16.6, 0, 0), .6, 'glass', n=24); [box(-4 - i * 2.2, -3.18, 1.2, 1.6, .06, 1.0, 'jet') for i in range(4)]; box(-4, -3.21, -.4, 8.8, .04, .3, 'red'); [box(8 - i * 1.1, -3.17, 1.6, .3, .05, .4, 'glass') for i in range(18)]
    wing((-2, -9, 0, -1.6, .6), (-10, -13.5, -14, -1.0, .3), G); cyl((-4.6, -6.5, -2.4), (-1.4, -6.5, -2.4), 1.1, 'jetd', n=22)

# ---------- command systems and consoles ----------
def console(kind='flat', m='navy', scr=2, sc='screen'):
    """One operator station facing +X (the operator sits at -X)."""
    if kind == 'crt':
        box(0, 0, .45, .8, .9, .9, m); cyl((.0, 0, .9), (.0, 0, .96), .36, 'gun', n=28); cyl((.0, 0, .95), (.0, 0, .97), .3, 'screen', n=28); box(.32, 0, 1.25, .25, .9, .6, m); [box(.45, -.3 + k * .2, 1.3, .02, .14, .1, 'cream') for k in range(4)]; box(-.38, 0, .9, .14, .8, .04, 'gun')
    else:
        prism([(-.45, 0), (-.45, .75), (-.15, .8), (.2, .8), (.4, 1.6), (.4, 0)], -.5 * scr * .62, .5 * scr * .62, m); [box(.27, (k - (scr - 1) / 2) * .62, 1.3, .03, .56, .42, sc) for k in range(scr)]
        with at(.0, 0, .82, pitch=-10): box(0, 0, 0, .34, scr * .55, .03, 'gun')
        cyl((-.95, 0, 0), (-.95, 0, .5), .04, 'steel'); box(-.95, 0, .5, .45, .45, .08, 'black'); box(-1.15, 0, .8, .08, .42, .5, 'black')
def room(n=3, kind='flat', m='navy', scr=2, wall=None, floor='deck', rows=1, gap=1.25, cab=0, sc='screen'):
    D = rows * 2.0; W = n * gap; box(0, 0, -.05, D + 1.6, W + 1.0, .1, floor)
    for r in range(rows):
        for k in range(n):
            with at(-r * 2.0 + .3, (k - (n - 1) / 2) * gap, 0): console(kind, m, scr, sc)
    if wall: box(1.6, 0, 1.4, .12, W * .9, 2.6, 'navyd'); [box(1.53, (k - (wall - 1) / 2) * W * .9 / wall, 1.6, .02, W * .9 / wall - .1, 1.5, 'screen') for k in range(wall)]
    for k in range(cab): cabinet(-D + .2, (k - (cab - 1) / 2) * .75, 0, .6, .7, 1.9, m, yaw=0)
C_ = dict(az=-40, el=26)
for i, a in (('ntds', dict(kind='crt', m='navy', n=3, cab=2)), ('adaws', dict(kind='crt', m='cream', n=3, cab=2)), ('caais', dict(kind='crt', m='rn', n=2, cab=2)), ('sadoc', dict(kind='crt', m='navy', n=3)), ('senit', dict(kind='crt', m='dlight', n=3, cab=1)),
             ('oyq-3', dict(kind='crt', m='dlight', n=2, cab=2)), ('oyq-5', dict(kind='crt', m='navy', n=3)), ('sewaco', dict(kind='crt', m='cream', n=3, cab=1)), ('oyq-9', dict(kind='flat', m='dlight', n=3, scr=2)), ('ssds', dict(kind='flat', m='navy', n=4, scr=3)),
             ('9lv', dict(kind='flat', m='dgrey', n=3, scr=2)), ('tacticos', dict(kind='flat', m='dlight', n=4, scr=3, sc='face'))):
    model(i, 6.4, **C_)(lambda a=a: room(**a))
@model('sage', 14, az=-36, el=24)
def sage():
    """Rows of valve cabinets behind an operator console with its round scope and light gun."""
    box(0, 0, -.05, 13, 9, .1, 'deck')
    for r in range(3):
        for k in range(9): cabinet(-4.5 + r * 2.2, -3.6 + k * .9, 0, .7, .85, 2.3, 'cream', 'gun', rows=5)
    with at(3.6, -1.6, 0): console('crt', 'cream'); cyl((.3, .4, 1.4), (.6, .7, 1.5), .03, 'gun'); tube([(.3, .4, 1.4), (.1, .6, .4)], .01, 'black')
    with at(3.6, 1.6, 0): console('crt', 'cream')
@model('jadge', 13, az=-36, el=24)
def jadge(): room(5, 'flat', 'dlight', 2, wall=3, rows=2, gap=1.5)
@model('cec', 4.2, az=-40, el=16)
def cec():
    """The flat octagonal antenna on the superstructure, with its processor cabinets."""
    blk(-1.2, .5, 3.6, 0, 3.2, 'navy', f=.4)
    with at(.35, 0, 2.0, pitch=18): rings('navyd', [[(x, 1.0 * a, 1.0 * b) for a, b in ((-1, -.42), (-.42, -1), (.42, -1), (1, -.42), (1, .42), (.42, 1), (-.42, 1), (-1, .42))] for x in (-.1, .06)]); [box(.08, -.7 + k * .35, 0, .02, .28, 1.6, 'face') for k in range(5)]
    cabinet(-1.0, -2.6, 0, .7, .8, 1.9, 'navy'); cabinet(-1.0, -3.5, 0, .7, .8, 1.9, 'navy')
@model('link-16', 1.1, az=-40, el=22)
def link16():
    """MIDS terminal: a shoebox-sized radio with its blade antennas."""
    box(0, 0, -.02, 1.0, .7, .04, 'jet'); box(-.1, 0, .1, .34, .2, .19, 'dgrey'); [box(.075, y, .12, .01, .03, .03, 'gun') for y in (-.06, 0, .06)]; [box(-.1 + x, 0, .2, .02, .2, .01, 'gun') for x in (-.12, -.06, 0, .06, .12)]
    blade(.3, -.2, 0); blade(.3, .2, 0); tube([(.08, -.05, .1), (.3, -.2, .02)], .008, 'black'); tube([(.08, .05, .1), (.3, .2, .02)], .008, 'black')
@model('link-11', 4.6, az=-40, el=14)
def link11():
    box(0, 0, -.05, 3.0, 2.0, .1, 'deck'); cabinet(-.6, 0, 0, .7, .8, 1.9, 'navy', rows=4); cabinet(-.6, .85, 0, .7, .8, 1.9, 'navy', rows=2); whip(.9, -.5, 0, 4.2, 'white', .06)
@model('link-22', 4.6, az=-40, el=14)
def link22(): box(0, 0, -.05, 3.0, 2.0, .1, 'deck'); cabinet(-.6, 0, 0, .7, .8, 1.9, 'dgrey', 'face', rows=4); whip(.9, -.5, 0, 4.2, 'white', .06); whip(.9, .5, 0, 2.2, 'black', .04)
@model('link-4', 3, az=-40, el=14)
def link4(): box(0, 0, -.05, 2.2, 1.6, .1, 'deck'); cabinet(-.4, 0, 0, .6, .7, 1.6, 'navy', rows=3); cyl((.6, .4, 0), (.6, .4, 2.2), .05, 'white', n=8); [cyl((.6, .4, 1.6 + k * .2), (.6 + .3, .4, 1.6 + k * .2), .015, 'white', n=4) for k in range(3)]
@model('madl', 6, az=-36, el=26)
def madl():
    """Upper fuselage of a stealth fighter with the flat data-link apertures."""
    body([(3.0, .9, .3, 0, 3), (-3.0, 1.0, .32, 0, 3)], 'stealth' if 'stealth' in kit.MAT else 'jetd', 18)
    for x, y in ((1.8, 0), (-.6, .55), (-.6, -.55), (-2.4, 0)): box(x, y, .33, .5, .34, .02, 'gaas'); box(x, y, .34, .44, .28, .01, 'jet')
@model('fbcb2', 1.2, az=-40, el=26)
def fbcb2():
    """Rugged computer clamped to a dashboard."""
    box(0, 0, .3, .8, 1.1, .6, 'army'); box(-.2, 0, .62, .3, .9, .04, 'black'); cyl((.1, .3, .6), (.1, .3, .9), .03, 'steel')
    with at(.1, .3, 1.0, pitch=-20, yaw=-15): box(0, 0, 0, .04, .34, .26, 'black'); box(.025, 0, 0, .01, .3, .21, 'screen')
    box(-.1, .25, .66, .2, .3, .03, 'gun')
@model('bft', 2.4, az=-40, el=26)
def bft():
    """Satellite dome on a vehicle roof and the commander's display below it."""
    box(0, 0, .9, 2.2, 2.1, .08, 'sand'); [box(0, s * 1.05, .45, 2.2, .06, .9, 'sand') for s in S2]; sph(-.4, .4, .95, .2, 'cream', .14); cyl((-.4, .4, .94), (-.4, .4, .97), .21, 'gun')
    with at(.5, 0, .55, pitch=-15): box(0, 0, 0, .05, .36, .26, 'black'); box(.03, 0, 0, .01, .3, .21, 'screen')

# ---------- decoys ----------
def tubemount(n, rows, r, l, el, m='navy', yaw_spread=0, base=.3, train=0, h=.5):
    cyl((0, 0, 0), (0, 0, base), r * n * .9 if train else r * 3, m, n=20)
    with at(0, 0, base + h * .4):
        for j in range(rows):
            for k in range(n):
                y = (k - (n - 1) / 2) * r * 2.25; a = (k - (n - 1) / 2) * yaw_spread
                with at(0, y, j * r * 2.25, yaw=a, pitch=-el + j * 0): cyl((-l * .2, 0, 0), (l * .8, 0, 0), r, m, n=14); cyl((l * .8, 0, 0), (l * .81, 0, 0), r * .8, 'black', n=12)
        box(0, 0, -.05, l * .4, n * r * 2.3, .12, 'gun')
@model('srboc', 1.8, az=-40, el=14)
def srboc():
    box(0, 0, -.05, 1.6, 1.4, .1, 'deck')
    for j, (el, n) in enumerate(((45, 3), (60, 3))):
        with at(-.05 + j * .2, 0, .1 + j * .32): [(cyl((0, y, 0), (.95 * math.cos(math.radians(el)), y, .95 * math.sin(math.radians(el))), .07, 'navy', n=14), cyl((.95 * math.cos(math.radians(el)), y, .95 * math.sin(math.radians(el))), (.96 * math.cos(math.radians(el)), y, .96 * math.sin(math.radians(el))), .06, 'black', n=12)) for y in (-.32, 0, .32)]
    blk(-.6, .3, 1.0, 0, .6, 'navy', f=.3)
@model('sea-gnat', 1.8, az=-40, el=14)
def seagnat():
    box(0, 0, -.05, 1.6, 1.6, .1, 'deck'); blk(-.5, .4, 1.3, 0, .45, 'rn', f=.2)
    for j in range(2):
        for k in range(3): y = (k - 1) * .36; e = 30 + j * 20; cyl((-.1 + j * .1, y, .45 + j * .28), (-.1 + j * .1 + .95 * math.cos(math.radians(e)), y, .45 + j * .28 + .95 * math.sin(math.radians(e))), .085, 'rn', n=14)
@model('mass', 2.2, az=-40, el=14)
def mass():
    """Trainable launcher with its fan of 32 tubes."""
    cyl((0, 0, 0), (0, 0, .55), .45, 'navy', n=24); box(0, 0, .75, .7, 1.1, .4, 'navy')
    with at(0, 0, 1.0):
        for k in range(8):
            for j in range(4):
                e = 15 + j * 18
                with at(0, 0, 0, yaw=-60 + k * 17, pitch=-e): cyl((.1, 0, 0), (.6, 0, 0), .065, 'navyd', n=12); cyl((.6, 0, 0), (.61, 0, 0), .055, 'black', n=10)
@model('kavach', 2.4, az=-40, el=14)
def kavach():
    cyl((0, 0, 0), (0, 0, .5), .5, 'navy', n=24); [box(0, s * .55, .9, .5, .14, .9, 'navy') for s in S2]
    with at(0, 0, 1.05, pitch=-35):
        for j in range(3):
            for k in range(4): cyl((-.5, (k - 1.5) * .22, (j - 1) * .22), (.8, (k - 1.5) * .22, (j - 1) * .22), .1, 'navyd', n=12)
@model('nulka', 3.4, az=-40, el=12)
def nulka():
    """Mk 53 launcher on deck, with one round hovering clear of the ship."""
    box(0, 0, -.05, 3.0, 2.2, .1, 'deck')
    with at(-.8, 0, 0, pitch=-30): [box(0, (k - 1.5) * .34, .5, .32, .3, 1.2, 'navy') for k in range(4)]
    with at(1.0, .2, 1.6, pitch=-8):
        cyl((0, 0, -.6), (0, 0, .6), .085, 'white', n=14); cyl((0, 0, .6), (0, 0, .8), .085, 'cream', .02, n=14); cyl((0, 0, -.7), (0, 0, -.6), .06, 'gun', n=12)
        for k in range(4):
            with at(0, 0, -.5, yaw=45 + k * 90): box(.12, 0, 0, .16, .01, .22, 'white')
        cyl((0, 0, -.72), (0, 0, -1.2), .05, 'orange', .14, n=12)
@model('dagaie', 2.4, az=-40, el=14)
def dagaie():
    """Trainable mount loaded with decoy 'suitcases'."""
    cyl((0, 0, 0), (0, 0, .5), .45, 'pale' if 'pale' in kit.MAT else 'navy', n=24); box(0, 0, .65, .8, 1.0, .3, 'navyd')
    with at(0, 0, .85, pitch=-30):
        for j in range(2):
            for k in range(5): box(.05, (k - 2) * .36, .25 + j * .4, .7, .3, .34, 'navy'); box(.41, (k - 2) * .36, .25 + j * .4, .02, .24, .26, 'cream')
@model('pk-10', 1.6, az=-40, el=14)
def pk10():
    box(0, 0, -.05, 1.4, 1.6, .1, 'deck'); blk(-.4, .2, 1.4, 0, .35, 'sov' if 'sov' in kit.MAT else 'navy', f=.1)
    for k in range(10): y = (k - 4.5) * .135; cyl((-.15, y, .35), (.35, y, .95), .055, 'navyd', n=12); cyl((.35, y, .95), (.36, y, .96), .045, 'black', n=10)
@model('pk-16', 1.8, az=-40, el=14)
def pk16():
    box(0, 0, -.05, 1.6, 1.6, .1, 'deck'); blk(-.5, .3, 1.2, 0, .4, 'sov' if 'sov' in kit.MAT else 'navy')
    with at(-.1, 0, .55, pitch=-40):
        for j in range(2):
            for k in range(8): cyl((-.4, (k - 3.5) * .11, j * .11), (.6, (k - 3.5) * .11, j * .11), .045, 'navyd', n=10)
        box(.1, 0, .05, .12, .95, .3, 'navyd')
@model('pk-2', 3, az=-40, el=14)
def pk2():
    cyl((0, 0, 0), (0, 0, .5), .55, 'sov' if 'sov' in kit.MAT else 'navy', n=24); box(0, 0, .8, .9, .8, .6, 'navyd')
    with at(0, 0, 1.0, pitch=-35): [cyl((-.6, y, 0), (1.5, y, 0), .1, 'navy', n=16) for y in (-.25, .25)]; [cyl((1.5, y, 0), (1.52, y, 0), .085, 'black', n=14) for y in (-.25, .25)]; box(.2, 0, -.15, 1.2, .3, .1, 'gun')
@model('nixie', 3.4, az=-46, el=16)
def nixie():
    box(0, 0, -.05, 2.4, 1.8, .1, 'deck'); cyl((-.6, -.5, .55), (-.6, .5, .55), .5, 'navy', n=26); cyl((-.6, -.4, .55), (-.6, .4, .55), .42, 'black', n=24); box(-.6, 0, .25, .9, 1.2, .5, 'navyd')
    tube([(-.3, 0, .9), (.6, 0, .4), (1.2, 0, -.3)], .02, 'black')
    with at(1.5, 0, -.45, pitch=8): cyl((-.35, 0, 0), (.3, 0, 0), .085, 'orange', n=16); cyl((.3, 0, 0), (.42, 0, 0), .085, 'black', .02, n=16); cross(-.25, -.35, -.32, -.38, .085, .08, .01, 'orange')
@model('moss', 6.4, az=-46, el=12)
def moss():
    """Submarine simulator: a torpedo-sized body that swims away making submarine noises."""
    body([(3.15, .05, .05), (3.0, .2, .2), (2.6, .27, .27), (-2.4, .27, .27), (-2.9, .14, .14)], 'orange', 24); [cyl((x, 0, 0), (x + .04, 0, 0), .275, 'gun', n=24) for x in (1.4, -.8)]; cross(-2.55, -2.9, -2.75, -2.95, .14, .16, .02, 'orange'); cyl((-2.95, 0, 0), (-3.05, 0, 0), .05, 'steel'); [box(-3.06, 0, 0, .02, .3 if k else .03, .03 if k else .3, 'gun') for k in range(2)]
@model('slq-49', 2.4, az=-42, el=18)
def slq49():
    """Inflatable radar decoy afloat next to its launch canister."""
    box(.0, 0, -.05, 2.4, 2.2, .04, 'sea1'); cyl((-.8, .6, .05), (-.8, .6, 1.2), .22, 'navy', n=16)
    with at(.4, -.2, .0):
        cyl((0, 0, -.1), (0, 0, .22), .5, 'orange', .45, n=26)
        for a in range(4):
            with at(0, 0, .9, yaw=a * 90): prism([(0, -.6), (.5, -.6), (0, .6)], -.008, .008, 'metal')
        cyl((0, 0, .22), (0, 0, 1.55), .02, 'steel')
@model('ale-47', .9, az=-40, el=30)
def ale47():
    """Dispenser let into the skin: a magazine of square cartridges."""
    box(0, 0, -.03, .9, .6, .06, 'jet'); box(0, 0, .0, .5, .32, .04, 'gun')
    for i in range(6):
        for j in range(5): box(-.2 + i * .08, -.13 + j * .065, .025, .06, .05, .02, 'black'); sph(-.2 + i * .08, -.13 + j * .065, .03, .018, 'copper')
@model('ale-50', 2.4, az=-46, el=14)
def ale50():
    """Launcher under the wing and the decoy flying on its tow line behind."""
    wingslice(1.0, 1.4, 'jet', .1); pod(.6, .06, 'gun', x=-.1, y=.5, z=-.12); tube([(-.4, .5, -.12), (-1.2, .5, -.25)], .005, 'black')
    with at(-1.45, .5, -.27): cyl((-.25, 0, 0), (.2, 0, 0), .03, 'dgrey', n=12); sph(.2, 0, 0, .03, 'dgrey'); cross(-.15, -.25, -.22, -.27, .03, .06, .006, 'dgrey')
@model('ale-55', 2.6, az=-46, el=14)
def ale55():
    wingslice(1.0, 1.4, 'jetd', .1); pod(.7, .07, 'dgrey', x=-.1, y=.5, z=-.13); tube([(-.45, .5, -.13), (-1.3, .5, -.3)], .004, 'cream')
    with at(-1.6, .5, -.32): cyl((-.3, 0, 0), (.22, 0, 0), .035, 'dgrey', n=12); sph(.22, 0, 0, .035, 'cream'); cross(-.2, -.3, -.26, -.32, .035, .07, .006, 'dgrey')
@model('mald', 2.9, az=-40, el=20)
def mald():
    body([(1.43, .05, .04, 0, 3), (1.2, .16, .1, 0, 3), (-1.2, .16, .14, 0, 3), (-1.43, .1, .1, 0, 3)], 'dgrey', 20); wings((.25, -.1, .14, .1, .03), (.15, -.15, 1.25, .1, .02), 'dgrey'); [fin((-1.0, -1.4, s * .14, .1, .02), (-1.15, -1.42, s * .4, .3, .015), 'dgrey') for s in S2]; box(-.6, 0, -.14, .4, .16, .05, 'jetd'); cyl((-1.43, 0, 0), (-1.46, 0, 0), .07, 'gun')
@model('adm-20', 3.9, az=-40, el=22)
def quail():
    """Delta-winged decoy built to look like a bomber on radar."""
    body([(1.95, .06, .06), (1.6, .25, .22), (.0, .34, .3), (-1.6, .3, .26), (-1.95, .2, .18)], 'metal', 22); wings((.6, -1.6, .3, -.05, .06), (-1.1, -1.75, 1.6, -.05, .03), 'metal'); [fin((-1.0, -1.85, s * .55, .25, .03), (-1.5, -1.9, s * .6, .95, .02), 'metal') for s in S2]; cyl((-1.95, 0, 0), (-2.0, 0, 0), .16, 'gun')
@model('tald', 2.4, az=-40, el=22)
def tald():
    body([(1.17, .06, .06, 0, 3), (.9, .2, .18, 0, 3), (-.9, .2, .18, 0, 3), (-1.17, .1, .1, 0, 3)], 'white', 18); wings((.2, -.15, .2, .18, .03), (-.1, -.3, 1.1, .2, .02), 'white'); cross(-.85, -1.15, -1.0, -1.17, .15, .25, .02, 'white'); box(.3, 0, .2, .5, .06, .04, 'gun')

# ---------- intercept and jamming ----------
@model('alq-99', 4.8, az=-44, el=14)
def alq99():
    wingslice(1.8, 2.4, 'navy', .16); box(.0, .9, -.3, 1.2, .1, .4, 'navy'); pod(4.7, .34, 'white', rat=1, x=0, y=.9, z=-.75)
    [box(-.6 + k * .9, .9 + s * .3, -.85, .5, .04, .3, 'cream') for k in range(2) for s in S2]
@model('alq-249', 4.8, az=-44, el=14)
def alq249():
    wingslice(1.8, 2.4, 'navy', .16); box(.0, .9, -.3, 1.2, .1, .4, 'navy')
    with at(0, .9, -.8): body([(2.35, .1, .1, 0, 3), (1.6, .38, .3, 0, 3), (-1.9, .4, .32, 0, 3), (-2.3, .2, .16, 0, 3)], 'dgrey', 20); [box(-.1, s * .4, 0, 2.4, .02, .44, 'faced') for s in S2]; cyl((2.35, 0, 0), (2.5, 0, 0), .07, 'gun'); [box(2.46, 0, 0, .03, .5 if k else .06, .06 if k else .5, 'black') for k in range(2)]
@model('alq-101', 4, az=-44, el=14)
def alq101(): wingslice(1.5, 2.0, 'jet', .14); box(0, .8, -.28, 1.0, .1, .4, 'jet'); pod(3.9, .2, 'cream', x=0, y=.8, z=-.6, flat=1.3); [box(x, .8, -.89, .35, .25, .06, 'gun') for x in (-1.2, 1.2)]
@model('alq-144', .8, az=-40, el=22)
def alq144():
    """IR jammer: a heated source turning inside a faceted glass lantern."""
    box(0, 0, -.02, .8, .7, .04, 'army'); cyl((0, 0, 0), (0, 0, .1), .2, 'gun', n=20)
    rings('glass', [[(.19 * math.cos(math.tau * k / 8), .19 * math.sin(math.tau * k / 8), z) for k in range(8)] for z in (.1, .42)]); cyl((0, 0, .12), (0, 0, .38), .09, 'hot' if 'hot' in kit.MAT else 'orange', n=12); cyl((0, 0, .42), (0, 0, .48), .21, 'gun', n=20)
@model('alq-172', 1.8, az=-40, el=22)
def alq172():
    box(0, 0, -.02, 1.8, 1.0, .04, 'jet'); [cabinet(-.5 + k * .5, 0, 0, .42, .5, .45, 'jetd', 'gun', rows=2) for k in range(3)]; [sph(x, .4, .03, .08, 'cream', .05) for x in (-.6, .6)]; [tube([(x, .1, .3), (x, .38, .05)], .01, 'black') for x in (-.5, .5)]
@model('khibiny', 3.4, az=-44, el=14)
def khibiny():
    """Wingtip pods of the Su-34, one each side."""
    wing((1.2, -1.0, 0, 0, .1), (.4, -1.4, 1.6, 0, .07), 'sov' if 'sov' in kit.MAT else 'dblue'); pod(3.3, .2, 'dblue', x=-.4, y=1.7, z=0); cyl((1.25, 1.7, 0), (1.35, 1.7, 0), .14, 'cream', .03); cyl((-2.05, 1.7, 0), (-2.15, 1.7, 0), .12, 'cream', .03)
def ewtruck(G, L=8.5, xs=(2.8, -1.4, -2.8), W=2.5, cab='nose', body_l=4.8, h=2.1): b = truck(G, L, list(xs), W, cab=cab); box(b - body_l / 2 - .1, 0, 1.4 + h / 2, body_l, W, h, G); [box(b - body_l / 2 - .1 + k, -W / 2 - .01, 1.4 + h * .5, .6, .03, h * .6, 'army') for k in (-1.2, 1.2)]; return b - body_l - .1, b - .1
@model('zhitel', 10, az=-44, el=14)
def zhitel():
    x0, x1 = ewtruck('green')
    for k, (x, y) in enumerate(((x0 + .5, -.9), (x0 + .5, .9), (x1 - .5, -.9), (x1 - .5, .9))): cyl((x, y, 3.5), (x, y, 6.6), .07, 'steel', n=10); lp(x - .3, y, 6.7, .7, 'steel', yaw=0, n=6)
@model('borisoglebsk', 7.6, az=-44, el=14)
def borisoglebsk():
    G = 'green'; tracked(G); box(-1.2, 0, 2.1, 2.6, 2.2, .7, G)
    for x, y, h in ((-2.2, -.8, 3.2), (-.4, .8, 2.6), (-2.6, .8, 2.0)): mast(x, y, 2.45, h, .07, 'steel', 3); lp(x - .3, y, 2.45 + h + .1, .45, 'steel', n=5)
@model('koral', 11, az=-44, el=14)
def koral():
    x0, x1 = ewtruck('green', 9.6, (3.2, -1.6, -3.0), body_l=5.6); cyl(((x0 + x1) / 2, 0, 3.5), ((x0 + x1) / 2, 0, 4.2), .5, 'army'); sph((x0 + x1) / 2, 0, 4.2, 1.45, 'cream', 1.2, half=True, n=30); cyl(((x0 + x1) / 2, 0, 4.15), ((x0 + x1) / 2, 0, 4.25), 1.5, 'gun', n=30)
@model('murmansk-bn', 11, az=-42, el=14)
def murmansk():
    x0, x1 = ewtruck('green', 10.0, (3.4, 1.9, -2.4, -3.8), W=2.55, body_l=6.0); jacks([x0 + .3, x1 - .3], 1.55, .1); cyl(((x0 + x1) / 2, 0, 3.5), ((x0 + x1) / 2, 0, 9.0), .16, 'steel', .08, n=12)
    for z in (5.5, 8.5): [tube([((x0 + x1) / 2, 0, z), ((x0 + x1) / 2 + s * 5.0, t * 4.0, .05)], .012, 'gun', 4) for s, t in ((1, 1), (-1, -1))]
    cyl(((x0 + x1) / 2, 0, 8.4), ((x0 + x1) / 2, 0, 9.6), .3, 'cream', n=8)
@model('leer-3', 10, az=-44, el=14)
def leer3():
    x0, x1 = ewtruck('green', 9.2, (3.0, -1.5, -2.9), body_l=5.0); cyl((x1 - .6, .8, 3.5), (x1 - .6, .8, 5.8), .06, 'steel', n=8); lp(x1 - .8, .8, 5.9, .5, 'steel', n=5)
    with at(x0 + 1.2, 0, 3.6, pitch=-12): box(1.2, 0, 0, 3.0, .3, .1, 'steel'); [box(x, 0, -.4, .08, .08, .8, 'steel') for x in (-.2, 2.4)]
    with at(x0 + 2.6, 0, 4.1, pitch=-12): body([(.45, .07, .07), (.2, .1, .1), (-.5, .06, .06)], 'dgrey', 14); wings((.05, -.15, .05, .06, .02), (.02, -.15, 1.55, .06, .015), 'dgrey'); fin((-.48, -.62, 0, .05, .015), (-.56, -.66, 0, .32, .01), 'dgrey'); cyl((.48, 0, 0), (.5, 0, 0), .02, 'gun'); box(.5, 0, 0, .01, .4, .03, 'black')
@model('spr-2', 8, az=-44, el=14)
def spr2():
    G = 'green'; wheels8(G); box(-.8, 0, 2.3, 3.6, 2.3, .7, G); [cyl((x, y, 2.6), (x, y, 4.6), .05, 'steel', n=8) for x, y in ((-2.4, -.8), (-2.4, .8), (.6, -.8))]; [lp(x - .25, y, 4.7, .4, 'steel', n=5) for x, y in ((-2.4, -.8), (-2.4, .8), (.6, -.8))]; [box(2.8, s * .5, 1.95, .4, .4, .05, 'glass') for s in S2]
@model('palantin', 10, az=-44, el=14)
def palantin():
    x0, x1 = ewtruck('green', 9.4, (3.0, 1.6, -2.4, -3.6), W=2.55, body_l=5.6); mast((x0 + x1) / 2, 0, 3.5, 4.5, .12, 'steel', 4)
    with at((x0 + x1) / 2, 0, 8.2): box(0, 0, 0, 1.2, 1.2, .6, 'cream'); [lp(.3, s * .7, .5, .6, 'steel', n=5) for s in S2]
@model('divnomorye', 12, az=-44, el=14)
def divnomorye():
    x0, x1 = ewtruck('green', 10.4, (3.6, 2.2, -2.4, -3.8), W=2.55, body_l=6.4); jacks([x0 + .4, x1 - .4], 1.6, .1)
    with at((x0 + x1) / 2, 0, 5.6, yaw=-18, pitch=8): box(-.2, 0, 0, .3, 5.4, 2.2, 'green'); [box(.0, -2.4 + i * .6, 0, .08, .08, 2.0, 'cream') for i in range(9)]; [cyl((.0, -2.5, z), (.0, 2.5, z), .03, 'steel', n=6) for z in (-.9, 0, .9)]
    cyl(((x0 + x1) / 2, 0, 3.5), ((x0 + x1) / 2, 0, 4.5), .3, 'army')
@model('buket-ew', 4.4, az=-40, el=22)
def buket():
    """Jammer pallet with its radome-covered antennas, as carried in a bomb bay."""
    box(0, 0, .1, 4.2, 1.4, .2, 'steel'); [cabinet(-1.6 + k * .8, 0, .2, .6, 1.1, .6, 'dblue', 'gun', rows=2) for k in range(4)]; [cyl((x, 0, -.0), (x, 0, -.35), .32, 'cream', .2, n=20) for x in (-1.2, .2, 1.4)]
@model('kolchuga', 10, az=-44, el=14)
def kolchuga():
    x0, x1 = ewtruck('green', 9.0, (3.0, -1.4, -2.8), body_l=4.8); cyl(((x0 + x1) / 2, 0, 3.5), ((x0 + x1) / 2, 0, 5.8), .14, 'steel')
    with at((x0 + x1) / 2, 0, 6.4): cyl((0, 0, -.3), (0, 0, 1.2), .7, 'cream', .55, n=6); [box(.7 * math.cos(a), .7 * math.sin(a), .45, .06, .9, 1.2, 'faced') for a in (math.radians(k * 60) for k in range(6))]
@model('vera', 10, az=-44, el=14)
def vera():
    x0, x1 = ewtruck('dsand' if 'dsand' in kit.MAT else 'sand', 9.0, (3.0, -1.4, -2.8), body_l=4.8); mast((x0 + x1) / 2, 0, 3.5, 5.0, .14, 'steel', 4)
    with at((x0 + x1) / 2, 0, 8.6): cyl((0, 0, 0), (0, 0, .8), .55, 'cream', n=8); [box(.56 * math.cos(math.radians(a)), .56 * math.sin(math.radians(a)), .4, .04, .45, .6, 'faced') for a in (45, 135, 225, 315)]
@model('tamara', 10, az=-44, el=14)
def tamara():
    x0, x1 = ewtruck('green', 9.0, (3.0, -1.4, -2.8), body_l=4.8); mast((x0 + x1) / 2, 0, 3.5, 5.6, .14, 'steel', 4)
    with at((x0 + x1) / 2, 0, 9.2): cyl((0, 0, 0), (0, 0, .5), .7, 'cream', n=20); sph(0, 0, .5, .7, 'cream', .3, half=True)
@model('samyukta', 10, az=-44, el=14)
def samyukta():
    x0, x1 = ewtruck('green', 9.4, (3.0, 1.6, -2.4, -3.6), W=2.55, body_l=5.6)
    with at(x0 + 1.2, 0, 4.2, pitch=20, yaw=-30): dish(.9, 'cream', .3)
    cyl((x0 + 1.2, 0, 3.5), (x0 + 1.2, 0, 3.9), .2, 'army'); mast(x1 - 1.2, 0, 3.5, 3.0, .1, 'steel', 3); lp(x1 - 1.5, 0, 6.6, .6, 'steel', n=6)
def shipew(kind, m='navy', size=1.0):
    """EW antennas on a slice of mast or superstructure."""
    blk(-1.0, .8, 2.6, 0, 1.4, m, f=.2)
    if kind == 'box':
        for s in S2:
            with at(.2, s * 1.3, 1.0, yaw=s * 50): box(0, 0, 0, .5, .9, 1.1, m); box(.26, 0, 0, .03, .8, 1.0, 'cream'); [box(.29, 0, -.35 + k * .35, .02, .7, .05, 'gun') for k in range(3)]
    elif kind == 'domes':
        for x, y in ((.6, -.9), (.6, .9), (-.8, -1.0), (-.8, 1.0)): cyl((x, y, 1.4), (x, y, 1.8), .08, 'steel'); sph(x, y, 2.0, .32, 'cream', .34)
    elif kind == 'mast':
        lattice(1.4, 4.4, 1.2, .7, m, 3, .07); [(box(.35, s * .3, 3.4, .3, .3, .5, 'cream'), sph(.35, s * .3, 3.8, .14, 'cream')) for s in S2]; box(0, 0, 4.5, .8, .8, .25, m); sph(0, 0, 4.8, .3, 'cream')
    elif kind == 'flat':
        for s in S2:
            with at(.1, s * 1.32, .9, yaw=s * 90): box(0, 0, 0, .2, 1.4, 1.0, m); box(.11, 0, 0, .03, 1.3, .9, 'faced')
        [sph(x, 0, 1.55, .24, 'cream', .28) for x in (-.5, .5)]
S_ = dict(az=-40, el=16)
for i, k, m in (('nolq-1', 'box', 'navy'), ('nolq-2', 'box', 'dlight'), ('nolq-3', 'flat', 'dlight'), ('nolr-8', 'domes', 'dlight'), ('nolr-5', 'domes', 'navy'), ('wlr-1', 'domes', 'navy'), ('ulq-6', 'box', 'navy')): model(i, 3.6, **S_)(lambda k=k, m=m: shipew(k, m))
@model('alq-218', 3.4, az=-44, el=14)
def alq218():
    """Wingtip receiver pod of the Growler."""
    wing((1.0, -.8, 0, 0, .12), (.6, -1.1, 1.6, 0, .08), 'navy'); pod(2.6, .16, 'cream', x=-.1, y=1.7, z=0)
@model('alr-67', 1.4, az=-40, el=22)
def alr67():
    box(0, 0, -.02, 1.4, 1.0, .04, 'jet'); [cabinet(-.4 + k * .45, .1, 0, .38, .4, .3, 'gun', 'jetd', rows=2) for k in range(2)]
    for x, y in ((.5, -.3), (.5, .3)): cyl((x, y, 0), (x, y, .06), .09, 'cream', n=16); cyl((x, y, .06), (x, y, .08), .08, 'black', n=16)
    whip(.5, 0, 0, .2, 'gun', .015)
@model('spectra', 3.6, az=-44, el=14)
def spectra():
    """Rafale fin and wing root carrying the suite's sensors."""
    G = 'dgrey'; body([(1.8, .4, .45), (-1.8, .45, .5)], G, 22); fin((.6, -1.6, 0, .45, .14), (-.9, -1.7, 0, 1.9, .08), G); cyl((-1.7, 0, 1.4), (-1.95, 0, 1.4), .06, 'cream'); cyl((-1.7, 0, 1.0), (-2.0, 0, 1.0), .07, 'cream'); [sph(1.0, s * .42, .3, .08, 'glass') for s in S2]; [box(1.5, s * .4, .1, .2, .03, .14, 'cream') for s in S2]

# ---------- launch modules ----------
def cells(n=8, cell=.6, h=6.0, m='navy', open_=(0,), cut=1, msl_=None, hatch='navyd', uptake=1):
    """Module of n cells in two rows, near wall left off to show the canisters."""
    r = n // 2; L = r * cell; W = 2 * cell + (.4 if uptake else 0)
    box(0, 0, -h / 2, L + .2, W + .2, .15, 'navyd'); box(0, W / 2 + .05, -h / 2 + h / 2, L + .2, .1, h, m) if cut else None; box(0, 0, .05, L + .25, W + .25, .1, m)
    if not cut: box(0, -W / 2 - .05, -h / 2 + h / 2, L + .2, .1, h, m)
    for k in range(r):
        for s in S2:
            x, y = -L / 2 + (k + .5) * cell, s * (cell / 2 + (.2 if uptake else 0)); box(x, y, -h / 2 + .1 + (h - .2) / 2, cell * .9, cell * .9, h - .2, 'cream' if s < 0 else 'dlight')
            if (k, s) in [(o, 1) for o in open_]: box(x - cell * .42, y, .5, .04, cell * .85, cell * .85, hatch)
            else: box(x, y, .12, cell * .9, cell * .9, .04, hatch)
    if uptake: box(0, 0, .12, L, .3, .06, 'gun')
    if msl_: k = msl_; x = -L / 2 + (k + .5) * cell; cyl((x, cell / 2 + .2, 0), (x, cell / 2 + .2, 1.6), cell * .28, 'white', n=16); cyl((x, cell / 2 + .2, 1.6), (x, cell / 2 + .2, 2.2), cell * .28, 'gun', .03, n=16)
@model('sylver', 7.6, az=-40, el=30)
def sylver(): cells(8, .58, 7.0, 'pale' if 'pale' in kit.MAT else 'navy', open_=(1,), msl_=1)
@model('uksk', 9.6, az=-40, el=30)
def uksk(): cells(8, .78, 9.0, 'sov' if 'sov' in kit.MAT else 'navy', open_=(2,), uptake=0)
@model('abl', 7, az=-42, el=16)
def abl():
    """Armoured box launcher raised for firing, four Tomahawk tubes inside."""
    box(0, 0, -.1, 7.0, 3.0, .2, 'deck'); box(-2.6, 0, .5, .6, 2.6, 1.0, 'navy'); [box(-2.6, s * 1.1, 1.4, .4, .3, 1.0, 'navyd') for s in S2]
    with at(-2.6, 0, 1.6, pitch=-35):
        box(3.1, 0, 0, 6.4, 2.4, 1.4, 'navy'); box(6.35, 0, 0, .1, 2.3, 1.3, 'navyd')
        for y in (-.85, -.28, .28, .85): cyl((6.4, y, 0), (6.42, y, 0), .27, 'black', n=16)
    tube([(.4, 0, .1), (.6, 0, 1.6)], .14, 'steel')
@model('pta-53', 9, az=-40, el=16)
def pta53():
    """Five-tube trainable mount on the deck."""
    box(0, 0, -.1, 8.4, 3.0, .2, 'deck'); cyl((0, 0, 0), (0, 0, .5), 1.0, 'sov' if 'sov' in kit.MAT else 'navy', n=26); box(-.4, 0, .75, 2.2, 2.6, .5, 'navyd'); box(-.6, -1.4, 1.2, .9, .6, 1.0, 'navy')
    for k in range(5): y = (k - 2) * .56; cyl((-3.4, y, 1.25), (4.2, y, 1.25), .3, 'sov' if 'sov' in kit.MAT else 'navy', n=16); cyl((4.2, y, 1.25), (4.26, y, 1.25), .26, 'navyd', n=16); [cyl((x, y, 1.25), (x + .08, y, 1.25), .32, 'navyd', n=16) for x in (-2.6, .6, 3.2)]
    box(-3.4, 0, 1.25, .2, 2.9, .7, 'navyd')

# ---------- mine clearing ----------
def trailer2(G, l=3.6, w=2.0, z=.8): box(0, 0, z, l, w, .2, 'army'); [tyre(-.4, s * (w / 2 + .1), .4, .4, .25, G) for s in S2]; tube([(l / 2, 0, z), (l / 2 + 1.0, 0, z - .2)], .07, 'army')
@model('miclic', 5.6, az=-42, el=16)
def miclic():
    G = 'nato'; trailer2(G); box(-.2, 0, 1.25, 3.2, 1.8, .7, G); box(-.2, 0, 1.62, 3.0, 1.6, .04, 'cream')
    with at(.8, 0, 1.4, pitch=-47): cyl((0, 0, 0), (1.5, 0, 0), .07, 'steel'); box(.75, 0, -.08, 1.6, .12, .06, 'steel'); cyl((1.55, 0, 0), (2.4, 0, 0), .065, 'olive' if 'olive' in kit.MAT else 'army', n=12); cyl((2.4, 0, 0), (2.6, 0, 0), .065, 'gun', .02, n=12)
@model('giant-viper', 5.6, az=-42, el=16)
def giantviper():
    G = 'green'; trailer2(G); box(-.2, 0, 1.3, 3.4, 1.9, .8, G); box(-.2, 0, 1.72, 3.5, 2.0, .06, G)
    with at(1.0, .6, 1.75, pitch=-40): cyl((0, 0, 0), (.9, 0, 0), .09, 'steel', n=12); box(.4, 0, -.12, .9, .25, .1, 'steel')
@model('python-mb', 5.6, az=-42, el=16)
def pythonmb():
    G = 'green'; trailer2(G, 3.8, 2.1); box(-.2, 0, 1.3, 3.5, 2.0, .8, G); [box(-.2 + k * .8, 0, 1.72, .1, 2.05, .06, 'army') for k in range(-2, 3)]
    with at(1.1, -.5, 1.75, pitch=-45): cyl((0, 0, 0), (1.3, 0, 0), .1, 'steel', n=12); cyl((1.3, 0, 0), (1.9, 0, 0), .09, 'army', n=12); cyl((1.9, 0, 0), (2.05, 0, 0), .09, 'gun', .03, n=12)
@model('ur-77', 7.6, az=-44, el=14)
def ur77():
    G = 'green'; tracked(G, 7.3, 2.85, 1.65); box(-1.6, 0, 1.75, 3.0, 2.3, .2, G)
    with at(-.2, 0, 1.95, pitch=-25): box(-1.4, 0, .25, 3.0, 1.5, .5, G); box(-1.4, 0, .52, 3.0, 1.5, .04, 'army'); cyl((.2, 0, .55), (1.0, 0, .55), .12, 'steel'); cyl((1.0, 0, .55), (1.4, 0, .55), .12, 'army', .05, n=12)
@model('bangalore', 3.2, az=-40, el=24)
def bangalore():
    """Tube sections joined end to end, with spares and a nose sleeve."""
    box(0, 0, -.03, 3.2, 1.4, .06, 'jungle')
    with at(0, -.2, .05): cyl((-1.5, 0, 0), (1.4, 0, 0), .028, 'army', n=12); [cyl((x - .05, 0, 0), (x + .05, 0, 0), .036, 'gun', n=12) for x in (-.5, .45)]; cyl((1.4, 0, 0), (1.55, 0, 0), .036, 'gun', .02, n=12)
    [cyl((-1.3, .25 + k * .1, .03), (-.3, .25 + k * .1, .03), .028, 'army', n=12) for k in range(3)]
def rov(l, r, m='yellow', thr=4, cam=1, torp=1):
    if torp: body([(l / 2, r * .2, r * .2), (l / 2 - r, r, r), (-l / 2 + r, r, r), (-l / 2, r * .5, r * .5)], m, 22); cross(-l / 2 + r * 1.4, -l / 2 + r * .2, -l / 2 + r * 1.0, -l / 2 + r * .1, r, r * .6, .02, m)
    else: box(0, 0, 0, l, r * 2.2, r * 1.6, m); box(0, 0, r * .85, l * .96, r * 2.1, .1, 'orange'); box(0, 0, -r * .85, l * .9, r * 2.0, .12, 'steel')
    for k in range(thr): a = math.tau * k / thr + math.pi / 4; cyl((-l * .1, r * 1.25 * math.cos(a), r * 1.0 * math.sin(a)), (l * .05, r * 1.25 * math.cos(a), r * 1.0 * math.sin(a)), r * .28, 'gun', n=14)
    if cam: sph(l / 2 - r * .15, 0, -r * .2, r * .3, 'glass')
@model('s-10-sweep', 3.2, az=-44, el=18)
def s10(): rov(3.0, .34, 'orange', 4, torp=0); box(-.2, 0, -.62, .5, .3, .3, 'red')
@model('s-7-sweep', 3.2, az=-44, el=16)
def s7(): rov(3.0, .22, 'yellow', 4); box(.4, 0, -.28, .5, .2, .14, 'red'); tube([(-1.5, 0, 0), (-2.0, 0, .3)], .01, 'black')

# ---------- naval mines ----------
def seabed(w=4, d=3): box(0, 0, -.06, w, d, .12, 'bed')
@model('captor-mine', 4, az=-42, el=16)
def captor():
    seabed(4.4, 2.6); cyl((-1.8, 0, .4), (1.8, 0, .4), .26, 'metal', n=24); [cyl((x - .03, 0, .4), (x + .03, 0, .4), .28, 'gun', n=24) for x in (-1.1, .4, 1.5)]; sph(1.8, 0, .4, .26, 'metal'); box(-.3, 0, .1, 2.6, .6, .2, 'gun')
    with at(.0, 0, .4): box(.0, -.27, 0, 2.0, .02, .3, 'orange')
@model('stonefish-mine', 2.4, az=-42, el=18)
def stonefish(): seabed(2.8, 1.8); cyl((-1.1, 0, .27), (1.0, 0, .27), .27, 'green', n=24); cyl((1.0, 0, .27), (1.15, 0, .27), .27, 'gun', .2, n=24); [cyl((x, 0, .27), (x + .04, 0, .27), .29, 'gun', n=24) for x in (-.5, .3)]; box(-1.1, 0, .27, .06, .2, .2, 'gun')
@model('hammerhead-mine', 4.2, az=-42, el=14)
def hammerhead():
    """Capsule standing upright on the seabed, holding a lightweight torpedo."""
    seabed(3.0, 3.0); cyl((0, 0, 0), (0, 0, .4), .8, 'gun', 1.0, n=24); cyl((0, 0, .4), (0, 0, 3.6), .4, 'dgrey', n=24); sph(0, 0, 3.6, .4, 'dgrey', .25, half=True); [cyl((0, 0, z), (0, 0, z + .06), .42, 'orange', n=24) for z in (1.2, 2.6)]; box(.41, 0, 2.0, .02, .2, 1.0, 'black')
@model('type-91-mine', 3.4, az=-42, el=14)
def type91():
    seabed(2.6, 2.6); box(0, 0, .25, 1.0, .8, .5, 'gun'); tube([(0, 0, .5), (0, 0, 1.0)], .015, 'black')
    with at(0, 0, 1.0): cyl((0, 0, 0), (0, 0, 2.0), .27, 'navy', n=22); sph(0, 0, 2.0, .27, 'navy', .2, half=True); [box(.29 * math.cos(math.radians(a)), .29 * math.sin(math.radians(a)), .15, .02, .1, .3, 'navyd') for a in (45, 135, 225, 315)]
@model('type-80-mine', 3, az=-42, el=16)
def type80(): seabed(3.0, 2.0); cyl((-1.2, 0, .3), (1.0, 0, .3), .3, 'navy', n=24); cyl((1.0, 0, .3), (1.3, 0, .3), .3, 'gun', .12, n=24); box(-.1, 0, .05, 1.8, .5, .1, 'gun'); cyl((-1.25, 0, .3), (-1.3, 0, .3), .2, 'black', n=16)
@model('type-15-mine', 2.6, az=-42, el=16)
def type15(): seabed(2.8, 2.0); cyl((-1.1, 0, .3), (1.1, 0, .3), .3, 'dlight', n=24); [cyl((x, 0, .3), (x + .05, 0, .3), .32, 'gun', n=24) for x in (-.9, .85)]; box(0, 0, .03, 2.2, .4, .06, 'gun')
@model('destructor-mine', 2.4, az=-40, el=18)
def destructor():
    """General-purpose bomb with a retarding tail and a seabed fuze kit."""
    seabed(2.8, 1.4)
    with at(0, 0, .2): body([(1.1, .03, .03), (.8, .14, .14), (.3, .2, .2), (-.5, .2, .2), (-.8, .12, .12)], 'army', 22); [box(-.95, 0, 0, .3, .5, .02, 'army') if k == 0 else box(-.95, 0, 0, .3, .02, .5, 'army') for k in range(2)]; cyl((1.1, 0, 0), (1.18, 0, 0), .04, 'gun'); [cyl((x, 0, 0), (x + .03, 0, 0), .205, 'yellow', n=22) for x in (.55, .6)]
@model('pmt-1-mine', 8, az=-44, el=14)
def pmt1():
    seabed(3.0, 2.2); box(0, 0, .3, 1.2, 1.0, .6, 'gun'); tube([(0, 0, .6), (0, 0, 2.6)], .015, 'black')
    with at(0, 0, 3.0, pitch=-90): cyl((-3.8, 0, 0), (3.6, 0, 0), .3, 'dgrey', n=22); sph(3.6, 0, 0, .3, 'dgrey'); [cyl((x, 0, 0), (x + .06, 0, 0), .32, 'orange', n=22) for x in (-2.4, 1.0)]
@model('mn103', 1.4, az=-42, el=18)
def mn103(): seabed(1.6, 1.6); cyl((0, 0, 0), (0, 0, .44), .5, 'green', .18, n=30); cyl((0, 0, .44), (0, 0, .48), .18, 'gun', n=20); [box(.3 * math.cos(math.radians(a)), .3 * math.sin(math.radians(a)), .26, .1, .05, .04, 'gun') for a in (0, 120, 240)]
@model('type-83-mine', 3.4, az=-42, el=14)
def type83():
    """Moored mine: buoyant case above its sinker, on a light synthetic line."""
    seabed(2.4, 2.4); box(0, 0, .3, 1.0, .9, .6, 'gun'); tube([(0, 0, .6), (0, 0, 2.2)], .012, 'cream')
    with at(0, 0, 2.6): cyl((0, 0, -.4), (0, 0, .4), .4, 'navy', n=24); sph(0, 0, .4, .4, 'navy', .2, half=True); [cyl((0, 0, z), (0, 0, z + .04), .42, 'navyd', n=24) for z in (-.1,)]; cyl((0, 0, -.4), (0, 0, -.55), .25, 'gun', n=20)
